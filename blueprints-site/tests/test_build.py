"""Regression tests for the OHS Blueprints static site builder."""

import contextlib
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

WEBSITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(WEBSITE_ROOT) not in sys.path:
    sys.path.insert(0, str(WEBSITE_ROOT))

import build  # noqa: E402


EXPECTED_SLUGS_IN_ORDER = [
    "fhir-to-dhis2-openfn",
    "non-fhir-to-fhir-analytics",
    "fhir-openmrs-facade",
    "federated-fhir-reference-resolution",
    "fhir-dhis2-direct-adaptor",
]

EXPECTED_IDS_BY_SLUG = {
    "fhir-to-dhis2-openfn": "BP-01",
    "non-fhir-to-fhir-analytics": "BP-04",
    "fhir-openmrs-facade": "BP-03",
    "federated-fhir-reference-resolution": "BP-02",
    "fhir-dhis2-direct-adaptor": "BP-05",
}


def _write_bp(directory: pathlib.Path, filename: str, content: str) -> pathlib.Path:
    path = directory / filename
    path.write_text(content, encoding="utf-8")
    return path


class BuildSiteTests(unittest.TestCase):
    """Happy-path build, SVG integrity, and content formatting checks."""

    def test_check_real_blueprints_succeeds(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            rc = build.main(["--check"])

        self.assertEqual(rc, 0)
        self.assertIn("5 blueprints OK", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_all_svgs_are_valid_xml_with_viewbox(self) -> None:
        svgs = sorted((WEBSITE_ROOT / "assets").rglob("*.svg"))
        self.assertGreaterEqual(len(svgs), 12)
        for svg in svgs:
            tree = ET.parse(svg)
            root = tree.getroot()
            self.assertTrue(
                root.tag.endswith("svg"),
                f"{svg} root tag should be <svg>, got {root.tag}",
            )
            self.assertIn("viewBox", root.attrib, f"{svg} missing viewBox")

    def test_full_build_renders_index_assets_diagrams_and_share_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_dist = pathlib.Path(tmpdir) / "dist"
            stdout = io.StringIO()
            with (
                mock.patch.object(build, "DIST", tmp_dist),
                contextlib.redirect_stdout(stdout),
            ):
                rc = build.main([])

            self.assertEqual(rc, 0)
            self.assertIn("5 blueprints OK", stdout.getvalue())

            index_path = tmp_dist / "index.html"
            self.assertTrue(index_path.is_file())
            index_html = index_path.read_text(encoding="utf-8")

            # No unreplaced template or body shortcodes should survive.
            self.assertIsNone(re.search(r"\{\{[^}]+\}\}", index_html))

            # Static assets and covers/diagrams copied cleanly.
            for asset in ("site.css", "site.js", "favicon.svg"):
                self.assertTrue((tmp_dist / "assets" / asset).is_file(), f"missing asset {asset}")
            for slug in EXPECTED_SLUGS_IN_ORDER:
                self.assertTrue(
                    (tmp_dist / "assets" / "covers" / f"{slug}.svg").is_file(),
                    f"missing cover SVG for {slug}",
                )
            for diag in (
                "hybrid-landscape.svg",
                "fhir-to-dhis2-openfn-arch.svg",
                "federated-fhir-reference-resolution-ingress.svg",
                "federated-fhir-reference-resolution-ops.svg",
                "fhir-openmrs-facade-arch.svg",
                "non-fhir-to-fhir-analytics-arch.svg",
                "fhir-dhis2-direct-adaptor-arch.svg",
            ):
                self.assertTrue(
                    (tmp_dist / "assets" / "diagrams" / diag).is_file(),
                    f"missing diagram SVG {diag}",
                )

            # Blueprint IDs and lifecycle jumps present.
            for idx in range(1, len(EXPECTED_SLUGS_IN_ORDER) + 1):
                self.assertIn(f"BP-{idx:02d}", index_html)
            for status_id in build.STATUS_IDS:
                self.assertIn(f'data-jump="{status_id}"', index_html)

            # Field-proven and pilot groups appear clearly.
            for group in (
                "Nawi",
                "Palladium",
                "OpenFn",
                "Data.FI",
                "SUMMIT Institute for Development",
                "ICRC",
                "Madiro",
                "OpenMRS",
                "To be confirmed",
            ):
                self.assertIn(group, index_html)

            # Template file excluded and share pages created.
            self.assertFalse((tmp_dist / "b" / "_template").exists())
            for slug in EXPECTED_SLUGS_IN_ORDER:
                share_page = tmp_dist / "b" / slug / "index.html"
                self.assertTrue(share_page.is_file(), f"missing share page for {slug}")
                self.assertIn(f"../../#/{slug}", share_page.read_text(encoding="utf-8"))

            data_match = re.search(
                r'<script id="blueprints-data" type="application/json">(.*?)</script>',
                index_html,
                re.S,
            )
            self.assertIsNotNone(data_match)
            payload = json.loads(data_match.group(1))
            self.assertEqual(
                [bp["slug"] for bp in payload["blueprints"]],
                EXPECTED_SLUGS_IN_ORDER,
            )
            self.assertEqual(
                {bp["slug"]: bp["id"] for bp in payload["blueprints"]},
                EXPECTED_IDS_BY_SLUG,
            )

    def test_topbar_links_to_ohs_properties(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_dist = pathlib.Path(tmpdir) / "dist"
            with mock.patch.object(build, "DIST", tmp_dist), contextlib.redirect_stdout(io.StringIO()):
                rc = build.main([])

            self.assertEqual(rc, 0)
            index_html = (tmp_dist / "index.html").read_text(encoding="utf-8")
            header_match = re.search(r'<header class="topbar">.*?</header>', index_html, re.S)
            self.assertIsNotNone(header_match)
            header_html = header_match.group(0)
            for url in ("../", "https://ohs.foundation", "https://labs.ohs.foundation"):
                self.assertIn(url, header_html)

    def test_bp02_formatting_tables_and_java_code(self) -> None:
        bp02 = build.load(build.BLUEPRINTS / "federated-fhir-reference-resolution.md")
        rendered = build.body_html(bp02)

        # No raw LaTeX delimiters or double-escaped pipe entities left in rendered HTML.
        self.assertNotIn("$$", rendered)
        self.assertNotIn("&amp;#124;", rendered)
        self.assertIn("Practitioner?identifier=system&#124;value", rendered)

        # Indonesia example context and term definitions are present.
        self.assertIn("Indonesia", rendered)
        self.assertIn("Primary care clinics", rendered)
        self.assertIn("National FHIR platform", rendered)

        # Java code block is properly multi-line and formatted.
        code_match = re.search(r'<code class="language-java">(.*?)</code>', rendered, re.S)
        self.assertIsNotNone(code_match)
        self.assertGreater(code_match.group(1).count("\n"), 20)

        # Pattern comparison table has 4 columns on every row (no pipe split bugs).
        table_match = re.search(r"<table>(.*?)</table>", rendered, re.S)
        self.assertIsNotNone(table_match)
        rows = re.findall(r"<tr>(.*?)</tr>", table_match.group(1), re.S)
        self.assertEqual(len(rows), 4)
        for r in rows:
            cells = re.findall(r"<t[hd][^>]*>", r)
            self.assertEqual(len(cells), 4, f"Expected 4 columns in row: {r}")


class VideoAndEscapingTests(unittest.TestCase):
    """Loom embed parsing and XSS escaping invariants."""

    def test_loom_video_renders_embed_iframe(self) -> None:
        html_out = build.video_html(
            {
                "url": "https://www.loom.com/share/3cbdb4e7c1a5441dbb0ca743d7c5392a?sid=022bef88-b9de-4f5f-849f-4fea7efaa742",
                "title": "Data.FI Loom Walkthrough",
            }
        )
        self.assertIn(
            'src="https://www.loom.com/embed/3cbdb4e7c1a5441dbb0ca743d7c5392a"',
            html_out,
        )
        self.assertIn("Open on Loom", html_out)

    def test_esc_escapes_html_special_characters(self) -> None:
        raw = '<script>"a & b"</script>'
        self.assertEqual(
            build.esc(raw),
            "&lt;script&gt;&quot;a &amp; b&quot;&lt;/script&gt;",
        )

    def test_embedded_json_escapes_closing_script_tags(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = pathlib.Path(tmpdir)
            bp_dir = tmp_path / "blueprints"
            dist_dir = tmp_path / "dist"
            bp_dir.mkdir()

            payload_text = "Breaks if raw </script><script>alert(1)</script> appears."
            _write_bp(
                bp_dir,
                "escape-check.md",
                (
                    "---\n"
                    "title: Escape Check\n"
                    "status: concept\n"
                    "question: Does JSON escape properly?\n"
                    f'summary: "{payload_text}"\n'
                    "category: Testing\n"
                    "systems: [FHIR R4]\n"
                    "---\n\n"
                    "## Check | Verifies escaping\n\n"
                    "Plain paragraph.\n"
                ),
            )

            with (
                mock.patch.object(build, "BLUEPRINTS", bp_dir),
                mock.patch.object(build, "DIST", dist_dir),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                rc = build.main([])

            self.assertEqual(rc, 0)
            index_html = (dist_dir / "index.html").read_text(encoding="utf-8")
            data_match = re.search(
                r'<script id="blueprints-data" type="application/json">(.*?)</script>',
                index_html,
                re.S,
            )
            self.assertIsNotNone(data_match)
            raw_json = data_match.group(1)
            self.assertNotIn("</script>", raw_json)
            self.assertIn("<\\/script>", raw_json)
            parsed = json.loads(raw_json)
            self.assertEqual(parsed["blueprints"][0]["summary"], payload_text)


class ValidationAndBoundaryTests(unittest.TestCase):
    """Boundary conditions, field-proven implementer enforcement, and malformed inputs."""

    def test_load_raises_without_front_matter(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_file = _write_bp(
                pathlib.Path(tmpdir),
                "no-front-matter.md",
                "# Missing front matter\n\nJust markdown.\n",
            )
            with self.assertRaises(ValueError):
                build.load(bad_file)

    def test_field_proven_and_pilot_require_implementers(self) -> None:
        for st in ("field-proven", "pilot"):
            bp = {
                "title": "Live or Pilot Deployment",
                "status": st,
                "question": "How does it run?",
                "summary": "Summary.",
                "category": "Hybrid",
                "systems": ["DHIS2"],
                "implementers": [],
                "slug": f"dep-{st}",
                "body": "Body.",
            }
            errs = build.validate(bp, pathlib.Path(f"dep-{st}.md"))
            self.assertTrue(
                any("requires a non-empty 'implementers' list" in e for e in errs),
                f"Expected implementers validation error for {st}, got {errs}",
            )

    def test_main_fails_on_duplicate_explicit_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bp_dir = pathlib.Path(tmpdir)
            for name in ("first.md", "second.md"):
                _write_bp(
                    bp_dir,
                    name,
                    (
                        "---\n"
                        "id: BP-99\n"
                        "title: Duplicate ID Test\n"
                        "status: concept\n"
                        "question: Question?\n"
                        "summary: Summary.\n"
                        "category: Hybrid\n"
                        "systems: [FHIR]\n"
                        "---\n\n"
                        "Body text.\n"
                    ),
                )

            stderr = io.StringIO()
            with (
                mock.patch.object(build, "BLUEPRINTS", bp_dir),
                contextlib.redirect_stderr(stderr),
            ):
                rc = build.main(["--check"])

            self.assertEqual(rc, 1)
            self.assertIn("id 'BP-99' is used twice", stderr.getvalue())

    def test_validate_reports_missing_fields_and_files(self) -> None:
        bp = {
            "slug": "Bad_Slug!",
            "status": "deployed",
            "cover": {"from": "not-a-hex", "image": "assets/covers/nope.svg"},
            "diagram": {"image": "assets/diagrams/nope.svg"},
            "links": [{"label": "Missing URL"}],
            "body": "See {{diagram:assets/diagrams/also-missing.svg|caption}}.\n",
        }
        errs = build.validate(bp, pathlib.Path("sample.md"))
        joined = "\n".join(errs)

        for expected in (
            "'title' is required",
            "'question' is required",
            "'summary' is required",
            "'category' is required",
            "'systems' must be a non-empty list",
            "status 'deployed' must be one of:",
            "slug (file name) may use only a-z, 0-9 and -",
            "cover.from must be a colour like #07858A",
            "cover.image assets/covers/nope.svg not found",
            "diagram.image assets/diagrams/nope.svg not found",
            "inline {{diagram:assets/diagrams/also-missing.svg}} file not found",
            "every link needs a label and a url",
        ):
            self.assertIn(expected, joined)

    def test_main_fails_on_duplicate_slugs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bp_dir = pathlib.Path(tmpdir)
            for name in ("first.md", "second.md"):
                _write_bp(
                    bp_dir,
                    name,
                    (
                        "---\n"
                        "title: Duplicate Test\n"
                        "status: concept\n"
                        "slug: shared-slug\n"
                        "question: Question?\n"
                        "summary: Summary.\n"
                        "category: Hybrid\n"
                        "systems: [FHIR]\n"
                        "---\n\n"
                        "Body text.\n"
                    ),
                )

            stderr = io.StringIO()
            with (
                mock.patch.object(build, "BLUEPRINTS", bp_dir),
                contextlib.redirect_stderr(stderr),
            ):
                rc = build.main(["--check"])

            self.assertEqual(rc, 1)
            self.assertIn("slug 'shared-slug' is used twice", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
