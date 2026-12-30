# OHS Blueprints Sub-Site (`blueprints-site/`)

Source files and Python static generator for the **OHS Blueprints** section embedded in `ohs-docs` under `static/blueprints/` (served at `/blueprints/` on `docs.ohs.foundation` and `/ohs-docs/blueprints/` on GitHub Pages).

## Rebuild `static/blueprints/` after editing blueprints

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python build.py --check
.venv/bin/python build.py
.venv/bin/python -m unittest discover -s tests -v
```

`build.py` writes directly into `../static/blueprints/` so Docusaurus (`npm run build`) and Netlify/GitHub Pages serve the compiled micro-site with no Python step required at doc-build time.
