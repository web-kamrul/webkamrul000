# WebKamrul portfolio

Portfolio of Kamrul Islam: https://web-kamrul.github.io/webkamrul000/

Plain HTML, CSS and JavaScript. No framework and no build service, so GitHub Pages serves it as it is.

## Change text, projects or links

1. Edit `tools/build.py` (all page text, the project list and the links) or `tools/posts/` (blog articles).
2. Run `python3 tools/build.py`. It rewrites every HTML page.
3. Commit and push.

After a change in `assets/`, run the build again too: it updates the version number on the CSS and JS links, so visitors get the new files at once.

Colours and spacing are in `assets/css/style.css`. Animations, the menu and the question box are in `assets/js/main.js`.

## Good to know

- There is no contact form. The contact page links to Calendly, WhatsApp and email (`CAL`, `WA` and `MAIL` in `tools/build.py`).
- The blog articles point search engines to the originals on webkamrul.com (canonical link), so the two sites do not compete.
- The previous portfolio is kept on the `backup/old-portfolio` branch.

## Credits

Landscape photos: Pexels (free licence). Fonts: Inter and Instrument Serif (SIL Open Font License, see `assets/fonts/`).
