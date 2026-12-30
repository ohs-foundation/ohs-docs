#!/usr/bin/env python3
"""Builds the OHS Blueprints micro-site from blueprints/*.md into dist/.

Usage:
  python build.py            # build into dist/
  python build.py --check    # validate the blueprints only

Each blueprint is one markdown file with YAML front matter. See
blueprints/_template.md for every field.
"""

import datetime
import html
import json
import pathlib
import re
import shutil
import sys

import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parent
BLUEPRINTS = ROOT / "blueprints"
ASSETS = ROOT / "assets"
TEMPLATE = ROOT / "templates" / "index.html"
DIST = ROOT.parent / "static" / "blueprints"

FOUNDATION_URL = "https://ohs.foundation"
DOCS_URL = "../"
LABS_URL = "https://labs.ohs.foundation"
REPO_URL = "https://github.com/ohs-foundation"

# Status id, label, description.
STATUSES = [
    (
        "field-proven",
        "Implemented in the field",
        "Validated in live digital health deployments with named implementing groups and project context.",
    ),
    (
        "pilot",
        "In pilot",
        "Under active development or field piloting with named partner groups; deployment details may be marked to be confirmed.",
    ),
    (
        "reference",
        "Reference architecture",
        "Reviewed architectural pattern with concrete reference code or deployment configs, ready for field adoption.",
    ),
    (
        "concept",
        "Concept",
        "Early architectural pattern exploring a community question; open for technical review and pilot partners.",
    ),
]
STATUS_IDS = [s[0] for s in STATUSES]
STATUS_LABEL = {s[0]: s[1] for s in STATUSES}
STATUS_SHORT = {
    "field-proven": "Field-proven",
    "pilot": "In pilot",
    "reference": "Reference",
    "concept": "Concept",
}
# Most mature blueprints render first.
STATUS_RANK = {"field-proven": 0, "pilot": 1, "reference": 2, "concept": 3}

MD_EXT = ["extra", "sane_lists", "fenced_code", "tables"]
HEX = re.compile(r"#[0-9a-fA-F]{6}")
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]*")


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def md_inline(text):
    out = markdown.markdown(str(text or ""), extensions=MD_EXT)
    return re.sub(r"^<p>(.*)</p>$", r"\1", out.strip(), flags=re.S)


def add_target_blank(h):
    return re.sub(
        r'<a href="(https?://[^"]+)"',
        r'<a href="\1" target="_blank" rel="noopener"',
        h,
    )


def wrap_tables(h):
    return re.sub(
        r"(<table\b[^>]*>.*?</table>)",
        r'<div class="table-wrap">\1</div>',
        h,
        flags=re.S,
    )


def enhance_code_blocks(h):
    """Adds language label and copy button wrapper around fenced code blocks."""

    def repl(match):
        lang_attr = match.group(1) or ""
        code_inner = match.group(2)
        lang_match = re.search(r"language-([\w+-]+)", lang_attr)
        lang = lang_match.group(1).upper() if lang_match else "CODE"
        return (
            f'<div class="code-block">'
            f'<div class="code-head"><span class="code-lang">{esc(lang)}</span>'
            f'<button type="button" class="copy-btn" data-copy>Copy</button></div>'
            f"<pre><code{lang_attr}>{code_inner}</code></pre>"
            f"</div>"
        )

    return re.sub(r"<pre><code([^>]*)>(.*?)</code></pre>", repl, h, flags=re.S)


# ---------------------------------------------------------------- loading


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError("missing YAML front matter between --- lines")
    meta = yaml.safe_load(m.group(1)) or {}
    meta["body"] = m.group(2)
    meta.setdefault("slug", path.stem)
    return meta


def validate(bp, path):
    errs = []
    for f in ("title", "status", "question", "summary", "category"):
        if not bp.get(f):
            errs.append(f"'{f}' is required")

    systems = bp.get("systems")
    if not isinstance(systems, list) or not [x for x in systems if str(x).strip()]:
        errs.append("'systems' must be a non-empty list")

    status = bp.get("status")
    if status and status not in STATUS_IDS:
        errs.append(f"status '{status}' must be one of: {', '.join(STATUS_IDS)}")

    if status in ("field-proven", "pilot"):
        impl = bp.get("implementers")
        if not isinstance(impl, list) or not [x for x in impl if str(x).strip()]:
            errs.append(
                f"status '{status}' requires a non-empty 'implementers' list of groups involved"
            )

    if not SLUG_RE.fullmatch(str(bp.get("slug", ""))):
        errs.append("slug (file name) may use only a-z, 0-9 and -")

    cover = bp.get("cover") or {}
    for k in ("from", "to"):
        if cover.get(k) and not HEX.fullmatch(str(cover[k])):
            errs.append(f"cover.{k} must be a colour like #07858A")
    if cover.get("image") and not (ROOT / cover["image"]).exists():
        errs.append(f"cover.image {cover['image']} not found")

    diagram = bp.get("diagram") or {}
    if isinstance(diagram, dict) and diagram.get("image"):
        if not (ROOT / diagram["image"]).exists():
            errs.append(f"diagram.image {diagram['image']} not found")

    body = bp.get("body") or ""
    if "{{diagram}}" in body and not (isinstance(diagram, dict) and diagram.get("image")):
        errs.append("body uses {{diagram}} but front matter 'diagram.image' is not set")

    for spec in re.findall(r"\{\{diagram:([^}]+)\}\}", body):
        img_path = spec.split("|", 1)[0].strip()
        if not (ROOT / img_path).exists():
            errs.append(f"inline {{{{diagram:{img_path}}}}} file not found")

    for link in bp.get("links") or []:
        if not link.get("label") or not link.get("url"):
            errs.append("every link needs a label and a url")

    return [f"{path.name}: {x}" for x in errs]


# ---------------------------------------------------------------- rendering


def media_style(bp):
    c = bp.get("cover") or {}
    a = c.get("from") if HEX.fullmatch(str(c.get("from", ""))) else "#07858A"
    b = c.get("to") if HEX.fullmatch(str(c.get("to", ""))) else "#5A44C4"
    return f"--a:{a};--b:{b}"


def byline(bp):
    if bp.get("byline"):
        return bp["byline"]
    parts = []
    if bp.get("origin"):
        parts.append(bp["origin"])
    elif bp.get("authors"):
        names = list(bp["authors"])
        parts.append(names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1])
    if bp.get("date"):
        d = bp["date"]
        if isinstance(d, str):
            d = datetime.date.fromisoformat(d)
        parts.append(f"{d:%B} {d.day}, {d.year}")
    return " · ".join(parts)


def kpis_html(bp):
    items = bp.get("kpis") or []
    if not items:
        return ""
    cells = "".join(
        f'<div class="kpi"><b>{esc(k["value"])}</b><span>{md_inline(k.get("label", ""))}</span></div>'
        for k in items[:3]
    )
    return f'<div class="kpis">{cells}</div>'


def diagram_figure_html(img_path, caption="", alt=""):
    if not img_path:
        return ""
    cap_html = f"<figcaption>{md_inline(caption)}</figcaption>" if caption else ""
    alt_text = esc(alt or caption or "Architecture diagram")
    return (
        f'<figure class="arch-figure">'
        f'<div class="arch-stage">'
        f'<img src="{esc(img_path)}" alt="{alt_text}" loading="lazy"/>'
        f"</div>"
        f'<div class="arch-bar">'
        f"{cap_html or '<span></span>'}"
        f'<div class="arch-actions">'
        f'<button type="button" class="arch-btn" data-zoom-img="{esc(img_path)}" data-zoom-cap="{esc(caption or alt_text)}">Expand diagram</button>'
        f'<a class="arch-btn" href="{esc(img_path)}" target="_blank" rel="noopener">Open SVG ↗</a>'
        f"</div></div></figure>"
    )


def video_html(video_cfg):
    if not video_cfg:
        return ""
    if isinstance(video_cfg, dict):
        url = video_cfg.get("url", "")
        title = video_cfg.get("title", "Walkthrough video")
        caption = video_cfg.get("caption", "")
    else:
        url = str(video_cfg)
        title = "Walkthrough video"
        caption = ""
    if not url:
        return ""

    embed = ""
    ext_label = "Watch video ↗"
    m = re.search(r"loom\.com/(?:share|embed)/([a-fA-F0-9]{16,})", url)
    if m:
        vid_id = m.group(1)
        embed = (
            f'<iframe src="https://www.loom.com/embed/{vid_id}" '
            f'title="{esc(title)}" webkitallowfullscreen mozallowfullscreen '
            f'allowfullscreen loading="lazy"></iframe>'
        )
        ext_label = "Open on Loom ↗"
    else:
        m = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([\w-]{6,})", url)
        if m:
            embed = (
                f'<iframe src="https://www.youtube-nocookie.com/embed/{m.group(1)}" '
                f'title="{esc(title)}" allow="accelerometer; encrypted-media; picture-in-picture" '
                f'allowfullscreen loading="lazy"></iframe>'
            )
            ext_label = "Open on YouTube ↗"
        else:
            m = re.search(r"vimeo\.com/(\d+)", url)
            if m:
                embed = (
                    f'<iframe src="https://player.vimeo.com/video/{m.group(1)}" '
                    f'title="{esc(title)}" allow="fullscreen; picture-in-picture" '
                    f'allowfullscreen loading="lazy"></iframe>'
                )
                ext_label = "Open on Vimeo ↗"
            else:
                embed = f'<video controls preload="metadata" src="{esc(url)}"></video>'

    cap_bar = (
        f'<div class="video-bar">'
        f'<div><b>{esc(title)}</b>'
        f'{f"<span>{esc(caption)}</span>" if caption else ""}</div>'
        f'<a class="arch-btn" href="{esc(url)}" target="_blank" rel="noopener">{ext_label}</a>'
        f"</div>"
    )
    return f'<div class="video-wrap"><div class="video">{embed}</div>{cap_bar}</div>'


def body_html(bp):
    """Splits the body at '## Eyebrow | Heading' lines into editorial two-column blocks."""
    chunks = re.split(r"(?m)^## +(.+)$", bp["body"])
    out = []
    default_diagram = bp.get("diagram") or {}

    def render(md_text):
        h = markdown.markdown(md_text, extensions=MD_EXT)
        h = re.sub(r"<p>\s*\{\{kpis\}\}\s*</p>", lambda _: kpis_html(bp), h)
        if isinstance(default_diagram, dict) and default_diagram.get("image"):
            h = re.sub(
                r"<p>\s*\{\{diagram\}\}\s*</p>",
                lambda _: diagram_figure_html(
                    default_diagram["image"],
                    default_diagram.get("caption", ""),
                    bp.get("title", ""),
                ),
                h,
            )

        def inline_diag_repl(match):
            spec = match.group(1)
            img_path, _, cap = spec.partition("|")
            return diagram_figure_html(img_path.strip(), cap.strip(), bp.get("title", ""))

        h = re.sub(r"<p>\s*\{\{diagram:([^}]+)\}\}\s*</p>", inline_diag_repl, h)
        h = wrap_tables(h)
        h = enhance_code_blocks(h)
        return add_target_blank(h)

    pre = chunks[0].strip()
    if pre:
        out.append(render(pre))
    for i in range(1, len(chunks), 2):
        heading, text = chunks[i].strip(), chunks[i + 1]
        eyebrow, _, title = heading.partition("|")
        if not title:
            eyebrow, title = "", eyebrow
        out.append(
            f'<div class="block"><div class="label">{esc(eyebrow.strip())}</div>'
            f'<div class="block-main"><h3>{md_inline(title.strip())}</h3>{render(text)}</div></div>'
        )
    return "\n".join(out)


def card_html(bp, bp_code):
    img = (bp.get("cover") or {}).get("image")
    img_html = f'<img class="cover" src="{esc(img)}" alt="{esc(bp["title"])} schematic" loading="lazy"/>' if img else ""
    bp_tag = f'<span class="bp-id">{esc(bp_code)}</span>' if bp_code else ""
    status = bp["status"]

    implementers = [str(x).strip() for x in (bp.get("implementers") or []) if str(x).strip()]
    implementers_status = str(bp.get("implementers_status") or "").strip()
    systems = [str(x).strip() for x in (bp.get("systems") or []) if str(x).strip()]
    project = str(bp.get("project") or "").strip()

    if implementers:
        pills = "".join(f'<span class="group-pill">{esc(g)}</span>' for g in implementers)
        if project:
            pills += f'<span class="project-pill">{esc(project)}</span>'
        if implementers_status:
            pills += f'<span class="tbc-pill">{esc(implementers_status)}</span>'
        is_pilot = status == "pilot"
        strip_cls = "impl-strip is-pilot" if is_pilot else "impl-strip"
        strip_lbl = "Developed & piloted by" if is_pilot else "Field-implemented by"
        meta_strip = (
            f'<div class="{strip_cls}">'
            f'<span class="impl-lbl">{strip_lbl}</span>'
            f'<div class="impl-pills">{pills}</div>'
            f"</div>"
        )
    else:
        shown = systems[:3]
        extra = len(systems) - len(shown)
        sys_pills = "".join(f'<span class="sys-pill">{esc(s)}</span>' for s in shown)
        if extra > 0:
            sys_pills += f'<span class="sys-pill sys-more">+{extra}</span>'
        meta_strip = f'<div class="sys-strip">{sys_pills}</div>'

    search_terms = " ".join(
        [
            bp["title"],
            bp["question"],
            bp["summary"],
            bp["category"],
            project,
            " ".join(implementers),
            " ".join(systems),
        ]
    ).lower()

    foot_text = byline(bp) or bp["category"]

    return f"""      <a class="card{' featured' if bp.get('featured') else ''}" href="#/{bp['slug']}" data-id="{esc(bp['slug'])}" data-status="{esc(status)}" data-category="{esc(bp['category'])}" data-tags="{esc('|'.join(implementers + ([project] if project else []) + systems))}" data-search="{esc(search_terms)}">
        <div class="card-media{' has-img' if img else ''}" style="{media_style(bp)}">{img_html}</div>
        <div class="card-body">
          <div class="card-meta"><span class="stage st-{esc(status)}">{esc(STATUS_LABEL[status])}</span>{bp_tag}</div>
          <h3>{esc(bp['title'])}</h3>
          <p class="card-question">{esc(bp['question'])}</p>
          <p>{esc(bp['summary'])}</p>
          {meta_strip}
          <div class="card-foot"><span class="label">{esc(foot_text)}</span><span class="arrow" aria-hidden="true">→</span></div>
        </div>
      </a>"""


# ---------------------------------------------------------------- main


def main(argv):
    files = sorted(p for p in BLUEPRINTS.glob("*.md") if not p.name.startswith("_"))
    bps, errors = [], []
    for p in files:
        try:
            bp = load(p)
        except Exception as ex:
            errors.append(f"{p.name}: {ex}")
            continue
        errors += validate(bp, p)
        bps.append(bp)

    slugs = [b["slug"] for b in bps]
    for s in {s for s in slugs if slugs.count(s) > 1}:
        errors.append(f"slug '{s}' is used twice")

    explicit_ids = [str(b["id"]).strip() for b in bps if b.get("id")]
    for bid in {x for x in explicit_ids if explicit_ids.count(x) > 1}:
        errors.append(f"id '{bid}' is used twice")

    if errors:
        print("Build failed:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1

    print(f"{len(bps)} blueprints OK")
    if "--check" in argv:
        return 0

    bps.sort(
        key=lambda b: (
            not b.get("featured"),
            STATUS_RANK[b["status"]],
            b.get("order", 100),
            b["title"],
        )
    )
    counts = {s: sum(b["status"] == s for b in bps) for s in STATUS_IDS}

    filters = [
        f'        <button class="chip active" data-f="all">All<span class="count">{len(bps)}</span></button>'
    ]
    filters += [
        f'        <button class="chip" data-f="{s}">{esc(STATUS_LABEL[s])}<span class="count">{counts[s]}</span></button>'
        for s in STATUS_IDS
    ]

    # Collect quick-filter tags: implementers + projects + key systems present in >=1 blueprint
    preferred_tags = [
        "Nawi",
        "Palladium",
        "Data.FI",
        "SUMMIT Institute for Development",
        "ICRC",
        "Madiro",
        "OpenMRS",
        "OpenFn",
        "DHIS2",
        "OHS FHIR Info Gateway",
        "OHS FHIR Data Pipes",
        "SATUSEHAT",
    ]
    all_tags = set()
    for b in bps:
        for t in (b.get("implementers") or []) + (b.get("systems") or []):
            all_tags.add(str(t).strip())
        if b.get("project"):
            all_tags.add(str(b["project"]).strip())

    quick_tags = [t for t in preferred_tags if t in all_tags]
    tag_chips = [
        f'<button type="button" class="tag-chip" data-tag="{esc(t)}">{esc(t)}</button>'
        for t in quick_tags
    ]

    # Lifecycle steps (Concept -> Reference -> In pilot -> Field-proven)
    lifecycle_order = [
        ("concept", "Concept", STATUSES[3][2]),
        ("reference", "Reference architecture", STATUSES[2][2]),
        ("pilot", "In pilot", STATUSES[1][2]),
        ("field-proven", "Implemented in the field", STATUSES[0][2]),
    ]
    steps = [
        f'      <a class="step" href="#blueprints" data-jump="{sid}"><div class="step-top"><span class="n">0{i + 1}</span><span class="stage st-{sid}">{esc(label)}</span></div><p>{esc(desc)}</p><div class="count">{counts[sid]} blueprint{"s" if counts[sid] != 1 else ""} →</div></a>'
        for i, (sid, label, desc) in enumerate(lifecycle_order)
    ]

    # Landscape quick-jump pills
    landscape_pills = []
    cards, bodies, data = (
        [],
        [],
        {"statuses": [{"id": s, "label": l, "short": STATUS_SHORT[s], "desc": d} for s, l, d in STATUSES], "blueprints": []},
    )
    for i, bp in enumerate(bps, start=1):
        bp_code = str(bp.get("id") or f"BP-{i:02d}").strip()
        cards.append(card_html(bp, bp_code))
        bodies.append(f'<template id="body-{bp["slug"]}">{video_html(bp.get("video"))}{body_html(bp)}</template>')
        inv = bp.get("involve") or {}
        landscape_pills.append(
            f'<a class="land-pill" href="#/{esc(bp["slug"])}">'
            f'<span class="bp-id">{esc(bp_code)}</span>'
            f'<span>{esc(bp["title"])}</span>'
            f'<span class="stage st-{esc(bp["status"])}">{esc(STATUS_SHORT[bp["status"]])}</span>'
            f"</a>"
        )
        data["blueprints"].append(
            {
                "id": bp_code,
                "slug": bp["slug"],
                "title": bp["title"],
                "status": bp["status"],
                "question": bp["question"],
                "summary": bp["summary"],
                "category": bp["category"],
                "systems": bp.get("systems") or [],
                "implementers": bp.get("implementers") or [],
                "implementers_status": bp.get("implementers_status") or "",
                "project": bp.get("project") or "",
                "deployment_context": bp.get("deployment_context") or "",
                "byline": byline(bp),
                "style": media_style(bp),
                "links": bp.get("links") or [],
                "involve": {"title": inv.get("title", ""), "text": inv.get("text", "")},
            }
        )

    page = TEMPLATE.read_text(encoding="utf-8")
    version = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M%S")
    replacements = {
        "FILTERS": "\n".join(filters),
        "TAG_CHIPS": "\n          ".join(tag_chips),
        "CARDS": "\n".join(cards),
        "STEPS": "\n".join(steps),
        "LANDSCAPE_PILLS": "\n        ".join(landscape_pills),
        "BODIES": "\n".join(bodies),
        "COUNT": str(len(bps)),
        "FIELD_COUNT": str(counts["field-proven"]),
        "PILOT_COUNT": str(counts["pilot"]),
        "REF_COUNT": str(counts["reference"]),
        "REF_LABEL": "reference architecture" if counts["reference"] == 1 else "reference architectures",
        "CONCEPT_COUNT": str(counts["concept"]),
        "CONCEPT_LABEL": "concept" if counts["concept"] == 1 else "concepts",
        "REPO_URL": REPO_URL,
        "FOUNDATION_URL": FOUNDATION_URL,
        "DOCS_URL": DOCS_URL,
        "LABS_URL": LABS_URL,
        "VERSION": version,
        "DATA": json.dumps(data, ensure_ascii=False, default=str).replace("</", "<\\/"),
    }
    for key, val in replacements.items():
        page = page.replace("{{" + key + "}}", val)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ASSETS, DIST / "assets")
    (DIST / "index.html").write_text(page, encoding="utf-8")

    # Small share page per blueprint for clean social/link unfurling.
    for bp in bps:
        d = DIST / "b" / bp["slug"]
        d.mkdir(parents=True)
        (d / "index.html").write_text(
            f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"/>
<title>{esc(bp['title'])} — OHS Blueprints</title>
<meta property="og:title" content="{esc(bp['title'])} — OHS Blueprints"/>
<meta property="og:description" content="{esc(bp['summary'])}"/>
<meta name="description" content="{esc(bp['summary'])}"/>
<meta http-equiv="refresh" content="0; url=../../#/{esc(bp['slug'])}"/>
<link rel="canonical" href="../../#/{esc(bp['slug'])}"/></head>
<body><a href="../../#/{esc(bp['slug'])}">{esc(bp['title'])}</a></body></html>
""",
            encoding="utf-8",
        )
    print(f"Wrote {DIST / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
