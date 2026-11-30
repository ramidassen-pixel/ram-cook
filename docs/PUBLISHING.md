# Publishing Ram Cook for free, and helping search engines find it

Nothing here costs money. Never paste a password or secret key into a chat, a file, or this repository.

## 1. Which free host, and why

We checked each provider's own pages on 30 Nov 2026. Free plans change, so look again before relying on them.

| Host | Free plan (from the provider's pages) | Fit for Ram Cook |
|---|---|---|
| **Cloudflare Pages** ✅ recommended | 500 builds/month, up to 20,000 files, 25 MiB per file, works with private GitHub repos. Its limits page lists no bandwidth cap and says nothing against commercial sites. Source: developers.cloudflare.com/pages/platform/limits | Best fit |
| GitHub Pages | Free only for **public** repos. GitHub's limits page says Pages "is not intended for or allowed to be used as a free web-hosting service to run your online business". Source: docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits | Risky for an affiliate site, so not recommended |
| Netlify | Free plan uses a monthly pool of 300 credits. When the pool runs out the site is **paused** until next month. Source: netlify.com/pricing | Works, but a pause would take the site offline |

## 2. Publish on Cloudflare Pages (about 10 minutes)

You need: the GitHub repo with these files in it, and a free Cloudflare account. Use your Ram Cook Gmail and your own password.

1. Go to **dash.cloudflare.com** and sign up.
2. Open **Workers & Pages → Create → Pages → Connect to Git**. The menu names can change slightly; look for "Pages" and "Connect to Git".
3. Allow Cloudflare to access your GitHub. You can give it access to just the Ram Cook repo.
4. Pick the repo, then set:
   - Project name: `ram-cook`. This becomes `ram-cook.pages.dev` if the name is free.
   - Framework preset: **None**
   - Build command: *(leave empty)*
   - Build output directory: **`site`**
5. Click **Save and Deploy**. A minute later the site is live at `https://<project-name>.pages.dev`.
6. If the address isn't `ram-cook.pages.dev`, change `SITE_URL` in `settings.json` to the real address and commit.

From then on, every change you commit to GitHub republishes the site automatically.

**Published ≠ visited.** The site is now reachable by anyone who has the link. Search engines still need to discover it, and visitors still need a reason to come.

## 3. Google Search Console (free)

1. Go to **search.google.com/search-console** and sign in with your Ram Cook Gmail.
2. **Add property → URL prefix** → enter `https://ram-cook.pages.dev/` (your real address).
3. Verify ownership. The simplest way is the **HTML tag**: Google gives you a line like
   `<meta name="google-site-verification" content="...">`.
   Send it to Claude (or paste it into `site/index.html` inside `<head>`), commit, wait a minute, then click **Verify**.
   This code is meant to be public, because it sits in your page's HTML, so it's safe in the repo. It is **not** your password.
4. **Sitemaps** (left menu) → enter `sitemap.xml` → **Submit**.
5. **URL inspection** (top search bar) → paste your home page address → **Request indexing**. Repeat for each important new page.

### Checking whether pages are discovered or indexed

- **Sitemaps report:** shows "Success" and how many URLs Google found in the sitemap.
- **Pages report** (Indexing → Pages): shows *Indexed* and *Not indexed*, with reasons such as "Discovered – currently not indexed" or "Crawled – currently not indexed".
- **URL inspection:** tells you if one page is on Google, and when it was last crawled.
- Data can take several days to appear for a new site.

> Submitting a sitemap or requesting indexing is a **request for discovery**, not a guarantee. Google decides if and when to index a page and where it ranks. New sites often take days to weeks to show up, and some pages may never be indexed.

## 4. Bing (which also feeds other search engines)

1. Go to **bing.com/webmasters** and sign in.
2. Choose **Import from Google Search Console**, which copies your verified site and sitemap. You can also add the site manually and submit `sitemap.xml`.
3. Bing's index also powers results on several other search engines. Yahoo, for example, has long used Bing's results, so this one step covers more than Bing.
4. Optional, later: Bing supports **IndexNow**, which pings search engines when a page changes. It needs a key file in the site. Ask Claude to set it up when you're publishing regularly.

## 5. Playing by the rules (Google spam policies)

- Write original, useful pages from your own knowledge and research.
- Don't mass-produce thin pages, copy text from sellers, or post fake reviews or made-up test results.
- Mark affiliate links with `rel="sponsored nofollow"` (the templates do this) and keep the disclosure next to them.
- Quality beats quantity: a few genuinely helpful reviews do better than many weak ones.

## 6. Free ways to get early visitors (no rule-breaking)

Search traffic usually takes weeks. Sooner, for free:
- Share a genuinely helpful page on your **WhatsApp Status** and with friends who cook.
- Post in **Facebook cooking groups** whose rules allow links. Lead with the tip, not the link.
- Create **Pinterest** pins for each review (Canva has a free plan). Pinterest works like a search engine for recipes and kitchen ideas.
- Answer cooking questions where you have real knowledge (Reddit, Quora), linking only when it actually helps.

**Visitors ≠ clicks ≠ commissions.** A commission needs an approved affiliate account, a visitor who clicks your link, a purchase, and the sale being confirmed. Many programs pay weeks after the sale.
