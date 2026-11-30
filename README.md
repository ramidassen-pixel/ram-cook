# Ram Cook

A free, mobile-friendly cooking and kitchen affiliate blog: plain HTML and CSS, no paid tools, hosted free on Cloudflare Pages.

## What's here

| Path | What it is |
|---|---|
| `settings.json` | Your name, contact email, site address. Edit on GitHub and the build fills them in. |
| `site/index.html` | Home page introducing Ram Cook |
| `site/about.html` | About page, built only from the facts you've provided |
| `site/reviews/review-template.html` | Reusable review page: verified facts with sources, your labelled opinion, "still to check" box, disclosure next to links |
| `site/reviews/index.html` | List of reviews |
| `site/contact.html` | Contact by email (no form, so nothing extra to manage) |
| `site/privacy.html` | Privacy policy matching what the site actually does today |
| `site/disclosure.html`, `site/terms.html` | Affiliate disclosure and terms |
| `site/sitemap.xml`, `site/robots.txt` | Rebuilt automatically |
| `tools/links.csv` | Affiliate links, **only after a program approves you**. Each becomes `/go/name/` |
| `tools/build.py` | Applies settings, builds `/go/` links, sitemap (runs automatically on GitHub) |
| `docs/PUBLISHING.md` | Free hosting, Google Search Console, Bing, early visitors |
| `docs/PRODUCT-RESEARCH.md` | Shortlisted kitchen products with sources |

## Adding a review
1. Copy `site/reviews/review-template.html` to `site/reviews/<product>-review.html`.
2. Fill the brackets. Follow the rules at the top of the file.
3. Change `noindex` to `index, follow` in the new file, and add a card to `site/reviews/index.html` and the home page.
4. Commit. The sitemap updates itself.

## Preview on a computer (optional)
```
python3 tools/build.py
cd site && python3 -m http.server 8000
```

## Optional free features (off by default)
`GOATCOUNTER` (visitor stats, no cookies), `FORM_ENDPOINT` (contact or newsletter form), `WHATSAPP` (chat button). **Update `privacy.html` in the same change when you turn one on.**
