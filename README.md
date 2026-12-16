# SliceGuide: independent Cheezious menu guide

## Publish on GitHub Pages
1. Create a public repository. A repository named `YOURUSERNAME.github.io` is best, because robots.txt then works at the site root.
2. Upload everything in this folder, including the hidden `.github` folder. With git:
   `git init && git add . && git commit -m "site" && git branch -M main && git remote add origin REPO_URL && git push -u origin main`
3. Repository **Settings → Pages → Source: GitHub Actions**.
4. Wait for the "Deploy site" run under **Actions** to finish. The site address is worked out automatically.

## config.json
- `site_url`: set this if you use a custom domain, e.g. `https://yourdomain.pk`
- `custom_domain`: e.g. `yourdomain.pk` (also set it in Settings → Pages and at your domain provider)
- `google_verification`: the code from Google Search Console's "HTML tag" method

## Update prices
Edit `data/menu.json`, change `checked` to the date you verified the prices, then push.
Every page, the sitemap and llms.txt rebuild automatically.
Only change `checked` after actually checking: it is shown to visitors and to Google.

## Preview locally
`python3 build.py && python3 -m http.server -d _site` then open http://localhost:8000

## After launch
1. Add the site in Google Search Console and submit `sitemap.xml`.
2. Do the same in Bing Webmaster Tools (Bing's index also feeds some AI assistants).
3. Request indexing for the home, deals and pizza price pages.
