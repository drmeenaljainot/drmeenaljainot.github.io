# M SQUARE website: working notes

Live at https://www.msquareclinic.com (GitHub Pages, `main` branch, `/docs`). This repository is public: commit no private data, tokens or patient information.

## Rules

- Build with `python3 build.py --cutover`, then `python3 check.py`. A plain `build.py` is a preview build: it marks every page `noindex` and drops `docs/CNAME`, so never commit its output.
- `docs/` is generated and wiped on each build. Edit `content_data/`, `content.py`, `site.json`, `static/` or `build.py`.
- A weekly job commits to this repo, so run `git pull --rebase` first. If `docs/` conflicts, resolve the source files and rebuild instead of merging generated pages.
- Python 3.9 standard library only (no backslashes inside f-string expressions).
- Content stays within children's speech, occupational, special education, ABA and physiotherapy services in Gurgaon. New medical wording needs review by Dr. Meenal Jain; drafts stay in `content_data/drafts/`.
- No review schema markup: Google does not allow self-serving review markup.
- Keep existing URL paths working.

## Where things are

- `site.json`: addresses, pin codes, nearby areas, social links, Analytics ID.
- `content_data/google_reviews.json` and `updates.json`: written by the weekly job; do not hand edit.
- `README.md`: editing content. `DOMAIN-SWITCH.md`: record of the move from Google Sites and how to roll back.
