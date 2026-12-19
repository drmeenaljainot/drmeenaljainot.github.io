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

## Editing content (no code changes needed)

Everything below is plain JSON in `content_data/`. After any change run `python3 build.py && python3 check.py`.

| What | File | How |
|---|---|---|
| Team | `content_data/team.json` | `python3 tools/team.py add "Name" "Role" "Qualification"`, or `hide` / `show` / `remove` / `list` |
| Blog post | `content_data/blogs/<slug>.json` | One file per post: `path` (`/blogs/<slug>/`), `title`, `description`, `date` (YYYY-MM-DD), `blocks` (`["h2"|"p", "text"]` pairs). Newest dated post lists first. |
| Reviews | `content_data/reviews.json` | List of `{name, text, rating, date, source}`. |
| Google updates | `content_data/updates.json` | List of `{date, sector, title, body}` (`sector` is 48, 91 or 46). `/updates/` appears once the list is non-empty. |
| Photos | `content_data/photos.json` | Photo id to alt text, plus which photo each page uses. New photos: put the original in `assets_src/` and run `python3 tools/optimize_images.py`. |

### Planned automation (same pattern as the Google and Instagram posts)

Each automation only has to append to one of the JSON files above, commit, and let GitHub Pages rebuild:

- **Blogs:** a daily/weekly job drafts a post into `content_data/blogs/`, emails the same Approve link, and commits only after approval.
- **Google updates:** when a Google post is published, also append it to `updates.json`, so `/updates/` mirrors Google Business Profile.
- **Reviews:** only copy reviews the reviewer has approved. Do not auto-publish raw reviews.

## Speed

Pages are static HTML with the CSS inlined, no JavaScript framework, and no render-blocking files. Photos are converted to WebP at 480 and 960 px, carry width and height (no layout shift), and load lazily except the single top image. Videos load only when tapped.

## Reviews

- `content_data/google_reviews.json` is written by the weekly job in the private marketing repo. Do not edit it by hand.
- `content_data/reviews_hidden.json` lists Google review ids to hide (the id is in `google_reviews.json`).
- `content_data/reviews.json` holds the hand-copied reviews. Set `"active": false` on one to hide it. Duplicates of Google reviews are dropped automatically.
