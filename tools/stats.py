"""Each mountain's figures for the Head to head game: stats.js. The builder runs this after each build; to do only this:

    python tools/stats.py

  acres  skiable acres, from the list below. Left out of the game when it's None
  snow   average inches of snow a year, as published, from the list below. Left out the same way
  top    the highest and lowest points of the named trails, in feet, from the laser heights in heights/<id>.js. Resorts
  foot   round theirs up, some by more than 200 feet, so measured ones are fairer to compare
  long   the longest single way down one trail: its name, and its length along the snow in feet
The game counts trails and lifts, and finds the steepest trail, from the maps themselves."""
import json, math
from pathlib import Path
from mountains import FINISHED

ROOT = Path(__file__).parent.parent
FEET = 3.28084
ACRES = {   # from each mountain's Wikipedia page, December 2026, unless a source is given
    "alta": 2614, "bachelor": 4323, "belleayre": 171, "bigsky": 5850, "burke": 260,
    "butternut": 110,       # skicentral.com; onthesnow.com has 100
    "creek": 167, "gore": 428,
    "hickory": 225,         # nyskiblog.com and others; 213 in a 2009 press release
    "hunter": 320, "jackson": 2500, "jaypeak": 385, "killington": 1509, "loveland": 1800,
    "madriver": 115,        # madriverglen.com: the trails, without the woods between them
    "magic": 205,           # onthesnow.com
    "okemo": 667,
    "plattekill": None,     # sources say anything from 75 to 130
    "silverton": 1819,
    "smuggs": 311,          # onthesnow.com and indyskipass.com: the marked terrain
    "snowbird": 2500,
    "snowridge": None,      # sources say 130 or 200
    "steamboat": 3741, "stowe": 485, "sugarloaf": 1360,
    "targhee": 2602,        # grandtarghee.com
    "whiteface": 299,
    "nubsnob": 248,         # nubsnob.com
    "solitude": 1200,       # the resort's 2026-27 trail map
    "revelstoke": 3121,     # revelstokemountainresort.com
}
SNOW = {    # what each resort publishes, from its Wikipedia page, December 2026, unless a source is given. Snow reports on
            # onthesnow.com add up to much less nearly everywhere (Big Sky 265, Belleayre 96), so never mix the two
    "alta": 545, "bachelor": 462,
    "belleayre": 141,       # nyskiblog.com, as advertised
    "bigsky": 400,          # bigskyresort.com, visitors guide
    "burke": 217,           # nyskiblog.com has 200 as advertised
    "butternut": 115, "creek": 65, "gore": 150,
    "hickory": 80,          # skicentral.com and indyskipass.com; nyskiblog.com has 75
    "hunter": 120, "jackson": 459, "jaypeak": 359, "killington": 250, "loveland": 422, "madriver": 250,
    "magic": 145,           # magicmtn.com
    "okemo": 200,           # onthesnow.com, the resort's own figure
    "plattekill": 175,
    "silverton": 400,       # coloradoski.com; Wikipedia has 450 to 500
    "smuggs": 314,          # onthesnow.com, the resort's own figure; Wikipedia has 312
    "snowbird": 500,
    "snowridge": 230,       # snowridge.com
    "steamboat": 400,
    "stowe": 314,           # stowe.com
    "sugarloaf": 200, "targhee": 500, "whiteface": 190,
    "nubsnob": 123,         # also visitcharlevoix.com
    "solitude": 500,
    "revelstoke": 413,      # 10.5 metres
}


def stats(mid):
    text = (ROOT / "heights" / f"{mid}.js").read_text("utf8")
    top, foot, long = -math.inf, math.inf, ("", 0)
    for name, lines in json.loads(text[text.index("] = ") + 4:].rstrip().rstrip(";")).items():
        for line in lines:
            ups = [0]
            for v in line["h"]: ups.append(ups[-1] + v / 10)
            ups = ups[1:]; each = (len(ups) - 1) // len(line["d"]); steps = [d / each for d in line["d"] for _ in range(each)]
            top, foot = max(top, *ups), min(foot, *ups)
            snow = sum(math.hypot(d, b - a) for d, a, b in zip(steps, ups, ups[1:]))
            if snow > long[1]: long = (name, snow)
    row = {"top": round(top * FEET), "foot": round(foot * FEET), "long": [long[0], round(long[1] * FEET)]}
    if mid not in ACRES: print(f"check: {mid} has no skiable acres in tools/stats.py, so Head to head won't ask about them")
    if mid not in SNOW: print(f"check: {mid} has no yearly snowfall in tools/stats.py, so Head to head won't ask about it")
    return {k: v[mid] for k, v in (("acres", ACRES), ("snow", SNOW)) if v.get(mid)} | row


def save():
    rows = {f.stem: stats(f.stem) for f in sorted((ROOT / "heights").glob("*.js")) if f.stem in FINISHED}
    js = "// Each mountain's figures for the Head to head game. Written by tools/stats.py, which says what they are.\nwindow.MOUNTAIN_STATS = {\n"
    js += ",\n".join(f'  "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in rows.items()) + "\n};\n"
    (ROOT / "stats.js").write_text(js, "utf8", newline="\n")


if __name__ == "__main__": save()
