# WoW: Forever gold addons

A static page that sorts gold-making addons for World of Warcraft: Forever by what they do.

- `tools.json`: all addons and websites. Edit this file to add one, or to write a `verdict`. `features` is the list shown under each addon; set `features_partial` to `true` if little is known. Set `tested` to `true` only after trying it in game.
- `python3 scripts/update.py`: refreshes downloads and release dates, then rebuilds the page.
- `python3 scripts/build.py`: only rebuilds `index.html`.
- `goatcounter` in `tools.json`: your GoatCounter code (the part before `.goatcounter.com`). While it is empty, the page counts nothing.

GitHub Pages: Settings, Pages, "Deploy from a branch", `main`, `/ (root)`.
