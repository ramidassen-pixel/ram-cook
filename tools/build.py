#!/usr/bin/env python3
"""
One command that prepares the whole site. Uses only the Python standard library.

    python3 tools/build.py

It does three things:
  1. PERSONALIZE  - copies your values from settings.json into every page
                    (site name, URL, WhatsApp, analytics, form endpoint...).
                    Safe to re-run: change settings.json any time and run again.
  2. SHORT LINKS  - turns tools/links.csv into clean affiliate links:
                    yoursite.com/go/product-1/  ->  your long affiliate URL.
                    Creates site/go/<slug>/index.html (works on every host) and
                    site/_redirects (instant server redirects on Cloudflare Pages / Netlify).
  3. SEO FILES    - rebuilds site/sitemap.xml and site/robots.txt from your pages.

You don't even need a computer: the GitHub Action in .github/workflows/build.yml
runs this automatically every time you edit settings.json, links.csv or a page on GitHub.
"""
import csv
import datetime as dt
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SETTINGS = os.path.join(ROOT, "settings.json")
APPLIED = os.path.join(ROOT, "tools", ".applied.json")
LINKS = os.path.join(ROOT, "tools", "links.csv")
TEXT_EXT = (".html", ".xml", ".txt", ".js", ".css", ".json", ".webmanifest")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def site_files():
    for dirpath, _, files in os.walk(SITE):
        for name in files:
            if name.endswith(TEXT_EXT):
                yield os.path.join(dirpath, name)


# ------------------------------------------------------------------ 1. personalize
def personalize():
    s = load_json(SETTINGS, {})
    s = {k: str(v).strip() for k, v in s.items()}
    s["SITE_URL"] = s.get("SITE_URL", "").rstrip("/")
    s["WHATSAPP"] = re.sub(r"\D", "", s.get("WHATSAPP", ""))
    name = s.get("AUTHOR_NAME", "") or s.get("SITE_NAME", "") or "A"
    s["AUTHOR_INITIAL"] = name[:1].upper()

    previous = load_json(APPLIED, {})
    # These live only in <meta name="..."> tags, so they are re-set exactly every run.
    meta_keys = {"GOATCOUNTER": "goatcounter", "GA4": "ga4", "WHATSAPP": "whatsapp", "FORM_ENDPOINT": "form-endpoint"}
    changed = 0
    for path in site_files():
        with open(path, encoding="utf-8") as f:
            text = f.read()
        new = text
        is_html = path.endswith(".html")
        for key, value in s.items():
            safe = html.escape(value, quote=True) if is_html else value
            if key in meta_keys:
                if is_html:
                    new = re.sub(r'(<meta name="%s" content=")[^"]*(")' % meta_keys[key],
                                 lambda m: m.group(1) + safe + m.group(2), new)
                continue
            if key == "AUTHOR_INITIAL":
                new = re.sub(r'(<div class="avatar">)[^<]*(</div>)', lambda m: m.group(1) + safe + m.group(2), new)
                continue
            # first run: fill the __PLACEHOLDER__
            new = new.replace("__%s__" % key, safe)
            # later runs: swap the value used last time for the new one
            old = previous.get(key)
            if old and old != value and len(old) >= 3:
                old_safe = html.escape(old, quote=True) if is_html else old
                new = new.replace(old_safe, safe)
        if new != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            changed += 1
    # empty settings leave the meta tag empty, which main.js treats as "off"
    with open(APPLIED, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)
    print("personalize: updated %d files" % changed)
    return s


# ------------------------------------------------------------------ 2. short links
REDIRECT_PAGE = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<title>Redirecting…</title>
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer-when-downgrade">
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
<script>location.replace({url_js});</script>
</head><body style="font-family:system-ui,sans-serif;text-align:center;padding:40px">
<p>Taking you to the store… <a href="{url}" rel="sponsored nofollow">Click here if nothing happens</a>.</p>
</body></html>
"""


def short_links():
    if not os.path.exists(LINKS):
        print("links: no tools/links.csv, skipped")
        return
    go_dir = os.path.join(SITE, "go")
    os.makedirs(go_dir, exist_ok=True)
    rows, redirects, errors = [], [], []
    with open(LINKS, encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            slug = (row.get("slug") or "").strip().lower()
            url = (row.get("affiliate_url") or "").strip()
            if not slug and not url:
                continue
            if not SLUG_RE.match(slug):
                errors.append("line %d: slug '%s' must be lowercase letters, numbers and dashes" % (i, slug))
                continue
            if not url.startswith(("https://", "http://")):
                errors.append("line %d: url for '%s' must start with https://" % (i, slug))
                continue
            rows.append((slug, url))

    keep = set()
    for slug, url in rows:
        d = os.path.join(go_dir, slug)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(REDIRECT_PAGE.format(url=html.escape(url, quote=True), url_js=json.dumps(url)))
        redirects.append("/go/%s %s 302" % (slug, url))
        redirects.append("/go/%s/ %s 302" % (slug, url))
        keep.add(slug)

    # remove pages for links you deleted from the CSV
    for name in os.listdir(go_dir):
        p = os.path.join(go_dir, name)
        if os.path.isdir(p) and name not in keep:
            for fn in os.listdir(p):
                os.remove(os.path.join(p, fn))
            os.rmdir(p)

    with open(os.path.join(SITE, "_redirects"), "w", encoding="utf-8") as f:
        f.write("# Auto-generated from tools/links.csv by tools/build.py. Edit the CSV, not this file.\n")
        f.write("\n".join(redirects) + "\n")
    print("links: %d short links ready" % len(rows))
    for e in errors:
        print("links WARNING:", e)


# ------------------------------------------------------------------ 3. sitemap + robots
def seo_files(settings):
    base = settings.get("SITE_URL", "").rstrip("/") or "https://example.com"
    today = dt.date.today().isoformat()
    urls = []
    for path in sorted(site_files()):
        if not path.endswith(".html"):
            continue
        rel = os.path.relpath(path, SITE).replace(os.sep, "/")
        if rel.startswith("go/") or rel == "404.html" or re.match(r"google[0-9a-f]+\.html$", rel):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if re.search(r'<meta name="robots" content="noindex', text):
            continue
        loc = base + "/" + (rel[:-10] if rel.endswith("index.html") else rel[:-5])  # Cloudflare Pages serves /page, redirecting /page.html
        prio = "1.0" if rel == "index.html" else ("0.9" if rel.startswith(("compare/", "reviews/", "guides/")) else "0.7")
        if rel in ("privacy.html", "terms.html", "disclosure.html", "contact.html"):
            prio = "0.3"
        urls.append("  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (html.escape(loc), today, prio))
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.write("\n".join(urls) + "\n</urlset>\n")
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write("User-agent: *\nAllow: /\nDisallow: /go/\n\nSitemap: %s/sitemap.xml\n" % base)
    print("seo: sitemap.xml has %d pages, robots.txt written" % len(urls))


if __name__ == "__main__":
    if not os.path.isdir(SITE):
        sys.exit("Run this from the repository (site/ folder not found).")
    s = personalize()
    short_links()
    seo_files(s)
    print("Done. Your site is in the site/ folder.")
