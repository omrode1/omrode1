# Profile looks

The profile has several looks. `README.md` is whichever one is live; the sources live in `profiles/`.

| look | file | header art |
|---|---|---|
| chess | `profiles/chess.md` | `assets/chess-{light,dark}.svg` |
| anime-sky | `profiles/anime-sky.md` | `assets/sky-{light,dark}.svg` |
| manga-detection | `profiles/manga-detection.md` | `assets/mangadetect-{light,dark}.svg` |
| manga-page | `profiles/manga-page.md` | `assets/mangapage-{light,dark}.svg` |

## Automatic rotation

Every **2 days** the *Switch profile look* workflow moves to the next look, in alphabetical order, wrapping around.
Change `ROTATE_EVERY_DAYS` in `.github/workflows/switch-profile.yml` to rotate more or less often.

## Switch by hand

Actions tab → *Switch profile look* → *Run workflow* → pick `next`, `random` or a specific look → *Run workflow*.
Works from the GitHub mobile app too. The automatic rotation carries on from whatever is showing.

## Add a new look

1. Put its assets in `assets/` and its README in `profiles/<name>.md` (use `assets/...` paths, as the other files do).
2. That's it: it joins the rotation (and `next` / `random`) automatically.
3. Optional: add `<name>` to the `options:` list in the workflow so you can also pick it by name from the dropdown.

## Edit a look

Edit its file in `profiles/`, not `README.md`; the next switch overwrites `README.md`.

## Redraw the header art

`python3 .github/scripts/header.py assets/levi-rizz.gif assets [chess|sky|mangadetect|mangapage]`
