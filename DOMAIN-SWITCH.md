# Domain switch plan: www.msquareclinic.com from Google Sites to GitHub Pages

Status: PLAN ONLY. Nothing below has been done. Do not start without the owner's go-ahead.

## What we found (2026-12-19, read-only lookups)

| Item | Today |
|---|---|
| Registrar / DNS panel | Squarespace Domains (name servers `ns-cloud-d1..d4.googledomains.com`), expires 2027-11-29 |
| `www` | CNAME `ghs.googlehosted.com` (Google Sites) |
| Apex (no www) | A `198.185.159.145`, http redirects (301) |
| Email | MX `aspmx.l.google.com` + alts (Google Workspace), SPF `v=spf1 include:_spf.google.com ~all` |
| Old URLs | all 40 covered by a page or redirect stub on the new site |

**Email must never be touched.** Do not edit MX, SPF, DKIM or any TXT/CNAME record other than the two below.

## Rollback values (write these down first)

- `www` CNAME -> `ghs.googlehosted.com`
- Apex A -> `198.185.159.145`

Rolling back = put those two back. The Google Site stays published and untouched until the new site is confirmed, so rollback takes minutes plus DNS cache time.

## Phase 0: before switch day (no risk)

1. Owner review of the preview; apply notes; Dr. Meenal Jain reviews medical wording.
2. Fill gaps: Sector 46 address and nearby areas, team headshots, parent-guide drafts.
3. Add the domain to Google Search Console as a **Domain property** (DNS TXT record; harmless to email). This captures a baseline of the old site's search traffic.
4. Add the site to Bing Webmaster Tools (import from Search Console). ChatGPT search leans on Bing's index.
5. Lower the TTL on the `www` and apex records to 300 seconds, 24 hours before the switch.

## Phase 1: switch day (about 30 minutes of work, up to a few hours to settle)

1. `python3 build.py --cutover` (removes noindex, opens robots.txt, writes `docs/CNAME` = `www.msquareclinic.com`), run `check.py`, commit, push.
2. In the GitHub repo: Settings > Pages > Custom domain = `www.msquareclinic.com`.
3. In Squarespace Domains > DNS:
   - Change `www` CNAME from `ghs.googlehosted.com` to `drmeenaljainot.github.io`.
   - Replace the apex A record with four: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (optionally the four AAAA: `2606:50c0:8000::153`, `8001::153`, `8002::153`, `8003::153`). GitHub then redirects the apex to `www`.
4. Wait for GitHub to issue the HTTPS certificate (minutes to about an hour), then tick **Enforce HTTPS**.

## Phase 2: verify (same day)

- `https://www.msquareclinic.com/`, `http://` and the apex all land on the new site over HTTPS.
- Spot-check 10 old URLs (for example `/occupational-therapy-2/`, `/blogs/effect-of-screen-time/`, `/adhd/`).
- Send and receive a test email on admin@msquareclinic.com.
- View source: no `noindex`; canonical is `https://www.msquareclinic.com/...`.
- Run `check.py`; confirm `sitemap.xml` and `robots.txt` load.

## Phase 3: tell search engines (first week)

1. Search Console: submit `https://www.msquareclinic.com/sitemap.xml`; request indexing for the home page and the three sector pages.
2. Bing Webmaster: submit the sitemap.
3. Google Business Profile (all three sectors): confirm the website link is `https://www.msquareclinic.com/` (same as today, so rankings carry over).
4. Facebook and Instagram bios, Practo, Justdial and Sulekha: same URL, consistent name, address and phone.
5. In Google Sites: unpublish or unlink the custom domain only after one week of stable traffic.

## Expectations and risks

- GitHub Pages cannot send true 301 redirects. Same-path pages keep their URLs, and 6 changed paths use a redirect page with a canonical tag, which Google follows.
- A short ranking wobble of 1 to 3 weeks is normal after any platform move. Keeping the same URLs and domain keeps it small.
- Page text is new, so rankings can move up or down. Watch Search Console weekly.
- The preview at `drmeenaljainot.github.io` must stay `noindex` until this switch; after the switch it serves the same content and canonical points to the real domain.
