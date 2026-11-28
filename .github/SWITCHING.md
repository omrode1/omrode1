# Switching the profile look

The profile has four looks. `README.md` is whichever one is live; the sources are here in `profiles/`.

| look | file | header art |
|---|---|---|
| chess | `chess.md` | `assets/chess-{light,dark}.svg` |
| anime-sky | `anime-sky.md` | `assets/sky-{light,dark}.svg` |
| manga-detection | `manga-detection.md` | `assets/mangadetect-{light,dark}.svg` |
| manga-page | `manga-page.md` | `assets/mangapage-{light,dark}.svg` |

**To switch:** Actions tab → *Switch profile look* → *Run workflow* → pick a look (or `random`) → *Run workflow*. Works from the GitHub mobile app too.

**To edit a look:** edit the file in `profiles/`, not `README.md` (the next switch overwrites `README.md`).

**To redraw the header art:** `python3 .github/scripts/header.py assets/levi-rizz.gif assets [chess|sky|mangadetect|mangapage]`
