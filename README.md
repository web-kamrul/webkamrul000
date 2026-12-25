# WebKamrul portfolio

Portfolio of Kamrul Islam: https://web-kamrul.github.io/webkamrul000/

Plain HTML, CSS and JavaScript. No framework and no build service, so GitHub Pages serves it as it is.

## Change text, projects or links

1. Edit `tools/build.py` (all page text, the project list and the links) or `tools/posts/` (blog articles).
2. Run `python3 tools/build.py`. It rewrites every HTML page.
3. Commit and push.

Colours and spacing are in `assets/css/style.css`. Animations, the menu and the forms are in `assets/js/main.js`.

## Good to know

- The contact form uses the same receiver as webkamrul.com: a Google Apps Script that saves each lead to the WebKamrul Leads sheet and emails it. Who gets the email is set by `NOTIFY_EMAIL` in that script.
- The Cloudflare Turnstile widget must list `web-kamrul.github.io` as a hostname, or the form falls back to email and WhatsApp links.
- The blog articles point search engines to the originals on webkamrul.com (canonical link), so the two sites do not compete.
- The previous portfolio is kept on the `backup/old-portfolio` branch.

## Credits

Landscape photos: Pexels (free licence). Fonts: Inter and Instrument Serif (SIL Open Font License, see `assets/fonts/`).
