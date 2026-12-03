"""Render the contribution calendar (light + dark SVG) for the profile README.

By default it draws the animated 3D version (see cal3d.py); add --flat for the static 2D grid.

Usage: GH_TOKEN=... python calendar.py <login> <out_dir> [--flat]
       python calendar.py --demo <out_dir>   # synthetic data, for local preview
       python calendar.py --empty <out_dir>  # blank placeholder until the workflow runs
"""
import json, os, random, sys, urllib.request
from datetime import date, timedelta

CELL, GAP, PAD, LABEL_H = 10, 3, 2, 22
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "light": {"cells": ["#ebebeb", "#c2c2c2", "#8a8a8a", "#4d4d4d", "#111111"], "text": "#6e6e6e"},
    "dark":  {"cells": ["#1f1f1f", "#3f3f3f", "#707070", "#a8a8a8", "#f2f2f2"], "text": "#8b8b8b"},
}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit(f"GraphQL error: {body['errors']}")
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [w["contributionDays"] for w in cal["weeks"]]


def demo(empty=False):
    random.seed(7)
    start = date.today() - timedelta(days=date.today().weekday() + 1 + 52 * 7)
    weeks, total = [], 0
    for w in range(53):
        days = []
        for d in range(7):
            n = 0 if empty else random.choice([0, 0, 0, 1, 2, 3, 5, 8, 13])
            total += n
            lvl = 0 if n == 0 else min(4, 1 + n // 4)
            days.append({"date": str(start + timedelta(days=w * 7 + d)), "contributionCount": n,
                         "contributionLevel": LEVELS[lvl]})
        weeks.append(days)
    return total, weeks


def render(total, weeks, theme):
    t = THEMES[theme]
    width = PAD * 2 + len(weeks) * (CELL + GAP) - GAP
    height = PAD + 7 * (CELL + GAP) - GAP + LABEL_H
    rects = []
    for x, week in enumerate(weeks):
        for day in week:
            y = date.fromisoformat(day["date"]).isoweekday() % 7  # Sunday on top, like GitHub
            fill = t["cells"][LEVELS.index(day["contributionLevel"])]
            rects.append(
                f'<rect x="{PAD + x * (CELL + GAP)}" y="{PAD + y * (CELL + GAP)}" width="{CELL}" '
                f'height="{CELL}" rx="2" fill="{fill}"><title>{day["date"]}: {day["contributionCount"]}</title></rect>'
            )
    legend_y = height - 8
    legend = "".join(
        f'<rect x="{width - PAD - 30 - (5 - i) * (CELL + GAP) + GAP}" y="{legend_y - CELL + 1}" width="{CELL}" '
        f'height="{CELL}" rx="2" fill="{c}"/>' for i, c in enumerate(t["cells"])
    )
    font = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        + "".join(rects)
        + f'<text x="{PAD}" y="{legend_y}" fill="{t["text"]}" {font}>{total} contributions in the last year</text>'
        + f'<text x="{width - PAD - 30 - 5 * (CELL + GAP) - 6}" y="{legend_y}" fill="{t["text"]}" {font} text-anchor="end">less</text>'
        + f'<text x="{width - PAD}" y="{legend_y}" fill="{t["text"]}" {font} text-anchor="end">more</text>'
        + legend
        + "</svg>\n"
    )


def main():
    args = [a for a in sys.argv[1:] if a != "--flat"]
    flat = "--flat" in sys.argv[1:]          # the original static 2D calendar
    if len(args) != 2:
        sys.exit(__doc__)
    who, out = args
    if who in ("--demo", "--empty"):
        total, weeks = demo(empty=who == "--empty")
    else:
        token = os.environ.get("GH_TOKEN")
        if not token:
            sys.exit("GH_TOKEN is not set")
        total, weeks = fetch(who, token)
    os.makedirs(out, exist_ok=True)
    for theme in THEMES:
        with open(os.path.join(out, f"calendar-{theme}.svg"), "w") as f:
            f.write(render(total, weeks, theme) if flat else render3d(total, weeks, theme))


from cal3d import render as render3d  # noqa: E402  (animated 3D version, in the same folder)


if __name__ == "__main__":
    main()
