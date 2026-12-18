# M SQUARE website

Static site for msquareclinic.com, built with `python3 build.py` into `docs/` (served by GitHub Pages).

```
python3 build.py        # build the preview
python3 check.py        # SEO and link audit (titles, H1, canonical, schema, anchors, trailing slashes)
python3 build.py --cutover   # also writes docs/CNAME; only when the real domain should point here
```

Facts live in `site.json` (address, hours, social links, nearby areas) and page copy in `content.py`.
Empty fields in `site.json` are left out of the pages and schema rather than guessed. Medical wording should be
reviewed by Dr. Meenal Jain before launch.
