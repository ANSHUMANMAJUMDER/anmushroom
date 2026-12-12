# Arqomira SEO + GitHub Pages deployment

This package keeps the original static HTML/CSS/JavaScript website and builds a crawlable multi-page version for GitHub Pages.

## Included SEO work
- Separate static HTML pages for Home, About, Mushrooms, Spices, Contact and FAQ.
- Separate title, meta description, canonical URL, robots directive and social sharing metadata per page.
- JSON-LD structured data for the organisation, website, page breadcrumbs and product lists.
- `robots.txt`, `sitemap.xml`, `.nojekyll` and a branded `404.html`.
- Static page text in the initial HTML so crawlers can read meaningful content without waiting for client-side rendering.
- Image extraction from the original embedded assets and lazy-loading / image dimension improvements.
- A GitHub Actions workflow that builds and deploys the generated site.

## Required: set the real website URL
The canonical URL and sitemap must use the exact public URL. Do not publish the preview output with the placeholder URL.

In GitHub:
1. Open the repository → **Settings → Secrets and variables → Actions → Variables**.
2. Add repository variable `SITE_URL`.
   - Project site example: `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY`
   - User/organisation site example: `https://YOUR-USERNAME.github.io`
   - Custom domain example: `https://www.yourdomain.com`
3. If using a custom domain, add variable `CUSTOM_DOMAIN` with the exact hostname, e.g. `www.yourdomain.com`. Configure the matching DNS records at your domain provider.
4. Open **Settings → Pages** and choose **GitHub Actions** as the build and deployment source.
5. Push these files to the `main` branch. The workflow builds the `site/` directory and deploys it.

## Local build
Run from this directory:

```bash
python build_seo.py --src source.html --base https://YOUR-USERNAME.github.io/YOUR-REPOSITORY --out site
```

For a custom domain:

```bash
python build_seo.py --src source.html --base https://www.yourdomain.com --out site --cname www.yourdomain.com
```

The generated `site/` directory is the publishable website. If deploying manually with branch-based Pages, publish the contents of `site/` (not the parent package folder).

## Google Search Console
1. Add the exact HTTPS site property in Google Search Console.
2. Verify ownership using the HTML tag method and pass the verification code to the builder:

```bash
python build_seo.py --src source.html --base https://YOUR-PUBLIC-URL --out site --gsc YOUR_GOOGLE_VERIFICATION_CODE
```

3. After deployment, submit `https://YOUR-PUBLIC-URL/sitemap.xml` in Search Console.
4. Use URL Inspection to request indexing for the home, mushrooms, spices, about and contact pages.

## Important notes
- The ZIP did not include an official street address, Google Business Profile URL, or verified social profile set beyond the Facebook URL already present in the source. Those details have not been invented or added to structured data.
- Product prices, certifications, health benefits, stock status and delivery promises are not asserted because the supplied website files do not substantiate them.
- Search ranking is not guaranteed. Google must crawl and index the deployed URLs; Search Console and real-user performance data should be monitored after launch.
