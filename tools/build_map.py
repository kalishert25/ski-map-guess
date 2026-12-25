"""Bakes a mountain into maps/<id>.js + maps/<id>.webp from open data.

    python tools/build_map.py gore

Needs numpy and Pillow. Trails and lifts come from OpenStreetMap (ODbL), terrain from
the AWS "terrarium" elevation tiles, and the steepness of each trail from USGS laser
heights. Downloads are kept in tools/cache.
To add a mountain, add an entry to MOUNTAINS, run this, and add a <script> tag for
the new maps/<id>.js in index.html.
"""
import io, json, math, random, sys, time, urllib.error, urllib.parse, urllib.request
from collections import OrderedDict
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import widths

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "tools" / "cache"
UA = {"User-Agent": "trail-game/1.0"}

MOUNTAINS = {
    "gore": {
        "fast_lifts": {"Adirondack Express", "Hudson Chair", "Burnt Ridge Quad"},
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "name": "Gore Mountain",
        "place": "North Creek, New York",
        "bbox": (43.62, -74.08, 43.73, -73.94),   # south, west, north, east
        "bearing": 288, "view": (1.0, .8),                          # compass direction you look, base to summit
        # OSM spellings to tidy; segments that end up with one name become one trail
        "trees": (14, 1.1), "forest": (.82, .92), "snow": .35,
        "rename": {
            "Double Barrel(Left Barrell)": "Double Barrel",
            "Double Barrell(Right Barrel)": "Double Barrel",
            "Chatimac Glades": "Chatiemac Glades",
            "Lower Sleighride(Park)": "Lower Sleighride",
            "The Trench": "The Trench Glade",
            "Forever Wild": "Forever Wild Glade",
            "The Dark Side Glades": "Darkside Glades",
            "McIntyre Glades": "MacIntyre Glades",
            "Santinoni": "Santanoni",
            "Mica Park": "Mica",
            **dict.fromkeys(["Joes Run", "Half pipe", "Ski Bowl Park"], ""),    # not on the resort's map
            "Twisters Little Sister": "Twister's Little Sister",
            "Eagles Nest Crossover": "Eagle's Nest Crossover",
            "Straigh Brook Quad": "Straight Brook Quad",
        },
        # OSM ways that stop short: points to add to the end
        "extend": {1138455067: [(43.6759984, -74.0078775)]},   # Sagamore Glades, to the top of The Gully
        "skip_ways": {1218301451},                 # stub line duplicating the Darby Woods area
        "levels": {"46er": "expert", "Forever Wild Glade": "mid"},
        "glades": {"Darby Woods", "Double Barrel", "High Pines", "Birch Bark Alley",
                   "The Narrows", "Rabbit Run"},
    },
    "whiteface": {
        "fast_lifts": {"Face Lift", "The Notch"},
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 500,
        "name": "Whiteface Mountain",
        "place": "Wilmington, New York",
        "bbox": (44.33, -73.94, 44.42, -73.83),
        "bearing": 278,
        "view": (0.30, 0.68),                      # overrides FORWARD, LIFT for this mountain
        "trees": (10.5, 1.1), "forest": (.82, .87),
        # real tree cover; the Slides are opened along their lines, checked against an aerial photo
        "woods": .5,
        "woods_fix": [
            (0.62, [(44.3636, -73.9075), (44.364, -73.904), (44.3645, -73.9022), (44.3655, -73.9005), (44.3662, -73.9),
                 (44.3676, -73.899), (44.3688, -73.901), (44.369, -73.905), (44.3675, -73.9075)]),   # the summit: scrub too short for the tree heights
            (0, [(44.36578, -73.90141), (44.36596, -73.89953), (44.36602, -73.89794), (44.36603, -73.89684), (44.3661, -73.89536),
                 (44.36603, -73.89387), (44.36574, -73.89389), (44.36578, -73.89535), (44.36568, -73.89681), (44.36565, -73.89791),
                 (44.36556, -73.89947), (44.36535, -73.90133)]),   # The Slides
            (0, [(44.36671, -73.90041), (44.36662, -73.9), (44.36642, -73.89919), (44.36631, -73.89877), (44.36619, -73.89809),
                 (44.36604, -73.89725), (44.36572, -73.89736), (44.36586, -73.8982), (44.36597, -73.8989), (44.36607, -73.89935),
                 (44.36626, -73.90016), (44.36633, -73.90055)]),   # The Slides
            (0, [(44.36746, -73.89931), (44.3672, -73.8988), (44.36697, -73.89826), (44.36664, -73.8971), (44.36646, -73.89617),
                 (44.36612, -73.89475), (44.36581, -73.89489), (44.36613, -73.89631), (44.3663, -73.89726), (44.36661, -73.89848),
                 (44.36685, -73.8991), (44.36709, -73.89964)]),   # The Slides
            (0, [(44.36815, -73.89865), (44.3677, -73.8968), (44.36742, -73.89591), (44.36696, -73.89508), (44.36669, -73.8945),
                 (44.36598, -73.89372), (44.3658, -73.89404), (44.36647, -73.89481), (44.36669, -73.89534), (44.36712, -73.89616),
                 (44.36734, -73.89697), (44.36778, -73.89883)]),   # The Slides
            (0, [(44.36904, -73.89572), (44.36862, -73.89459), (44.36821, -73.89387), (44.36761, -73.89319), (44.36686, -73.89259),
                 (44.3662, -73.89199), (44.36608, -73.89224), (44.36674, -73.89286), (44.36747, -73.89348), (44.36803, -73.89413),
                 (44.36839, -73.89479), (44.36878, -73.8959)]),   # The Slides
            (0, [(44.366, -73.89381), (44.3658, -73.89324), (44.3653, -73.89279), (44.36504, -73.89243), (44.36463, -73.89191),
                 (44.36424, -73.89171), (44.36416, -73.89204), (44.36449, -73.89221), (44.36487, -73.89269), (44.36515, -73.89307),
                 (44.36562, -73.89349), (44.36577, -73.89396)]),   # Slide Out
        ],
        # short, frosted trees on the summit and between the Slides, from a winter photo
        "alpine": [(44.3636, -73.9075), (44.364, -73.904), (44.3645, -73.9022), (44.3654, -73.9), (44.3654, -73.8965),
                   (44.3656, -73.895), (44.3665, -73.8948), (44.3676, -73.8964), (44.3686, -73.8982), (44.3692, -73.901),
                   (44.369, -73.905), (44.3675, -73.9075)],
        "rename": {
            "U. Valley": "Upper Valley",
            "L. Valley": "Lower Valley",
            "Flying squirrel": "Flying Squirrel",
            "1,900 Road": "1900 Road",
            "2,200 Road": "2200 Road",
            "Bobcat Shoot": "Bobcat Chute",
            "Connector": "Victoria Connector",
            "Round-A-Bout": "Round-a-bout",
            "Lookout Mountain Triple": "Lookout Mountain",
            **{f"Slide {n}": "The Slides" for n in range(1, 6)},   # one name on the resort's map
        },
        "skip_ways": {205297074, 205297077},       # Slides 6 and 7: over the back, not on the resort's map
        "split": {1155877290: (44.3609702, -73.884194, "High Country Road")},   # at Lower Empire
        # on the resort's map but not in OSM: ends sit on real junctions, the line between is an estimate
        "add": [
            ("Pipe Dream", "advanced", [(44.35647, -73.89208), (44.35657, -73.89165), (44.35675, -73.89120),
                                        (44.35695, -73.89080)]),
            ("Toll House", "intermediate", [(44.35666, -73.87332), (44.35640, -73.87290), (44.35612, -73.87259)]),
            ("Fox Island", "easy", [(44.35609, -73.86808), (44.35583, -73.86740), (44.35542, -73.86650),
                                    (44.35505, -73.86565), (44.35460, -73.86485), (44.35410, -73.86420),
                                    (44.35365, -73.86362), (44.35320, -73.86279)]),
        ],
        # the resort's ratings, where OSM differs
        "levels": {
            **dict.fromkeys(["Ausable Run", "Wolf", "Wolf Run", "Brookside", "Danny's Bridge", "Valvehouse Road"], "easy"),
            **dict.fromkeys(["2200 Road", "On Ramp", "Lower Mackenzie", "Broadway", "Off Broadway"], "mid"),
            **dict.fromkeys(["Blazer's Bluff", "Lookout Below"], "expert"),
        },
        "glades": set(),
        # off-piste slides: played with the glades, always rated expert
        "slides": {"The Slides", "Slide Out"},
        "extras": "glades and slides",
    },
    "madriver": {
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "name": "Mad River Glen",
        "place": "Fayston, Vermont",
        "bbox": (44.187, -72.955, 44.215, -72.895),   # stops short of Sugarbush, just south
        "bearing": 228,
        "rename": {
            "Robin/Wren": ("Robin", "Wren"),       # shared stretch: counts as either
            "Slalom hill": "Slalom Hill",
            "Grass Hopper": "Grasshopper",
            "S-turn": "S-Turn",
            "Callie's Corner Handle Tow": "Handle Tow",
            "Practice Slope Double": "Practice Slope Chair",
            "Sunnyside Double": "Sunnyside Chair",
            "Birdland Double": "Birdland Chair",
            "Ben's Glade": "",                     # not on the resort's map
        },
        "skip_ways": set(),
        "glades": set(),
        # not glades, whatever the tags or name say: the resort's map shows them as plain trails
        "runs": {"Paradise", "Upper Glade", "Lower Glade", "Ferret", "Marten", "Gazelle Glades"},
        "levels": {"Gazelle Glades": "hard"},      # ratings OSM lacks
        # OSM ways with the wrong name: both are tagged Lark
        "ways": {1447285299: "Chipmunk Bowl", 1451774348: "Chipmunk Bowl"},
        # OSM way that is really two trails: (lat, lon) where the second starts, and its name.
        "split": {31478031: (44.19854, -72.92247, "Lower Lift Line")},   # at the Bunny crossing
        "trees": (9, 1.35), "evergreens": (.10, .45), "forest": (.91, .96), "snow": .2,
    },
    "plattekill": {
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "name": "Plattekill Mountain",
        "place": "Roxbury, New York",
        "bbox": (42.265, -74.685, 42.315, -74.625),
        "bearing": 270,
        "rename": {
            "I think I can": "I Think I Can",
            "Just do it": "Just Do It",
            "Wing it": "Wing It",
            "Shredded Mozzeralla": "Shredded Mozzarella",
        },
        "ways": {882156013: "Switchback"},      # its second entrance, from the top of Blockbuster
        "split": {
            827925421: (42.28507, -74.66150, "Overlook", "Express Lane"),   # at Northface
            827924012: (42.29347, -74.65511, "Lower Powder Puff"),          # at Crossover
            882156020: (42.29100, -74.65981, "Rocket"),                     # at Bail Out
        },
        # on the resort's map but not in OSM: ends sit on real trails, the line between is an estimate
        "add": [
            ("Drop In", "intermediate", [(42.28513, -74.65819), (42.28555, -74.65808), (42.28597, -74.65787)]),
            ("Whiskey's Way", "intermediate", [(42.29265, -74.65650), (42.29235, -74.65600), (42.29205, -74.65555),
                                               (42.29178, -74.65500), (42.29155, -74.65455), (42.29118, -74.65425),
                                               (42.29084, -74.65386)]),
            ("Rascal's Flats", "easy", [(42.29344, -74.65549), (42.29315, -74.65500), (42.29293, -74.65420),
                                        (42.29283, -74.65330), (42.29280, -74.65240), (42.29282, -74.65150),
                                        (42.29287, -74.65090), (42.29294, -74.65053)]),
        ],
        "levels": {"Home Run": "mid"},
        "skip_ways": set(),
        "glades": set(),
        "trees": (10, 1.5), "evergreens": (0, .04),
    },
    "belleayre": {
        "fast_lifts": {"Belleayre Express"},
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "name": "Belleayre Mountain",
        "place": "Highmount, New York",
        "bbox": (42.11, -74.54, 42.16, -74.475),
        "bearing": 230,
        "rename": {
            "Winisook": "Winnisook",
            "Winnisook Glade": "Winnisook Glades",
            "Chippewa Glade": "Chippewa Glades",
            "Lift Line Glade": "Lift Line Glades",
            "Dreamcatcher Glade": "Dreamcatcher Glades",
            "Deer Run Lower": "Lower Deer Run",
            # not named as trails on the resort's map
            **dict.fromkeys(["Connector", "Skier Bridge", "Easy Out", "Papoose Landing Learning Area",
                             "Teepee Flats Learning Area"], ""),
        },
        # Highmount, the closed ski area next door, and the link to it
        "skip_ways": {*range(1362769392, 1362769419), 158017195},
        "split": {
            158022260: (42.12774, -74.50986, "Onteora"),        # at Howes Highway
            158022248: (42.12563, -74.51076, "Wanatuska"),      # at the cross trail below the ridge
        },
        # many trails here start black and finish blue, so each piece keeps its own rating
        "mixed": True,
        "way_levels": {
            158022260: ("expert", "mid"), 158022248: ("hard", "mid"),
            158089779: "hard",                                  # Cathedral Brook
            385864860: "easy",                                  # Chinook
        },
        # on the resort's map but not in OSM: the position is an estimate
        "add": [("Area 15", "intermediate", [(42.13274, -74.50338), (42.13325, -74.50303), (42.13380, -74.50258),
                                             (42.13418, -74.50219)])],
        "glades": set(),
        "trees": (10.5, 1.2), "evergreens": (.15, .50), "forest": (.86, .93), "snow": .3,
    },
    "hunter": {
        "fast_lifts": {"Kaatskill Flyer", "Broadway Express", "Northern Express", "Zephyr Express"},
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "name": "Hunter Mountain",
        "place": "Hunter, New York",
        "bbox": (42.165, -74.265, 42.225, -74.185),
        "bearing": 214, "view": (.80, 1.0),
        "rename": {
            "Colonel's Alternate": "The Colonel's Alternative",
            "Gun-Hill Road": "Gun Hill Road",
            "Heuga Express": "Jimmy Huega",
            "Woodstock": "Woodstock Glades",
            "Broadway": "",                        # short link, not named on the resort's map
            "Both Taylor's": ("Upper Taylor's Run", "Taylor's Run"),    # see "split"
            "Otis": "Otis Quad",
            "20th Century Quad": "20th Century Limited",
            "PL Pony Lift": "",
        },
        "ways": {
            48386088: "Upper East Side Drive",
            1353840928: "Belt Parkway Bypass",
        },
        "split": {
            47793902: (42.20022, -74.22564, "Milky Way", "Lower East Side Drive"),              # where it meets the F Lift
            774855218: (42.20942, -74.23343, "Lower Sleepy Hollow", "Upper Sleepy Hollow"),     # at Overlook
            386023555: (42.20247, -74.20769, "Madison Square"),                                 # at Briar Patch
            386023561: (42.20352, -74.20849, "Gramercy Park"),                                  # at Grand Concourse
            # OSM's Central Park is the run beside the Otis lift: Macombs. The real one is added below
            386023558: (42.19757, -74.21105, "Macombs", ""),
            386023554: (42.19724, -74.21048, "Rip Van Winkle"),                                 # at the top of the Otis
            # the resort's map runs the two names together between the crossings with Clair's Way
            547363341: [(42.20134, -74.23500, "Both Taylor's", "Upper Taylor's Run"), (42.20191, -74.23662, "Taylor's Run")],
            # its ends are links across the slope
            386023552: [(42.19797, -74.21027, "Rip Van Winkle", ""), (42.19955, -74.20980, "")],
        },
        # on the resort's map but not in OSM: traced from clearings in aerial photos, or estimated in open slopes and woods
        "add": [
            ("Central Park", "intermediate", [(42.19742, -74.21131), (42.19801, -74.21136), (42.19851, -74.21125),
                                              (42.19883, -74.21117), (42.19922, -74.21103), (42.19960, -74.21091),
                                              (42.19985, -74.21079), (42.20013, -74.21082), (42.20045, -74.21076),
                                              (42.20069, -74.21065), (42.20093, -74.21028), (42.20126, -74.21012)]),
            ("Mad Box", "advanced", [(42.20206, -74.22934), (42.20218, -74.22917), (42.20231, -74.22896),
                                     (42.20242, -74.22872), (42.20250, -74.22851), (42.20253, -74.22839)]),
            ("The Milky Glades", "advanced", [(42.20016, -74.22500), (42.19980, -74.22431), (42.19961, -74.22329),
                                              (42.19953, -74.22243), (42.19945, -74.22186)]),
            ("Park Avenue", "advanced", [(42.19971, -74.21603), (42.20003, -74.21566), (42.20041, -74.21514),
                                         (42.20094, -74.21457), (42.20143, -74.21400), (42.20193, -74.21343),
                                         (42.20234, -74.21297), (42.20276, -74.21246), (42.20323, -74.21194),
                                         (42.20359, -74.21166)]),
            ("Park Avenue West", "advanced", [(42.20193, -74.21403), (42.20236, -74.21371), (42.20274, -74.21331),
                                              (42.20304, -74.21280), (42.20329, -74.21223)]),
            ("KMC Drive", "easy", [(42.20352, -74.21589), (42.20389, -74.21619), (42.20410, -74.21589),
                                   (42.20412, -74.21511), (42.20429, -74.21447), (42.20448, -74.21383),
                                   (42.20448, -74.21325), (42.20448, -74.21277)]),
            ("Bucky's Run", "easy", [(42.20356, -74.21083), (42.20385, -74.21025), (42.20402, -74.20979),
                                     (42.20412, -74.20936), (42.20425, -74.20886)]),
        ],
        # no longer runs (OSM: closed in 2016), kept on purpose. The ends are OSM's, the points between are for towers
        "add_lifts": [("Highlands Poma", "platter", [(42.19688, -74.21050), (42.19641, -74.21065), (42.19594, -74.21081), (42.19547, -74.21096)])],
        "levels": {"Grand Concourse": "easy", "Which Way Glades": "hard"},
        "skip_ways": set(),
        "glades": set(),
        "runs": {"Empire Trail"},                  # tagged gladed, a plain trail on the resort's map
        "trees": (8, 1.5), "evergreens": (.40, .10), "forest": (.94, .84), "snow": .4,
    },
    "stowe": {
        "fast_lifts": {"FourRunner Quad", "Sensation Quad", "Sunny Spruce Quad", "Sunrise Six"},
        "name": "Stowe",
        "place": "Stowe, Vermont",
        "bbox": (44.495, -72.835, 44.5545, -72.735),        # stops short of Smugglers' Notch, over the ridge
        # Spruce Peak climbs across the view, so look down more steeply to keep its trails apart
        "bearing": 270, "view": (1.0, .8), "margin": 500, "foreground": 1900, "backdrop": 700,
        "rename": {
            "Upper Toll Road": "Toll Road",
            "Upper Lookout": "Lookout",
            "Main Street": "Main Street Race",
            "Gondola Skyride": "Gondola",
            "Over Easy Transfer Gondola": "Over Easy Gondola",
            # not named on the resort's map
            **dict.fromkeys(["#1 Cut Across", "#2 Cut Across", "Armando's Alley", "Jug Handle"], ""),
        },
        "ways": {
            458074740: "Upper Perry Merrill", 1241791978: "Upper Perry Merrill",
            84506966: "Upper Smugglers", 84506967: "Smugglers",
            203822052: "Football Fields",                       # OSM: Lower Main Street, which is the next run over
            203937481: "", 203822061: "",                       # a link to Maiden Lane; the lift line below Spruce Line
            46350308: "Sunrise Six",
        },
        "split": {
            85361196: (44.52050, -72.79590, "Toll Road"),       # turns green at the top of the Sunrise Six
            84506951: (44.54013, -72.77750, "Lower Main Street"),       # at Base Camp Road
            84506952: (44.53966, -72.77782, ""),                # at Football Fields
            84506953: (44.54774, -72.78235, ""),                # at Smugglers
        },
        "mixed": True,
        "way_levels": {
            85361196: ("mid", "easy"),                          # Toll Road
            203936108: "mid",                                   # Lower National
            84506951: ("hard", "mid"), 84506952: "hard", 203822058: "hard", 84506965: "hard",    # the Main Streets
            84506966: "hard",
            204474671: "park", 204474668: "park",               # Lower Standard, Lower Gulch
        },
        # on the resort's map but not in OSM: the position is an estimate
        "add": [("Midway Park", "freeride", [(44.53045, -72.79000), (44.53048, -72.78930), (44.53042, -72.78860),
                                             (44.53030, -72.78790)])],
        # Gondola base building; the end of the Stowe Derby Trail, off to the cross-country center
        "skip_ways": {448606064, 684185091, 684185092},
        "glades": set(),
        "trees": (12, 1.2), "evergreens": (.12, .85), "forest": (.86, .85), "snow": .5,
        "village": True, "widths": True, "layout": True,
    },
    "killington": {
        "name": "Killington",
        "place": "Killington, Vermont",
        "bbox": (43.585, -72.850, 43.634, -72.735),
        "bearing": 245, "margin": 500, "foreground": 1900, "backdrop": 330,
        "rename": {
            **{f"{n}{dash}{part}": n for n in ("Bunny Buster", "Cascade", "Catwalk", "Conclusion", "Double Dipper", "East Fall",
                                               "Great Bear", "Great Northern", "Home Stretch", "Mouse Run", "Royal Flush",
                                               "Skyeburst", "Skyelark", "The Jug", "Vertigo")
               for dash in (" - ",) for part in ("Upper", "Middle", "Lower")},
            "Cascade - Headwall": "Cascade", "Vertigo - Headwall": "Vertigo Headwall",
            "Highline Race Trail": "Highline", "Home Run": "Homerun", "Launch Pad": "Launchpad",
            "Learn To Ski And Ride Area": "Learn to Ski & Ride Area", "Skye Hawk": "Skyehawk", "Skyebits": "Skye Bits",
            "Stash Way": "Stashway", "Sundog": "Sun Dog", "The North Way": "The Northway", "Treezy Zone": "Treezy",
            "Northbrook Crossover": "Snowshed Crossover",
            "Snowdon Six": "Snowdon Six Express", "Snowdon Triple": "Snowdon Quad",     # replaced in 2026, on nearly the same line
            # not named on the resort's map
            **dict.fromkeys(["Cascade Runout", "Low Traverse", "Magic Snow Play Park"], ""),
        },
        "ways": {
            204693641: "", 1509387664: "", 204493072: "",       # links: Great Eastern's loop, Dream Maker Headwall, below Catwalk
            204693614: "", 1092907192: "", 1092907193: "",      # OSM: Sunrise Trail, but to condos away from the ski map's
            204704940: "Snowshed Crossover",
            1509390699: "Grizzly",
            204851358: "Dream Maker",                           # OSM: Superpipe
        },
        "split": {
            204614059: (43.60556, -72.80527, "Bear Trax"),      # turns green at the South Ridge Link
            204851365: (43.60615, -72.78565, "Grizzly"),        # where the way down from Skyeburst joins
        },
        "mixed": True,
        "way_levels": {
            204614059: ("mid", "easy"),
            204493089: "expert",                                # Catwalk
            1447279274: "expert", 1508746077: "expert",         # Conclusion
            204490184: "hard", 907958049: "hard",               # Great Bear
            204493078: "mid", 204493090: "mid", 204689779: "mid",       # High Traverse, Homerun, Nivis Walk
            1509284158: "mid", 1509279995: "mid",               # Pipe Dream, The Stash
        },
        # on the resort's map but not in OSM: the position is an estimate
        "add": [("Ledgewood Yurt Trail", "intermediate", [(43.61560, -72.79253), (43.61615, -72.79320), (43.61690, -72.79365),
                                                          (43.61754, -72.79358)])],
        # closed runs OSM still lists; the old Devil's Fiddle lift; station buildings
        "skip_ways": {1509390706, 1509390705, 1509390702, 1509284160, 1509390703, 1509390707, 1509390701, 1509390700, 1509391101,
                      1509284162, 1509284163, 1509284161, 1509390704, 1509284164, 1509284165,
                      1496324388, 1436051077, 1436051079, 1436473708, 1436473709},
        "glades": set(),
        "fast_lifts": {"Ramshead Express Quad", "Skye Peak Express Quad", "Snowshed Express Quad", "Snowdon Six Express",
                       "Needle's Eye Express Quad", "Superstar Express Six"},
        "trees": (11, 1.1), "evergreens": (.42, .92), "forest": (.86, .87), "snow": .5,
        "village": True, "widths": True, "layout": True,
    },
    "snowridge": {
        "name": "Snow Ridge",
        "place": "Turin, New York",
        "bbox": (43.620, -75.445, 43.665, -75.395),
        "bearing": 270,
        "rename": {
            "Sapline Glades": "Sap Line Glades",
            "Ridge Runner": "Ridge Runner Chair",
        },
        "ways": {20100488: "Snow Pocket T-Bar", 1333776758: "Bunny Bowl Carpet"},     # lifts that share a trail's name
        "split": {1333776782: (43.64363, -75.42380, "Snowy Meadows")},       # the bottom loop of Easy Rider
        "levels": {"South Park": "park", "North Park": "park", "Lower Gulf Glade": "expert"},
        "skip_ways": {256605901},                  # Snowy Meadows Chair: not on the resort's map
        "glades": set(),
        "trees": (8, 1.45), "evergreens": (.35, .20), "forest": (.92, .86), "snow": .4,
        "village": (43.630, -75.4238, 43.650, -75.395),       # leaves out a road over the back
        # the open base that joins the Snow Pocket side to the rest, past the tubing park
        "clear": [[(43.6368, -75.4214), (43.6376, -75.4222), (43.63835, -75.42225), (43.6389, -75.4219), (43.6396, -75.4205),
                   (43.6391, -75.4202), (43.6378, -75.4202), (43.6368, -75.4203)]],
        # the trees left standing there, on the resort's map and in the tree heights: two beside the tubing park, two alone
        "clumps": [[(43.63800, -75.42185), (43.63845, -75.42190), (43.63860, -75.42145), (43.63865, -75.42120),
                    (43.63835, -75.42125), (43.63812, -75.42150)],
                   [(43.63830, -75.42080), (43.63880, -75.42080), (43.63900, -75.42050), (43.63880, -75.42030), (43.63805, -75.42030)],
                   [(43.63912, -75.42095), (43.63923, -75.42111), (43.63934, -75.42095), (43.63923, -75.42079)],
                   [(43.63732, -75.42185), (43.63743, -75.42201), (43.63754, -75.42185), (43.63743, -75.42169)]],
        "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "hickory": {
        "name": "Hickory Ski Center",
        "place": "Warrensburg, New York",
        "bbox": (43.455, -73.850, 43.500, -73.785),
        "bearing": 164,
        "rename": {
            "Jack Rabbit": "Jackrabbit",
            "Lodgr Run": "Lodge Run",
            "Snow Shoe Glade": "Snowshoe Glade",
            "chute": "Snowshoe Glade",             # its top, from the end of Ridge Run
            "Beatnik Glade": "Lower Beatnik",
            "Poma #1": "Poma 1", "Poma #2": "Poma 2", "Rope Tow": "Pony Lift",
        },
        "split": {
            1212604285: (43.47340, -73.81555, "Lower Peabody", "Upper Peabody"),
            1212604289: (43.47300, -73.81657, "Lower Honey Run"),
        },
        # OSM leaves gaps between trails that meet
        "extend": {
            1212604279: [(43.47173, -73.81056)], 1212604290: [(43.47248, -73.81272)],       # Ridge Run, the top of Snowshoe Glade
            1212604292: [(43.47171, -73.81035)], 1212604282: [(43.47248, -73.81272)],       # Paul's Peril, Winfall
            1212604280: [(43.46899, -73.81486)], 1212604281: [(43.47190, -73.81368)],       # Hare, Jackrabbit
            1212604287: [(43.47096, -73.81589)], 1212604288: [(43.47083, -73.81649)],       # Top Notch, Grand Teton
        },
        # Cotton Tail: from the bottom of Jackrabbit, as on the resort's map, not the top of the T-Bar
        "begin": {1212604284: [(43.47172, -73.81350), (43.47190, -73.81369)]},
        # cuts without a name on the resort's map. The loop beside Winfall has grown in, so its place is estimated
        "cuts": [
            (26, [(43.46820, -73.81222), (43.46835, -73.81170), (43.46850, -73.81115), (43.46885, -73.81150), (43.46925, -73.81225)]),
            (24, [(43.47173, -73.81056), (43.47160, -73.81155), (43.47150, -73.81235), (43.47168, -73.81272),
                  (43.47184, -73.81298), (43.47170, -73.81325), (43.47172, -73.81350)]),   # Ridge Run to Cotton Tail
            (20, [(43.46722, -73.81140), (43.46752, -73.81212)]),                          # Ridge Run to Winfall
            (24, [(43.47068, -73.81375), (43.47090, -73.81400), (43.47115, -73.81430)]),   # Jackrabbit to the T-Bar
            (22, [(43.47120, -73.81426), (43.47100, -73.81456), (43.47081, -73.81492), (43.47082, -73.81566), (43.47071, -73.81620)]),
            (18, [(43.47358, -73.81352), (43.47348, -73.81405), (43.47333, -73.81455)]),   # Snowshoe Glade to Cotton Tail
        ],
        # on the resort's map but not in OSM: follows clearings in the tree heights, estimated in between
        "add": [("Upper Beatnik", "advanced", [(43.46951, -73.81567), (43.46962, -73.81603), (43.46990, -73.81620),
                                               (43.47018, -73.81635), (43.47050, -73.81655), (43.47083, -73.81677),
                                               (43.47110, -73.81690), (43.47145, -73.81689)])],
        "levels": {
            "Snowshoe Glade": "easy", "Lower Honey Run": "easy", "Lower Peabody": "easy",
            **dict.fromkeys(["Honey Run", "Upper Peabody", "Lodge Run"], "mid"),
        },
        "runs": {"Snowshoe Glade"},                # a plain trail on the resort's map
        "skip_ways": set(),
        "glades": set(),
        # open snow on the resort's map and in the tree heights: the summit, both sides of the Poma 1 top, the way from
        # Poma 2 to Jackrabbit, the top of the Beatniks, and the base
        "clear": [
            [(43.46655, -73.8118), (43.46660, -73.8130), (43.46700, -73.8130), (43.46715, -73.8118)],
            [(43.46800, -73.8135), (43.46800, -73.8138), (43.46850, -73.8141), (43.46855, -73.8138)],
            [(43.46880, -73.8141), (43.46880, -73.8149), (43.46920, -73.8149), (43.46925, -73.8141)],
            [(43.47160, -73.8128), (43.47155, -73.8136), (43.47195, -73.8137), (43.47205, -73.8128)],
            [(43.47120, -73.8135), (43.47110, -73.8145), (43.47140, -73.8149), (43.47150, -73.8136)],
            [(43.47065, -73.8161), (43.47070, -73.8168), (43.47100, -73.8171), (43.47145, -73.8170), (43.47110, -73.8164)],
            [(43.47375, -73.8150), (43.47390, -73.8157), (43.47420, -73.8161), (43.47420, -73.8165), (43.47370, -73.8168),
             (43.47320, -73.8168), (43.47340, -73.8172), (43.47390, -73.8175), (43.47420, -73.8173), (43.47430, -73.8170),
             (43.47495, -73.8173), (43.47520, -73.8181), (43.47590, -73.8181), (43.47610, -73.8172), (43.47600, -73.8164),
             (43.47570, -73.8159), (43.47500, -73.8155), (43.47420, -73.8151)],
        ],
        "clumps": [[(43.47460, -73.81605), (43.47480, -73.8163), (43.47510, -73.8164), (43.47520, -73.8162), (43.47500, -73.8161)],
                   [(43.47430, -73.8161), (43.47435, -73.8165), (43.47455, -73.8165), (43.47460, -73.8162)]],
        "trees": (8, 1.45), "evergreens": (.45, .40), "forest": (.92, .86), "snow": .4,
        "village": (43.465, -73.826, 43.480, -73.8155),            # leaves out the highway and pond to the east
        "whole_roads": {20627560},                 # up to the lodge, beside the Pony Lift
        # OSM has only a point for it: the gravel beside the road in the aerial photo
        "parking": [[(43.47562, -73.81817), (43.47562, -73.81783), (43.47540, -73.81771), (43.47520, -73.81760),
                     (43.47517, -73.81784), (43.47504, -73.81790), (43.47513, -73.81818), (43.47540, -73.81815)]],
        "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "jaypeak": {
        "name": "Jay Peak",
        "place": "Jay, Vermont",
        "bbox": (44.900, -72.560, 44.965, -72.470),
        "bearing": 230,
        "rename": {
            "The Flash": "Flash", "The Jet": "Jet", "Lower Jet": "Jet", "Upper U.N.": "U.N.", "Lower U.N.": "U.N.",
            "The Subway": "Subway", "The Willard": "Willard", "Mont L'Entrepide": "Mont l'Entrepide", "Purgutory": "Purgatory",
            "Kitzbuehel (alt)": "Kitzbuehel", "Lower Ullr's Dream": "Ullr's Dream", "Middle Can Am": "Lower Can Am",
            **dict.fromkeys(["Upper Northway", "Middle Northway", "Lower Northway"], "Northway"),
        },
        "split": {236145591: (44.92820, -72.51476, "Lower Lift Line", "Lift Line")},
        "mixed": True,
        "way_levels": {**dict.fromkeys([236002525, 236002523, 201053485, 201053493], "mid"),     # Heaven's Road, Sweetheart, Taxi, Upper Milk Run
                       236002524: "hard", 201053462: "mid", 1486314344: "easy", 236145591: ("hard", "mid")},          # Green Mountain Boys: blue on top, black below
        "skip_ways": {1467834665, 1259260283, 1259260282},
        "glades": set(),
        # open snow on the resort's map: from the bottom of the Jet across to the Bonaventure Quad
        "clear": [[(44.92745, -72.50390), (44.92750, -72.50600), (44.92800, -72.50600), (44.92880, -72.50570), (44.92905, -72.50520),
                   (44.92860, -72.50470), (44.92800, -72.50400)]],
        # the rocky face beside the tram: its outline, and two bands of cliff from steep ground in USGS laser elevation data
        "cliffs": [([(44.92215, -72.5235), (44.92280, -72.5244), (44.92310, -72.52465), (44.92350, -72.5248), (44.92400, -72.5254),
                     (44.92415, -72.5256), (44.92430, -72.5256), (44.92460, -72.5254), (44.92500, -72.5249), (44.92475, -72.5243),
                     (44.92430, -72.5236), (44.92380, -72.5230), (44.92320, -72.5227), (44.92285, -72.52285), (44.92250, -72.5231)],
                    [(52, [(44.92270, -72.52370), (44.92310, -72.52420), (44.92340, -72.52440), (44.92360, -72.52470), (44.92390, -72.52500),
                           (44.92410, -72.52520), (44.92420, -72.52540)]),
                     (52, [(44.92262, -72.52305), (44.92290, -72.52320), (44.92320, -72.52330), (44.92355, -72.52370), (44.92383, -72.52430),
                           (44.92415, -72.52480), (44.92455, -72.52510)])])],
        # under the tram, from a photo: an open face with clumps of scrub, then dense woods as far as Tuckerman's Chute
        "scrub": [([(44.92456, -72.52580), (44.92470, -72.5254), (44.92500, -72.5249), (44.92505, -72.5246), (44.92535, -72.5243),
                    (44.92552, -72.5245), (44.92545, -72.5249), (44.92520, -72.5252), (44.92495, -72.52555), (44.92475, -72.52585),
                    (44.92462, -72.5263), (44.92445, -72.5264)],
                   [(44.92447, -72.52628), (44.92454, -72.52602), (44.92461, -72.52573), (44.92471, -72.52552), (44.92487, -72.52531),
                    (44.92506, -72.52510), (44.92526, -72.52485), (44.92551, -72.52457)])],
        "clumps": [[(44.92455, -72.5266), (44.92470, -72.5262), (44.92480, -72.52595), (44.92500, -72.52565), (44.92525, -72.5253),
                    (44.92548, -72.5250), (44.92560, -72.5262), (44.92555, -72.52665), (44.92530, -72.52683), (44.92505, -72.52695),
                    (44.92480, -72.52705), (44.92465, -72.5270)]],
        "firs": .86, "trees": (9, 1.2), "evergreens": (.40, .75), "forest": (.92, .87), "snow": .4,
        "fast_lifts": {"Flyer Express Quad"},
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 800, "foreground": 2300, "backdrop": 700,
    },
    "smuggs": {
        "name": "Smugglers' Notch",
        "place": "Jeffersonville, Vermont",
        "bbox": (44.5545, -72.835, 44.605, -72.745),       # stops short of Stowe, over the ridge
        "bearing": 130,
        "rename": {
            "Link": "Mulcahy's Link", "Rumrunner": "Upper Rumrunner", "Thomke's Express": "Express",
            "Three Mountain Glades": "Three Mtn. Glades", "Drifter": "Upper Drifter",
            # not named on the resort's map
            **dict.fromkeys(["Upper Upper FIS", "Upper Upper FIS Cut-In", "Rumrunner Variation", "Parking Lot 1 Extention",
                             "Sir Henry's Learning Hill"], ""),
        },
        "ways": {84505728: "Crossover", 84505608: "", 1104473237: "", 904498404: "Magic Learning Trail"},
        "split": {
            84505734: (44.56629, -72.77559, "Lower Exhibition"),
            904499259: (44.56277, -72.76054, "Lower Catwalk"),
            84505693: (44.55823, -72.76445, "Lower Drifter", "Upper Drifter"),
            84505600: (44.57553, -72.77035, "Midway"),
            84505711: (44.56458, -72.76303, ""),           # past the liftline the resort's map leaves it unnamed
        },
        # not in OSM or clear in the aerial photo: an estimate, below the houses
        "add": [("Bud's Way", "easy", [(44.58623, -72.78050), (44.58680, -72.78000), (44.58745, -72.77955), (44.58802, -72.77927),
                                       (44.58800, -72.77800), (44.58820, -72.77690), (44.58845, -72.77590), (44.58885, -72.77515),
                                       (44.58915, -72.77465)])],
        "mixed": True,
        "way_levels": {84505734: ("hard", "mid"), 841354958: "triple", 910849801: "expert", 84505711: ("expert", "hard"),
                       84505600: ("easy", "mid"), 904498968: "mid", 903451595: "hard", 84505594: "park"},
        "runs": {"Full Nelson"},      # drawn as a line on the resort's map, not as a glade
        "skip_ways": set(),
        "glades": set(),
        # the open base that joins the Madonna and Sterling lifts
        "clear": [[(44.57310, -72.77390), (44.57305, -72.77490), (44.57220, -72.77630), (44.57175, -72.77760),
                   (44.57090, -72.77730), (44.57130, -72.77600), (44.57190, -72.77460), (44.57240, -72.77340)]],
        "trees": (9, 1.2), "evergreens": (.40, .75), "forest": (.92, .87), "snow": .4,
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "jackson": {
        "name": "Jackson Hole",
        "place": "Teton Village, Wyoming",
        "bbox": (43.572, -110.885, 43.622, -110.812),
        "bearing": 290,
        "rename": {
            "Ashley Ridge": "Upper Ashley Ridge", "Kemmerer (Upper)": "Upper Kemmerer", "Kemmerer (Lower)": "Lower Kemmerer",
            "Dicks Ditch": "Dick's Ditch", "St John's": "St. John's", "Two In The Bush (Table Rock)": "Two In The Bush",
            "Union Pass Connection": "U.P. Connection", "Cirque Bowl": "Cirque", "Bronco": "Bronco Terrain Park",
            "The Stash": "", "Solitude Way": "",       # The Stash is in three places on the resort's map; the other isn't on it
        },
        "ways": {129586594: "Lower Ashley Ridge", 318672186: "Lower Teewinot", 1466013387: "Upper Moran", 1489631906: "Yeti or Not"},
        "split": {
            129586595: (43.59651, -110.84808, "Lower Gros Ventre", "Upper Gros Ventre"),      # where it meets the Teton Traverse
            318672172: (43.60434, -110.83361, "Lower Moran", "Upper Moran"),                  # at the Togwotee Pass Traverse
            445005196: (43.60620, -110.83139, "Togwotee Pass Traverse", "Easiest Way"),       # at its hairpin
            445015232: (43.60362, -110.85620, "", "Headwall"),        # past Beartooth it's only the hike to Casper Bowl
        },
        # only names on the resort's map, with no line: estimates, through the middle of each
        "add": [("Moran Face", "expert", [(43.60789, -110.84020), (43.60720, -110.83800), (43.60620, -110.83650),
                                          (43.60510, -110.83530), (43.60430, -110.83480), (43.60381, -110.83465)]),
                ("Saratoga Bowl", "advanced", [(43.60888, -110.82870), (43.60830, -110.82770), (43.60770, -110.82680),
                                               (43.60710, -110.82580), (43.60660, -110.82490), (43.60610, -110.82420)])],
        # the resort's own ratings, from its daily trail report
        "levels": {
            **dict.fromkeys(["Buck Run", "F.I.S. Cut", "Gannett", "Grand", "Upper Gros Ventre", "Hanging Rock", "Hanna", "Upper Hanna",
                             "Lower Kemmerer", "Lander Bowl", "Laramie", "Upper Moran", "Moran Traverse", "Nez Perce",
                             "Rendezvous Trail", "Slalom", "Sleeping Indian", "St. John's", "Sundance", "Upper Sundance", "Symmetry",
                             "Teewinot", "Teewinot Face", "Tram Line", "Wide Open"], "mid2"),
            "Corbet's Couloir": "expert", "Bronco Terrain Park": "park",
        },
        "skip_ways": {318672230, 1293309745, 1293309746, 1297464829, 1297464831, 1297464832, 1297466408, 1297466409, 1297466410,
                      1297466411, 1305149292, 1305407651, 1359671101, 1363486574, 1363957790},      # beyond the gates
        "glades": {"Moran Woods", "Woolsey Woods"},
        # bands of cliff from ground steeper than about 45 degrees, checked against the resort's map
        "cliffs": [
            ([(43.60034, -110.86952), (43.59914, -110.86982), (43.59784, -110.86942), (43.59674, -110.86852), (43.59614, -110.86772), (43.59584, -110.86652), (43.59552, -110.8653), (43.59582, -110.8665), (43.59642, -110.8673), (43.59752, -110.8682), (43.59882, -110.8686), (43.60002, -110.8683)],
             [(70, [(43.6002, -110.869), (43.599, -110.8693), (43.5977, -110.8689), (43.5966, -110.868), (43.596, -110.8672), (43.5957, -110.866)])]),   # Corbet's
            ([(43.59812, -110.86447), (43.59682, -110.86387), (43.59542, -110.86307), (43.59422, -110.86397), (43.59393, -110.86286), (43.59513, -110.86196), (43.59653, -110.86276), (43.59783, -110.86336)],
             [(60, [(43.598, -110.864), (43.5967, -110.8634), (43.5953, -110.8626), (43.5941, -110.8635)])]),   # Expert Chutes
            ([(43.59219, -110.86915), (43.59259, -110.86735), (43.59259, -110.86555), (43.59238, -110.86473), (43.59238, -110.86653), (43.59198, -110.86833)],
             [(45, [(43.5921, -110.8688), (43.5925, -110.867), (43.5925, -110.8652)])]),   # Cheyenne and Bernie's Bowls
            ([(43.59301, -110.86221), (43.59191, -110.86131), (43.59141, -110.86001), (43.59116, -110.85908), (43.59166, -110.86038), (43.59276, -110.86128)],
             [(45, [(43.5929, -110.8618), (43.5918, -110.8609), (43.5913, -110.8596)])]),   # Alta Chutes
            ([(43.59431, -110.86081), (43.59361, -110.85981), (43.59281, -110.85911), (43.59258, -110.85823), (43.59338, -110.85893), (43.59408, -110.85993)],
             [(45, [(43.5942, -110.8604), (43.5935, -110.8594), (43.5927, -110.8587)])]),   # Grand
            ([(43.59651, -110.85871), (43.59561, -110.85801), (43.59541, -110.85641), (43.59516, -110.85548), (43.59536, -110.85708), (43.59626, -110.85778)],
             [(50, [(43.5964, -110.8583), (43.5955, -110.8576), (43.5953, -110.856)])]),   # Tower Three
            ([(43.60089, -110.85895), (43.60049, -110.85795), (43.59999, -110.85695), (43.59976, -110.85608), (43.60026, -110.85708), (43.60066, -110.85808)],
             [(45, [(43.6008, -110.8586), (43.6004, -110.8576), (43.5999, -110.8566)])]),   # Headwall
        ],
        # the bald back of the summit, where the data takes a shaded cliff for trees
        "woods_fix": [(0, [(43.5930, -110.8760), (43.5972, -110.8700), (43.6000, -110.8688), (43.6010, -110.8640), (43.6035, -110.8600),
                           (43.6090, -110.8640), (43.6090, -110.9000), (43.5900, -110.9000)])],
        "steep": .8, "layered": True,
        "chutes": ["Corbet's Couloir", "Expert Chutes", "Central Chute", "Alta Chute 1", "Alta Chute 2", "Alta Chute 3", "Tower Three Chute",
                   "Hoops Gap", "Paint Brush", "Pair-A-Chutes", "Beartooth", "Greybull", "Moccasin", "Fremont", "Shot 7", "Shot 8", "Shot 9",
                   "Limber Pine Chute", "Cowboy Couloir"],
        "skip_roads": {39055279, 39055710, 39057741, 39057760, 39057824, 39057852, 39057969, 39058445,
                       39059291, 39059979, 39059991, 39060407, 39060456, 39061466, 39061915, 318672202,
                       318672203, 318672207, 318672208, 318672209, 388159150, 388159151, 1272902958},      # work roads up the mountain
        "fast_lifts": {"Apres Vous High Speed Quad", "Teewinot High Speed Quad", "Casper Bowl High Speed Quad", "Sublette Quad Chair",
                       "Thunder Quad Chair", "Teton Lift"},
        "woods": .5, "trees": (9, 1.05), "evergreens": (.62, 1), "forest": (.92, .9), "snow": .45,
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 600, "foreground": 1900, "backdrop": 1500,
    },
    "silverton": {
        "name": "Silverton Mountain",
        "place": "Silverton, Colorado",
        "bbox": (37.853, -107.690, 37.899, -107.633),
        "bearing": 172,                             # along the ridge, so the runs down both sides of it show
        # checked against the photo maps on the resort's site, which rate nothing: it's all advanced and expert
        "rename": {"Spiltski": "Splitski", "The grande": "The Grande", "ski trail to base": "", "Ski to base": ""},
        "ways": {198246802: "The Chairlift", 391091449: "1/4 Track"},     # OSM has two called 1/2 Track; this is the one beside Splitski
        "skip_ways": {391115645},                   # the outline of The Lake, a flat basin and not a run
        "glades": set(),
        # OSM's own lines, which the download leaves out because of how they're tagged
        "add": [("Billboard #2", "expert", [(37.86825, -107.65471), (37.86872, -107.65523), (37.86908, -107.65548), (37.86932, -107.65606),
                                            (37.86966, -107.65671), (37.86993, -107.65712), (37.87008, -107.65772), (37.87036, -107.65808)]),
                ("String", "expert", [(37.88585, -107.6542), (37.8865, -107.65463), (37.88778, -107.65484), (37.88837, -107.65512), (37.88899, -107.65541)]),
                ("Rope Dee Dope #4", "expert", [(37.86949, -107.65448), (37.86952, -107.65413), (37.8696, -107.65386), (37.86988, -107.65317),
                                                (37.87004, -107.65287), (37.87036, -107.65237)]),
                ("Rope Dee Dope #3", "expert", [(37.8703, -107.65456), (37.87028, -107.65413), (37.87026, -107.6539), (37.87034, -107.65344),
                                                (37.87047, -107.65285), (37.8706, -107.65236)])],
        "levels": dict.fromkeys(["The Grande", "Gnar Couloir", "Fat Guy", "Hell's Gate", "The Maze"], "expert"),
        "woods": .5, "trees": (9, 1.05), "evergreens": (.8, 1), "forest": (.92, .9), "fill": 20,
        "relief": .95, "widths": True, "heights": 2, "village": True,
    },
}

FORWARD, LIFT = 0.56, 1.10     # oblique view: squash of ground depth, height exaggeration
WIDTH, MARGIN, Z = 2800, 330, 13
FINE = 15                                        # elevation tiles 4x as detailed, for how steep trails are where there's no laser data
LEVEL = {"novice": "easy", "easy": "easy", "intermediate": "mid", "advanced": "hard",
         "expert": "expert", "freeride": "park"}


def fetch(url, path, data=None):
    if not path.exists():
        req = urllib.request.Request(url, data=data, headers=UA)
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def load_osm(mid, bbox):
    b = ",".join(map(str, bbox))
    q = f'[out:json][timeout:90];(way["piste:type"="downhill"]({b});way["aerialway"]({b}););out geom;'
    p = fetch("https://overpass-api.de/api/interpreter", CACHE / f"{mid}.osm.json",
              urllib.parse.urlencode({"data": q}).encode())
    return [e for e in json.loads(p.read_text("utf8"))["elements"] if e["type"] == "way"]


def load_scene(mid, bbox):
    """Buildings, roads, parking, ponds and lift towers, for mountains with "village" set."""
    b = ",".join(map(str, bbox))
    q = "".join(f'way["{k}"{v}]({b});' for k, v in (("building", ""), ("highway", ""), ("amenity", '="parking"'),
                                                   ("natural", '="water"'), ("leisure", '="golf_course"')))
    q = f'[out:json][timeout:90];({q}node["aerialway"="pylon"]({b}););out geom;'
    p = fetch("https://overpass-api.de/api/interpreter", CACHE / f"{mid}.scene.json",
              urllib.parse.urlencode({"data": q}).encode())
    return json.loads(p.read_text("utf8"))["elements"]


def missing_links(scene, is_road):
    """The parts of tracks and driveways, not drawn otherwise, that join roads with no other connection."""
    ways = [e for e in scene if e["type"] == "way" and "highway" in e.get("tags", {})]
    up = {}
    def group(p):
        while up[p] != p: p = up[p]
        return p
    def join(points):
        for p in points: up.setdefault(p, p)
        for p in points: up[group(p)] = group(points[0])
    line = lambda e: [(p["lat"], p["lon"]) for p in e["geometry"]]
    for e in ways:
        if is_road(e["tags"]): join(line(e))
    roads, links = set(up), []
    for e in sorted(ways, key=lambda e: np.hypot(*np.diff(line(e), axis=0).T).sum()):       # the shortest way round first
        if is_road(e["tags"]) or e["tags"]["highway"] not in ("track", "service"): continue
        on = [k for k, p in enumerate(line(e)) if p in roads]
        if len({group(line(e)[k]) for k in on}) > 1:
            join([line(e)[k] for k in on])
            links.append({"type": "way", "tags": {"highway": "service"}, "geometry": e["geometry"][on[0]:on[-1] + 1]})
    return links


def split_ways(ways, splits):
    """Cuts a way in two at the point on it nearest to the given spot, naming the second part
    (and the first too, if a second name is given). A list of spots, in order, cuts it into more parts."""
    for w in ways:
        cuts = splits.get(w["id"], [])
        for lat, lon, name, *first in cuts if isinstance(cuts, list) else [cuts]:
            g, k = w["geometry"], math.cos(math.radians(lat))
            best = None
            for i in range(len(g) - 1):
                ax, ay, bx, by = g[i]["lon"] * k, g[i]["lat"], g[i+1]["lon"] * k, g[i+1]["lat"]
                u = ((lon * k - ax) * (bx - ax) + (lat - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)
                u = max(0, min(1, u))
                d = math.hypot(ax + u * (bx - ax) - lon * k, ay + u * (by - ay) - lat)
                if best is None or d < best[0]:
                    best = d, i, {c: g[i][c] + u * (g[i+1][c] - g[i][c]) for c in ("lat", "lon")}
            _, i, cut = best
            yield {**w, "geometry": g[:i+1] + [cut], "tags": {**w["tags"], **({"name": first[0]} if first else {})}}
            w = {**w, "half": w.get("half", 0) + 1, "geometry": [cut] + g[i+1:], "tags": {**w["tags"], "name": name}}
        yield w


def tile_xy(lat, lon, zoom=Z):
    n = 2 ** zoom
    return ((lon + 180) / 360 * n,
            (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n)


class Dem:
    def __init__(self, zoom=Z):
        self.tiles, self.zoom = {}, zoom          # tiles at different zooms never share a file name, since their numbers differ

    def tile(self, x, y):
        if (x, y) not in self.tiles:
            p = fetch(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{self.zoom}/{x}/{y}.png",
                      CACHE / f"{x}-{y}.png")
            a = np.asarray(Image.open(p).convert("RGB")).astype(float)
            self.tiles[x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        return self.tiles[x, y]

    def at(self, lat, lon):
        fx, fy = tile_xy(np.asarray(lat, float), np.asarray(lon, float), self.zoom)
        px, py = fx * 256 - .5, fy * 256 - .5
        x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
        u, v = px - x0, py - y0
        tx0, ty0 = x0.min() // 256, y0.min() // 256
        tx1, ty1 = (x0.max() + 1) // 256, (y0.max() + 1) // 256
        m = np.vstack([np.hstack([self.tile(x, y) for x in range(tx0, tx1 + 1)])
                       for y in range(ty0, ty1 + 1)])
        x0 -= tx0 * 256; y0 -= ty0 * 256
        return (m[y0, x0] * (1-u) * (1-v) + m[y0, x0+1] * u * (1-v)
                + m[y0+1, x0] * (1-u) * v + m[y0+1, x0+1] * u * v)


class Laser:
    """Ground heights the USGS measured by laser, about every 2 m, for how steep the trails are. The elevation tiles smooth
    short headwalls away. It covers most of the United States; anywhere else, the heights come from `other`."""
    SIDE, PX, EDGE = .01, 512, .0001             # degrees a side, pixels a side, overlap

    def __init__(self, other): self.tiles, self.other, self.missing = {}, other, False

    def tile(self, i, j):
        if (i, j) not in self.tiles:
            p, side, edge = CACHE / f"laser_{i}_{j}.tif", self.SIDE, self.EDGE
            q = urllib.parse.urlencode({
                "bbox": ",".join(f"{v:.5f}" for v in (j * side - edge, i * side - edge, (j+1) * side + edge, (i+1) * side + edge)),
                "bboxSR": 4326, "imageSR": 4326, "size": f"{self.PX},{self.PX}", "format": "tiff", "pixelType": "F32",
                "interpolation": "RSP_BilinearInterpolation", "f": "image"})
            for again in range(5):               # the service is often busy
                if p.exists(): break
                try:
                    req = urllib.request.Request("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/"
                                                 f"exportImage?{q}", headers=UA)
                    data = urllib.request.urlopen(req, timeout=60).read()
                    Image.open(io.BytesIO(data)).load()      # an error page isn't a picture
                    p.write_bytes(data)
                except OSError as e:
                    if again == 4: raise SystemExit(f"Couldn't download laser heights ({e}). Run this again later; what it has so far is kept.")
                    time.sleep(3 * (again + 1))
            a = np.asarray(Image.open(p)).astype(float)
            self.tiles[i, j] = np.where((a > -100) & (a < 9000), a, np.nan)
        return self.tiles[i, j]

    def at(self, lat, lon):
        lat, lon = np.asarray(lat, float), np.asarray(lon, float)
        I, J = np.floor(lat / self.SIDE).astype(int), np.floor(lon / self.SIDE).astype(int)
        out = np.full(lat.shape, np.nan)
        for i, j in {*zip(I.ravel().tolist(), J.ravel().tolist())}:
            a, on, px = self.tile(i, j), (I == i) & (J == j), self.PX / (self.SIDE + 2 * self.EDGE)
            x, y = (lon[on] - j * self.SIDE + self.EDGE) * px - .5, ((i+1) * self.SIDE + self.EDGE - lat[on]) * px - .5
            x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - x0, y - y0
            out[on] = (a[y0, x0] * (1-u) * (1-v) + a[y0, x0+1] * u * (1-v) + a[y0+1, x0] * (1-u) * v + a[y0+1, x0+1] * u * v)
        if np.isnan(out).any(): self.missing = True; return self.other.at(lat, lon)      # never mix the two along one trail
        return out


def steepness(parts, dem, over=50):
    """The angle, in degrees, of a trail's steepest stretch of `over` metres (all of it, if it's shorter), measured on the ground."""
    lines, ky = [], 111320.0
    kx = ky * math.cos(math.radians(parts[0][1][0]))
    for area, la, lo in parts:                   # pieces drawn end to end are one line
        line = [*zip(la, lo)]
        for other in lines if not area else []:
            if other[-1] == line[0]: other += line[1:]
            elif other[-1] == line[-1]: other += line[-2::-1]
            elif other[0] == line[-1]: other[:0] = line[:-1]
            elif other[0] == line[0]: other[:0] = line[:0:-1]
            else: continue
            break
        else:
            if not area: lines.append(line)
    best = [(0, 0)]                              # (long enough to trust, slope)
    for line in lines + [[*zip(la, lo)] for area, la, lo in parts if not area]:
        la, lo = np.array(line).T
        d = np.r_[0, np.cumsum(np.hypot(np.diff(la) * ky, np.diff(lo) * kx))]
        if d[-1] < 1: continue
        at = np.linspace(0, d[-1], max(2, int(d[-1] / 5) + 1)); h = dem.at(np.interp(at, d, la), np.interp(at, d, lo))
        n = min(len(at) - 1, round(over / at[1]))
        best.append((over if at[n] > over * .9 else at[n], np.abs(h[n:] - h[:-n]).max() / at[n]))
    for area, la, lo in parts:                   # a region, like some glades: a typical way down, not its steepest corner
        if not area: continue
        y, x = (la - la[0]) * ky, (lo - lo[0]) * kx
        X, Y = map(np.ravel, np.meshgrid(np.arange(x.min(), x.max(), 5), np.arange(y.min(), y.max(), 5)))
        def inside(px, py):
            hit = np.zeros(px.shape, bool)
            for ax, ay, bx, by in zip(x, y, x[1:], y[1:]):
                if ay != by: hit ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * (bx - ax) / (by - ay))
            return hit
        height = lambda px, py: dem.at(la[0] + py / ky, lo[0] + px / kx)
        ok = inside(X, Y); X, Y = X[ok], Y[ok]
        if len(X) < 3: continue
        gx, gy, _ = np.linalg.lstsq(np.c_[X, Y, np.ones(len(X))], height(X, Y), rcond=None)[0]
        dx, dy = -np.array([gx, gy]) / max(math.hypot(gx, gy), 1e-9)      # downhill, over the whole region
        along, across = x * dx + y * dy, y * dx - x * dy
        at = np.arange(along.min(), along.max(), 5.)
        for far in (over, over / 2):             # the steepest stretch of each of the runs side by side, 10 m apart
            n, runs = round(far / 5), []
            for c in np.arange(across.min() + 5, across.max(), 10):
                px, py = at * dx - c * dy, at * dy + c * dx
                ok = inside(px, py); h = height(px, py)
                drops = [(h[i] - h[i + n]) / far for i in range(len(at) - n) if ok[i:i + n + 1].all()]
                if drops: runs.append(max(0, *drops))
            if runs: best.append((far, float(np.median(runs)))); break
    longest = max(b[0] for b in best)            # short scraps count only when there's nothing longer
    return round(math.degrees(math.atan(max(slope for size, slope in best if size == longest))), 2)


def blur(a, r):
    k = np.ones(2 * r + 1) / (2 * r + 1)
    for ax in (0, 1):
        for _ in range(2):
            a = np.apply_along_axis(lambda s: np.convolve(np.pad(s, r, "edge"), k, "valid"), ax, a)
    return a


# tree colours: crown, lit side of the crown, trunk
TREES = {
    "slim":  ((172, 176, 116), (198, 200, 146), (128, 116, 84)),    # pale olive, tall and narrow
    "olive": ((110, 117, 80), (142, 148, 106), (84, 76, 58)),       # dark olive, rounded
    "brown": ((122, 106, 78), (156, 138, 104), (86, 72, 54)),       # bare hardwoods
    "fir":   ((58, 92, 74), (98, 132, 104), (74, 62, 50)),          # evergreens
    "far":   ((122, 168, 166), (150, 192, 188), (122, 160, 160)),   # evergreens on distant hills
}
SHADES = (.80, .90, 1.0, 1.08)


def tree_sprites(size, rnd, bright=1, variants=14):
    """Small antialiased trees, {(kind, shade): [(image, foot x, foot y)]}, drawn large and shrunk."""
    q, out = 6, {}
    for kind, tones in TREES.items():
        for v in range(variants):
            hgt = size * rnd.uniform(.72, 1.28) * {"slim": 1.2, "olive": 1.05, "brown": 1.0, "fir": 1.2, "far": .85}[kind]
            wide = hgt * {"slim": rnd.uniform(.26, .40), "olive": rnd.uniform(.46, .66), "brown": rnd.uniform(.38, .60),
                          "fir": rnd.uniform(.38, .52), "far": rnd.uniform(.40, .55)}[kind]
            W, T = int(hgt * 1.5) + 4, int(hgt * 1.25) + 4
            fx, fy = W // 2, T - 3
            lean = rnd.uniform(-.05, .05) * hgt
            lobes = [(rnd.uniform(-.24, .24), rnd.uniform(-.8, .8), rnd.uniform(.62, .86)) for _ in range(4)]
            tone, warm = rnd.uniform(-9, 9), rnd.uniform(-6, 6)
            tint = tone + warm, tone, tone - warm
            for n, k in enumerate(SHADES):
                k *= bright if kind != "far" else 1
                im = Image.new("RGBA", (W * q, T * q), tuple(tones[0]) + (0,))
                d = ImageDraw.Draw(im)
                body, lit, trunk = [tuple(int(max(0, min(255, (c + e) * k))) for c, e in zip(t, tint)) for t in tones]
                P = lambda x, y: ((fx + x) * q, (fy - y) * q)
                oval = lambda x, y, a, b, c: d.ellipse([*P(x - a, y + b), *P(x + a, y - b)], fill=c)
                if kind != "far":                        # soft shadow, falling to the lower left
                    d.polygon([P(-.05 * hgt, 0), P(-.52 * hgt, .02 * hgt), P(-.60 * hgt, .16 * hgt),
                               P(-.42 * hgt, .22 * hgt), P(.05 * hgt, .04 * hgt)], fill=(88, 108, 138, 62))
                tw = max(.55, hgt * .035)
                d.polygon([P(-tw, 0), P(tw, 0), P(lean + tw * .6, hgt * .6), P(lean - tw * .6, hgt * .6)], fill=trunk + (255,))
                if kind in ("fir", "far"):
                    for lo, hi, w in ((.10, .56, 1), (.32, .78, .76), (.54, 1, .52)):
                        w *= wide / 2
                        d.polygon([P(-w, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=body + (255,))
                        d.polygon([P(w * .1, lo * hgt), P(lean * hi, hi * hgt), P(w, lo * hgt)], fill=lit + (255,))
                else:
                    base = {"slim": .26, "olive": .34, "brown": .30}[kind]
                    cy, ry = hgt * (1 + base) / 2, hgt * (1 - base) / 2
                    for a, b, c in lobes:
                        oval(lean + a * wide, cy + b * ry * .42, wide / 2 * c, ry * c * .80, body + (255,))
                    oval(lean, cy, wide * .40, ry, body + (255,))
                    for a, b, c in lobes[:2]:            # light from the upper right
                        oval(lean + wide * (.12 + a * .4), cy + ry * (.26 + b * .2), wide * .22 * c, ry * .42 * c, lit + (255,))
                out.setdefault((kind, n), []).append((im.resize((W, T), Image.BOX), fx, fy))
    return out


WALLS = [(118, 82, 58), (134, 98, 70), (104, 78, 64), (126, 66, 52), (112, 110, 104)]    # timber, a red one, stone
ROADS = {"secondary": 17, "tertiary": 13, "residential": 10, "service": 8}                # metres, drawn wide to be seen
ROAD_LIKE = {"trunk": "secondary", "primary": "secondary", "unclassified": "tertiary"}     # OSM's other road types, drawn as these
CARS = [(178, 52, 44), (52, 84, 132), (60, 64, 70), (226, 228, 230), (120, 126, 132), (70, 104, 88)]


def sketch(im, box, paint, q=5):
    """Lets `paint(draw, to_patch)` draw smoothly on a small part of the image."""
    x0, y0 = math.floor(box[0]) - 2, math.floor(box[1]) - 2
    w, h = math.ceil(box[2]) + 3 - x0, math.ceil(box[3]) + 3 - y0
    patch = im.crop((x0, y0, x0 + w, y0 + h)).resize((w * q, h * q), Image.BICUBIC)
    paint(ImageDraw.Draw(patch, "RGBA"), lambda pts: [((x - x0) * q, (y - y0) * q) for x, y in pts])
    im.paste(patch.resize((w, h), Image.BOX), (x0, y0))


def draw_building(im, foot, high, wall, windows, flat):
    """A snow-roofed building. `foot` is its outline on screen, clockwise as seen, `high` its wall height; both in pixels.
    `flat` is how much the view squashes the ground."""
    cx, cy = (sum(p[i] for p in foot) / len(foot) for i in (0, 1))
    up = lambda pts, h: [(x, y - h) for x, y in pts]
    # the box that fits it closest, to tell a plain oblong, which gets a ridge, from anything more involved
    def fit(a):
        c, d = math.cos(a), math.sin(a)
        u, v = [x * c + y / flat * d for x, y in foot], [y / flat * c - x * d for x, y in foot]
        return (max(u) - min(u)) * (max(v) - min(v)), a, min(u), max(u), min(v), max(v)
    size, a, u0, u1, v0, v1 = min(fit(math.atan2((q[1] - p[1]) / flat, q[0] - p[0])) for p, q in zip(foot, foot[1:] + foot[:1]) if p != q)
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(foot, foot[1:] + foot[:1]))) / 2 / flat
    oblong = area > .8 * size and min(u1 - u0, v1 - v0) < high * (1.2 if windows else 2)          # wide ones get a flat roof
    if oblong:
        if u1 - u0 < v1 - v0:
            a, u0, u1, v0, v1 = a + math.pi / 2, v0, v1, -u1, -u0
        roof = min(high * .75, (v1 - v0) * .36)                  # or a narrow one gets a spike
        at = lambda u, v: (u * math.cos(a) - v * math.sin(a), (u * math.sin(a) + v * math.cos(a)) * flat)
        foot = [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]
        ridge = up([at(u0, (v0 + v1) / 2), at(u1, (v0 + v1) / 2)], high + roof)
    tone = lambda c, k: tuple(int(min(255, x * k)) for x in c) + (255,)

    def paint(d, T):
        d.polygon(T([(x - high * .8, y + high * .28) for x, y in foot]), fill=(70, 92, 124, 80))        # shadow
        for p, q in sorted(zip(foot, foot[1:] + foot[:1]), key=lambda e: e[0][1] + e[1][1]):
            if (p[1] + q[1]) / 2 < cy and oblong: continue                       # faces away
            k = .82 + .34 * max(-1, min(1, ((p[0] + q[0]) / 2 - cx) / (abs(p[0] - q[0]) + abs(p[1] - q[1]) + 1)))
            d.polygon(T([p, q, *up([q, p], high)]), fill=tone(wall, k))
            n = int(math.dist(p, q) / 2.6) if windows else 0
            for i in range(n):
                for row in ([.34, .70] if high > 7 else [.5]):
                    x, y = (p[j] + (q[j] - p[j]) * (i + .5) / n for j in (0, 1))
                    d.rectangle(T([(x - .55, y - high * row - .6), (x + .55, y - high * row + .6)]), fill=(255, 214, 130, 235))
        snow, shade, edge = (247, 250, 252, 255), (198, 212, 226, 255), (92, 76, 66, 255)
        if oblong:
            e = up(foot, high)
            slopes = [([e[0], e[1], ridge[1], ridge[0]], snow), ([e[2], e[3], ridge[0], ridge[1]], snow)]
            slopes = [(pts, snow if sum(x for x, _ in pts[:2]) / 2 > cx else shade) for pts, _ in slopes]
            for side in ([e[1], e[2], ridge[1]], [e[3], e[0], ridge[0]]):
                if (side[0][1] + side[1][1]) / 2 > cy - high: d.polygon(T(side), fill=tone(wall, .95))
            for pts, c in sorted(slopes, key=lambda z: z[0][0][1] + z[0][1][1]):
                d.polygon(T(pts), fill=c); d.line(T(pts[:2]), fill=edge, width=3)
        else:
            e = up(foot, high)                   # slopes in from the eaves all round, lit from the upper right
            mask = Image.new("L", d.im.size); ImageDraw.Draw(mask).polygon(T(e), fill=255)
            d.bitmap((0, 0), mask, fill=snow)
            for wide, c in ((min(high * .5, 5) * 5, shade), (min(high * .18, 2) * 5, (172, 190, 208, 255))):
                moved = ImageChops.offset(mask, int(wide), -int(wide * .8))
                d.bitmap((0, 0), ImageChops.subtract(mask, moved), fill=c)
            d.line(T(e + e[:1]), fill=edge, width=3)
    xs, ys = [p[0] for p in foot], [p[1] for p in foot]
    sketch(im, (min(xs) - high, min(ys) - high * 2, max(xs) + 1, max(ys) + high * .4), paint)


def draw_tower(im, x, y, tall, across):
    """A lift tower whose crossarm is at (x, y), where the game draws the cable. `across` is the arm, in pixels."""
    ax, ay = across
    sketch(im, (x - abs(ax) - 1, y - abs(ay) - 1, x + abs(ax) + 1, y + tall + 1), lambda d, T: (
        d.line(T([(x, y), (x, y + tall)]), fill=(74, 82, 90, 255), width=6),
        d.line(T([(x - ax, y - ay), (x + ax, y + ay)]), fill=(58, 66, 74, 255), width=6)))


TERMINAL = {"hood": (-.22, .78, .17), "wheel": (-.2, .56, .2), "post": (-.14, .14, .14),
            "tram": (-.62, .22, .30)}      # from, to along the lift; half width


def terminal_place(x, y, way, size, kind):
    """`at(along, across, height)` in the picture for a terminal, which way it points on the ground, and its cable's height."""
    flat = .6                                    # how much the oblique view squashes the ground
    gx, gy = way[0], way[1] / flat; k = math.hypot(gx, gy) or 1; gx, gy = gx / k, gy / k
    high = size * (.30 if kind == "hood" else .36)             # from the ground up to the cable
    return (lambda u, v, z=0: (x + (u * gx - v * gy) * size, y + (u * gy + v * gx) * size * flat + high - z)), gx, gy, high


def overlap(a, b):
    """How much of `a` is covered by `b`, and of `b` by `a`; each is a list of outlines that make up one shape."""
    every = [p for shape in (*a, *b) for p in shape]; x0, y0 = (min(p[i] for p in every) for i in (0, 1))
    size, masks = tuple(int((max(p[i] for p in every) - o) * 2) + 2 for i, o in enumerate((x0, y0))), []
    for shapes in (a, b):
        m = Image.new("L", size); d = ImageDraw.Draw(m)
        for pts in shapes: d.polygon([((x - x0) * 2, (y - y0) * 2) for x, y in pts], fill=1)
        masks.append(np.asarray(m))
    both = (masks[0] & masks[1]).sum()
    return [both / max(1, m.sum()) for m in masks]


def draw_terminal(im, x, y, way, size, kind, hut=1):
    """The end of a lift. The cable ends at (x, y) and leaves along `way`, a direction in the picture; `size` is the
    length in pixels. `kind` is "hood" (a long enclosed one: gondolas and high-speed chairs), "tram" (a hall the cabins dock in), "wheel" (an open bullwheel
    under a drive housing: fixed chairs) or "post" (surface lifts). `hut` is the side the operator's hut is on, 1 or -1."""
    at, gx, gy, high = terminal_place(x, y, way, size, kind)
    mix = lambda a, b, k: tuple(int(p + (q - p) * k) for p, q in zip(a, b)) + (255,)

    def ring(u0, u1, wide, corner, z, n=5):      # a rounded oblong lying level, with the way each point faces
        out = []
        for cu, cv, a0 in ((u1, wide, 0), (u0, wide, 90), (u0, -wide, 180), (u1, -wide, 270)):
            cu += -corner if cu == u1 else corner; cv += -corner if cv > 0 else corner
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n); c, e = math.cos(a), math.sin(a)
                out.append((at(cu + corner * c, cv + corner * e, z), c * gx - e * gy, c * gy + e * gx, c))
        return out

    def paint(d, T):
        q = 5
        def solid(u0, u1, wide, corner, z0, z1, look, snow=True):
            """Stacked level slices; `look(share of the height, how far it faces along the lift)` gives the colour."""
            n = max(4, int((z1 - z0) * q * .8))
            for i in range(n + 1):
                t = i / n; pull = wide * .42 * max(0, (t - .55) / .45) ** 2        # rounds the shoulders
                pts = ring(u0 + pull, u1 - pull, wide - pull, max(.01, corner - pull * .5), z0 + (z1 - z0) * t)
                for a, b in zip(pts, pts[1:] + pts[:1]):
                    lit = max(0, min(1, .5 + .42 * (a[1] + b[1]) / 2 - .12 * (a[2] + b[2]) / 2))
                    c = look(t, (a[3] + b[3]) / 2)
                    d.line(T([a[0], b[0]]), fill=mix([v * .68 for v in c], [min(255, v * 1.08) for v in c], lit), width=4)
                if i == n:
                    d.polygon(T([p[0] for p in pts]), fill=(246, 249, 252, 255) if snow else mix(look(1, 0), (255, 255, 255), .2))
        def leg(u, v, z, wide, c=(84, 92, 100, 255)):
            d.line(T([at(u, v), at(u, v, z)]), fill=c, width=int(wide * q))
        def cabin(u, v, a, b, tall):             # the operator's hut
            foot = [(u-a, v-b), (u+a, v-b), (u+a, v+b), (u-a, v+b)]
            d.polygon(T([(c[0] - tall * .5, c[1] + tall * .15) for c in (at(*p) for p in foot)]), fill=(70, 92, 124, 70))
            mid = at(u, v)[1]
            for (p, o) in zip(foot, foot[1:] + foot[:1]):
                P, O = at(*p), at(*o)
                if (P[1] + O[1]) / 2 < mid: continue
                c = (126, 84, 58) if (P[0] + O[0]) / 2 < at(u, v)[0] else (152, 106, 76)
                d.polygon(T([P, O, at(*o, tall), at(*p, tall)]), fill=c + (255,))
                m = lambda t, z: tuple(P[i] + (O[i] - P[i]) * t - (z if i else 0) for i in (0, 1))
                d.polygon(T([m(.22, tall * .45), m(.78, tall * .45), m(.78, tall * .8), m(.22, tall * .8)]), fill=(62, 84, 104, 255))
            e = 1.22
            d.polygon(T([at(u + (p - u) * e, v + (o - v) * e, tall) for p, o in foot]), fill=(176, 192, 208, 255))
            d.polygon(T([at(u + (p - u) * e, v + (o - v) * e, tall + 1) for p, o in foot]), fill=(248, 250, 252, 255))

        if kind == "tram":
            u0, u1, w = TERMINAL["tram"]; tall, peak, e = high * 1.25, high * 1.75, .06
            d.polygon(T([(p[0][0] - high * .8, p[0][1] + high * .25) for p in ring(u0, u1, w, .02, 0)]), fill=(70, 92, 124, 85))
            walls = [((u1, -w), (u1, w)), ((u0, w), (u0, -w)), ((u1, w), (u0, w)), ((u0, -w), (u1, -w))]
            mid = at((u0 + u1) / 2, 0)[1]
            for i, (p, o) in enumerate(walls):
                P, O = at(*p), at(*o)
                if (P[1] + O[1]) / 2 < mid: continue                     # faces away
                c = mix((112, 118, 126), (176, 182, 188), max(0, min(1, .5 + ((P[0] + O[0]) / 2 - at((u0 + u1) / 2, 0)[0]) / size)))
                top = [at((p[0] + o[0]) / 2, 0, peak)] if i < 2 else []
                d.polygon(T([P, O, at(*o, tall), *top, at(*p, tall)]), fill=c)
                m = lambda t, z: tuple(P[j] + (O[j] - P[j]) * t - (z if j else 0) for j in (0, 1))
                for a, b in ((.12, .45), (.55, .88)) if i < 2 else ((.12, .30), (.41, .59), (.70, .88)):
                    lo, hi = (tall * .22, tall * .92) if i == 0 else (tall * .5, tall * .74)         # docks in front, else windows
                    d.polygon(T([m(a, lo), m(b, lo), m(b, hi), m(a, hi)]), fill=(40, 48, 58, 255) if i == 0 else (62, 84, 104, 255))
            for v in sorted((-1, 1), key=lambda v: at(0, v)[1]):
                roof = [at(u0 - e, v * (w + e), tall * .96), at(u1 + e, v * (w + e), tall * .96), at(u1 + e, 0, peak), at(u0 - e, 0, peak)]
                d.polygon(T(roof), fill=(248, 250, 252, 255) if at(0, v)[0] >= at(0, 0)[0] else (204, 216, 228, 255))
                d.line(T(roof[:2]), fill=(92, 98, 108, 255), width=4)
            return
        side = .40 if kind == "hood" else .36
        shack = lambda: cabin(.34, side * hut, .085, .075, size * .13)
        behind = at(.3, side * hut)[1] < at(.3, 0)[1]
        if kind != "post" and behind: shack()
        if kind == "hood":
            d.polygon(T([(p[0][0] - high * .7, p[0][1] + high * .2) for p in ring(-.22, .78, .17, .13, 0)]), fill=(70, 92, 124, 85))
            for u in (.0, .55):
                d.polygon(T([p[0] for p in ring(u - .07, u + .07, .07, .02, 0)]), fill=(150, 160, 170, 255))      # footing
                leg(u, 0, high * .9, max(1.6, size * .075))
            def look(t, front):
                if front > .75 and t < .72: return (40, 48, 58)         # the open end the cable comes through
                if .30 < t < .62: return (58, 78, 98)                   # windows
                return (196, 204, 212) if t < .8 else (226, 232, 238)
            solid(-.22, .78, .17, .13, high * .62, high * .62 + size * .24, look)
        else:
            big = kind == "wheel"
            d.polygon(T([(p[0][0] - high * .6, p[0][1] + high * .2) for p in ring(-.2, .5 if big else .15, .15, .1, 0)]), fill=(70, 92, 124, 75))
            if big:
                leg(.42, -.09, high * .95, 1.3); leg(.42, .09, high * .95, 1.3)
            d.polygon(T([p[0] for p in ring(-.08, .08, .08, .03, 0)]), fill=(150, 160, 170, 255))
            leg(0, 0, high, max(1.6, size * .09))
            wide = .2 if big else .14
            wheel = [at(wide * math.cos(a), wide * math.sin(a), high) for a in np.linspace(0, 2 * math.pi, 40)]
            d.polygon(T(wheel), fill=(206, 216, 226, 255))
            for a in (0, 60, 120):
                a = math.radians(a); c, e = wide * math.cos(a), wide * math.sin(a)
                d.line(T([at(c, e, high), at(-c, -e, high)]), fill=(70, 78, 88, 255), width=3)
            d.line(T(wheel), fill=(44, 52, 62, 255), width=6, joint="curve")
            if big:
                solid(.04, .56, .085, .03, high * 1.02, high * 1.02 + size * .15,
                      lambda t, front: (54, 92, 78) if t < .75 else (70, 112, 96))
        if kind != "post" and not behind: shack()
    sketch(im, (x - size * 1.1, y - size * .9, x + size * 1.1, y + size * 1.1), paint)


def draw_tram_tower(im, x, y, tall):
    """One of the few tall steel towers of a tram, spreading towards the ground; the cable crosses its top at (x, y)."""
    def paint(d, T):
        steel, half = (78, 86, 95, 255), lambda t: tall * (.045 + .13 * t)           # t is 0 at the top, 1 at the foot
        d.polygon(T([(x - tall * .5, y + tall * 1.05), (x + half(1), y + tall), (x - half(1), y + tall)]), fill=(70, 92, 124, 70))
        for side in (-1, 1): d.line(T([(x + side * half(0), y), (x + side * half(1), y + tall)]), fill=steel, width=6)
        steps = [0, .22, .46, .72, 1]
        for n, (a, b) in enumerate(zip(steps, steps[1:])):
            for k in (-1, 1): d.line(T([(x + k * half(a), y + a * tall), (x - k * half(b), y + b * tall)]), fill=steel, width=3)
        d.line(T([(x - tall * .24, y), (x + tall * .24, y)]), fill=(58, 66, 74, 255), width=8)
    sketch(im, (x - tall * .55, y - 2, x + tall * .55, y + tall * 1.1), paint)


def draw_tram_cabin(im, x, y, size):
    """A tram's large cabin, `size` pixels wide, hanging from the cable at (x, y)."""
    def paint(d, T):
        w, top, low = size / 2, y + size * .55, y + size * 1.2
        d.line(T([(x - w * .4, y), (x + w * .4, y)]), fill=(58, 66, 74, 255), width=6)
        d.line(T([(x, y), (x, top)]), fill=(58, 66, 74, 255), width=5)
        d.rectangle(T([(x - w, top), (x + w, low)]), fill=(168, 38, 40, 255))
        d.rectangle(T([(x + w * .55, top), (x + w, low)]), fill=(132, 30, 34, 255))
        for a in (-.86, -.38, .10, .62): d.rectangle(T([(x + a * w, top + size * .12), (x + (a + .32) * w, top + size * .36)]), fill=(196, 216, 230, 255))
        d.rectangle(T([(x - w, top - size * .07), (x + w, top)]), fill=(246, 249, 252, 255))
    sketch(im, (x - size * .6, y - 2, x + size * .6, y + size * 1.3), paint)


def draw_chair(im, x, y, size, cabin):
    sketch(im, (x - size, y, x + size, y + size * 2.4), lambda d, T: (
        d.line(T([(x, y), (x, y + size)]), fill=(70, 74, 80, 255), width=3),
        d.rectangle(T([(x - size * .7, y + size), (x + size * .7, y + size * (2.2 if cabin else 1.6))]),
                    fill=(168, 38, 40, 255) if cabin else (62, 66, 72, 255))))


def fit_bend(src, dst, size, slack=.004):
    """A smooth bend of the picture that carries the points `src` to `dst` (nearly: `slack` evens out odd ones).
    Returns both directions: `there` for places on the plain picture, `back` for pixels of the bent one."""
    unit, cell = float(size[0]), 10
    a, b = np.asarray(dst, float) / unit, np.asarray(src, float) / unit

    def kernel(p, q):
        d = ((p[:, None] - q[None]) ** 2).sum(-1)
        return np.where(d > 0, d * np.log(d + 1e-12), 0) / 2

    def spline(a, b):                        # thin-plate spline
        side = np.c_[np.ones(len(a)), a]
        m = np.block([[kernel(a, a) + slack * np.eye(len(a)), side], [side.T, np.zeros((3, 3))]])
        c = np.linalg.solve(m, np.r_[b, np.zeros((3, 2))])
        return lambda p: np.concatenate([np.c_[kernel(q, a), np.ones(len(q)), q] @ c for q in np.array_split(p, len(p) // 4000 + 1)])
    exact, guess = spline(a, b), spline(b, a)
    # worked out on a grid reaching past the edges, then read off in between
    edge = 200
    gx, gy = np.arange(-edge, size[0] // cell + edge + 2), np.arange(-edge, size[1] // cell + edge + 2)
    X, Y = np.meshgrid(gx * cell / unit, gy * cell / unit)
    grid = exact(np.c_[X.ravel(), Y.ravel()]).reshape(*X.shape, 2) * unit
    turn = np.cross(np.diff(grid, axis=1)[:-1], np.diff(grid, axis=0)[:, :-1])[edge:-edge, edge:-edge]
    print(f"bend: {(turn <= 0).mean():.1%} of the picture folded over")

    def back(x, y):
        u = np.clip(np.asarray(x, float) / cell + edge, 0, len(gx) - 1.01); v = np.clip(np.asarray(y, float) / cell + edge, 0, len(gy) - 1.01)
        i, j = v.astype(int), u.astype(int); u, v = (u - j)[..., None], (v - i)[..., None]
        g = grid[i, j] * (1-u) * (1-v) + grid[i, j+1] * u * (1-v) + grid[i+1, j] * (1-u) * v + grid[i+1, j+1] * u * v
        return g[..., 0], g[..., 1]

    def there(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); shape = x.shape
        goal = np.c_[x.ravel(), y.ravel()]; p = guess(goal / unit) * unit
        for _ in range(25):                  # Newton's method: step until `back` lands on the goal
            f0, fx, fy = (np.stack(back(p[:, 0] + dx, p[:, 1] + dy), -1) for dx, dy in ((0, 0), (4, 0), (0, 4)))
            e, a, b = goal - f0, (fx - f0) / 4, (fy - f0) / 4
            det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; det = np.where(abs(det) < .02, .02, det)
            move = np.c_[e[:, 0] * b[:, 1] - e[:, 1] * b[:, 0], a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]] / det[:, None]
            p += np.clip(move, -40, 40)
        return p[:, 0].reshape(shape), p[:, 1].reshape(shape)
    return there, back


def level_ridge(there, back, crest, aim, size):
    """Adds to a bend: moves the ridge line `crest` (points on the plain picture) to a chosen height by squeezing or
    stretching only what's above the trails. `aim` lists x, the ridge's height there, and where the trails begin."""
    pad = 600; xs = np.arange(-pad, size[0] + pad)
    even = lambda v: np.convolve(np.pad(v, 120, "edge"), np.ones(241) / 241, "valid")
    # today's ridge: going down each column of the bent picture, the first spot that isn't sky
    cols, rows = np.arange(-pad, size[0] + pad + 8, 8.), np.arange(-900, size[1], 3.)
    px, py = back(*np.meshgrid(cols, rows))
    land = py >= np.interp(px, *crest)
    old = np.interp(xs, cols, np.where(land.any(0), rows[land.argmax(0)], rows[-1]))
    calm = even(old); old = calm + (old - calm) - np.clip(old - calm, -30, 30)     # keeps small bumps, removes cliffs
    x, new, start = np.array(aim, float).T
    new, start = even(np.interp(xs, x, new)), even(np.interp(xs, x, start))
    start = np.maximum(start, even(np.maximum(start, old + 80)))         # where today's ridge is lower than that
    tall = np.maximum(start - old, 20), np.maximum(start - new, 20)      # room above the trails, before and after

    def move(x, y, a, b):                    # a height d above the trails, out of a, becomes one out of b
        i = np.clip(np.asarray(x, float) + pad, 0, len(xs) - 1).astype(int)
        a, b, d = a[i], b[i], start[i] - np.asarray(y, float)
        u = np.clip(d / a, 0, 1); q = a / b
        return np.where(d <= 0, y, start[i] - np.where(d < a, b * q * u / (1 + (q - 1) * u), b + d - a))
    def there2(x, y):
        x, y = there(x, y); return x, move(x, y, *tall)
    return there2, lambda x, y: back(x, move(x, y, *tall[::-1]))


def patches(rng, shape, cell):
    """Smooth noise from 0 to 1, evenly spread, varying over about `cell` pixels."""
    a = rng.random((shape[0] // cell + 3, shape[1] // cell + 3))
    a = Image.fromarray((a * 255).astype("uint8")).resize((shape[1], shape[0]), Image.BICUBIC)
    a = np.asarray(a).astype(int)
    return (np.cumsum(np.bincount(a.ravel(), minlength=256)) / a.size)[a]


def cloud(rng, X, Y, wide, tall, slant=0.):
    """Smooth noise, 0 to 1, in patches of that size; slant leans them to the right going down."""
    u, v = (X - slant * Y) / wide, Y / tall; u = u - u.min()
    g = rng.random((int(v.max()) + 3, int(u.max()) + 3)); i, j = v.astype(int), u.astype(int); u, v = u - j, v - i
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return g[i, j] * (1-u) * (1-v) + g[i, j+1] * u * (1-v) + g[i+1, j] * (1-u) * v + g[i+1, j+1] * u * v


def paint_scrub(im, outline, way, seed):
    """Paints an open, windblown face onto the slope: brush poking through the snow, and small ledges of rock. Gives where trees
    are scarce, as paint_cliffs does: they stand in clumps, away from the line `way`. All in pixels of the picture."""
    rng = np.random.default_rng(seed); pad = 12
    x0, y0 = (int(v) - pad for v in np.min(outline, 0)); x1, y1 = (int(v) + pad for v in np.max(outline, 0))
    Y, X = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
    noise = lambda *size: cloud(rng, X, Y, *size)
    m = Image.new("L", X.shape[::-1]); ImageDraw.Draw(m).polygon([(float(x - x0), float(y - y0)) for x, y in outline], fill=255)
    face = np.asarray(m.filter(ImageFilter.GaussianBlur(4))) / 255.
    far = np.min([np.hypot(X - x + x0, Y - y + y0) for x, y in way], 0)
    clump = np.clip((noise(20, 30, -.15) * .7 + noise(8, 11) * .3 - .41) / .10, 0, 1) * np.clip((far - 6) / 5, 0, 1)
    brush = np.clip((noise(2.6, 2.2) - .58) / .25, 0, 1) * np.clip((noise(15, 18) - .52) / .2 + clump * .5, 0, 1) * .42
    ledge = np.clip((noise(15, 4.2, -.5) - .66) / .07, 0, 1) * np.clip((noise(30, 24) - .44) / .10, 0, 1) * (.45 + .55 * noise(2.2, 3))
    img = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
    img *= 1 - (face * .10 * noise(11, 60, -.15))[..., None] * np.array([1.3, 1, .6])                # faint furrows downhill
    for cover, c in ((brush, (104, 116, 112)), (ledge, (74, 82, 97))):
        cover = (cover * face)[..., None]; img = img * (1 - cover) + np.array(c, float) * cover
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype("uint8")), (x0, y0))
    return x0, y0, 1 - clump * .92


def layers(noise, X, Y):
    """Rock in layers, like the cliffs on a painted trail map: snow lies on the ledge above each one and in gaps between the blocks.
    Gives how much rock each pixel has, 0 to 1, and its color: warm where the light falls on a ledge's edge, dark at the foot."""
    deep = (Y + 34 * noise(44, 30) + 11 * noise(12, 17) + 3 * noise(3.5, 5)) / 17
    p = deep - np.floor(deep)                    # 0 at the top of a layer, 1 at its foot
    ledge = np.clip(noise(15, 13) * .85 - .14, 0, .6)           # how much of each layer is under snow
    gaps = np.clip((noise(8, 21, .1) * .65 + noise(3.5, 12, .1) * .35 - .27) / .09, 0, 1)
    rock = np.clip((p - ledge) / .08 + (ledge < .02), 0, 1) * gaps
    q = np.clip((p - ledge) / (1 - ledge), 0, 1)[..., None]; crack = (.6 * noise(2.6, 8, .1) + .4 * noise(1.6, 4))[..., None]
    lit = np.clip(.92 - .95 * q + (crack - .5) * 1.7, 0, 1)
    return rock, np.array([62, 62, 94.]) * (1 - lit) + np.array([172, 162, 168.]) * lit


def paint_ribs(im, chutes, keep, steep):
    """Builds ribs of rock on the slope between `chutes`, lines with the top first: broken along the fall line, lit from the left,
    and throwing a shadow to the right. More rock where the ground is steeper. `keep` is 1 along every trail, which stays snow, and
    `steep` is the ground's slope in degrees; both cover the whole picture. Returns what paint_cliffs does."""
    rng = np.random.default_rng(17); pad, reach = 60, 34; every = np.concatenate(chutes)
    x0, y0 = (max(0, int(v) - pad) for v in every.min(0)); x1, y1 = (int(v) + pad for v in every.max(0)); x1 = min(im.width, x1); y1 = min(im.height, y1)
    Y, X = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
    noise = lambda *size: cloud(rng, X, Y, *size)
    first, second, along = np.full(X.shape, 1e3), np.full(X.shape, 1e3), np.zeros(X.shape)      # distances to the two nearest chutes
    for way in chutes:
        line = way - (x0, y0); d = np.diff(line, axis=0); n = len(d)
        (a, b), (e, f) = np.maximum(line.min(0) - 90, 0).astype(int), line.max(0).astype(int) + 90
        spot = np.s_[b:f, a:e]; x, y = X[spot], Y[spot]; far, at = np.full(x.shape, 1e3), np.zeros(x.shape)
        for i, ((ax, ay), (dx, dy)) in enumerate(zip(line, d)):
            k = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1); o = np.hypot(x - ax - k * dx, y - ay - k * dy)
            at = np.where(o < far, (i + k) / n, at); far = np.minimum(o, far)
        near = far < first[spot]
        second[spot] = np.where(near, first[spot], np.minimum(second[spot], far))
        along[spot] = np.where(near, at, along[spot]); first[spot] = np.minimum(first[spot], far)
    between = np.clip((reach * 2.6 - first - second) / 25, 0, 1)
    fade = np.clip(along / .05 + .3, 0, 1) * np.clip((.95 - along) / .35, 0, 1)
    want = np.clip((reach * (.55 + .75 * noise(26, 34)) - first) / 9, 0, 1) * fade * (1 - np.clip(keep[y0:y1, x0:x1], 0, 1))
    grain = .42 * noise(9, 17, .15) + .33 * noise(4, 10, .2) + .25 * noise(2.2, 4.5, .2)
    much = want * (.72 + .30 * between + np.clip((steep[y0:y1, x0:x1] - 38) / 14, -.2, .45)) + (grain - .5) * 1.1 + (noise(22, 30) - .5) * .7
    stone = np.clip((much - .38) / .10, 0, 1) * np.clip(want * 4, 0, 1)
    soft = lambda a, r: np.asarray(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))) / 255.
    stone = stone * np.clip((soft(stone, 3) - .22) / .12, 0, 1)      # no specks
    rock, color = layers(noise, X, Y); body = soft(stone, 4); stone = stone * rock
    color = color * (1 + np.clip(np.gradient(body, axis=1) * 2.5, -.22, .12))[..., None]                 # each rib is rounded
    img = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
    cast = np.clip(np.roll(soft(stone, 1.8), (3, 4), (0, 1)), 0, 1)[..., None] * .6
    img = img * (1 - cast) + np.array([124, 152, 194.]) * cast
    stone = stone[..., None] * .94
    img = img * (1 - stone) + color * stone
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype("uint8")), (x0, y0))
    return x0, y0, want


def sculpt(H, step, light, runs, strength):
    """Colors bare ground by its real shape, from fine laser heights: rock where it's steep, snow lying in the hollows between ribs, lit
    from one side with the shadows that ridges and ribs throw. `runs` is 1 along the trails, which stay snow. Gives a color for each spot."""
    soft = lambda a, m: blur(a, max(1, round(m / step)))
    ease = lambda a, lo, hi: (lambda k: k * k * (3 - 2 * k))(np.clip((a - lo) / (hi - lo), 0, 1))
    gy, gx = np.gradient(H, step); steep = np.degrees(np.arctan(np.hypot(gx, gy))); up_ = np.sqrt(gx**2 + gy**2 + 1)
    facing = lambda v: (-gx * v[0] - gy * v[1] + v[2]) / up_ / np.linalg.norm(v)
    near, wide = H - soft(H, 7), H - soft(H, 22)                 # above 0 on a rib, below 0 in a gully
    dark = np.zeros(H.shape); flat = math.hypot(light[0], light[1])
    for k in range(1, 90):                                       # is there higher ground toward the light?
        far = (k + k * k / 60) * step; i, j = round(far * light[1] / flat / step), round(far * light[0] / flat / step)
        edge = np.full(H.shape, -1e9)
        a, b = np.s_[max(0, -i):H.shape[0] - max(0, i)], np.s_[max(0, -j):H.shape[1] - max(0, j)]
        edge[a, b] = H[max(0, i):H.shape[0] - max(0, -i), max(0, j):H.shape[1] - max(0, -j)]
        dark = np.maximum(dark, np.clip((edge - H - far * light[2] / flat) / (1.5 + far * .06), 0, 1))
    sun = np.clip(facing(light), 0, 1) * (1 - soft(dark, 2) * .9)
    side = np.clip(facing((-.75, -.45, .38)), 0, 1)              # the sky's light, low from the left, shows the ribs inside a shadow
    hollow = np.clip(-near / 2.2, 0, 1) * .45 + np.clip(-wide / 9, 0, 1) * .55; rib = np.clip(near / 2.2, 0, 1) * .5 + np.clip(wide / 9, 0, 1) * .5

    rng = np.random.default_rng(7); Y, X = np.mgrid[0:H.shape[0], 0:H.shape[1]].astype(float) * step; noise = lambda *size: cloud(rng, X, Y, *size)
    grain = .5 * noise(9, 9) + .3 * noise(4.5, 4.5) + .2 * noise(30, 30)
    rock = ease(steep + 14 * rib - 15 * hollow + (grain - .5) * 15, 40, 48) * (1 - ease(runs, .15, .7))
    shelf = np.abs(((H + 5 * noise(60, 60) + 2 * noise(14, 14)) / 13) % 1 - .5) * 2      # level beds, with snow lying along some of them
    rock = rock * (1 - .75 * ease(shelf, .80, .97) * ease(noise(38, 38), .42, .62))
    tilt = np.clip(near / 1.6, -1, 1) * .5 + np.clip(wide / 8, -1, 1) * .5
    snow = np.clip(.02 + .72 * sun ** 1.25 + .30 * side + .20 * tilt - .16 * hollow, 0, 1)[..., None]
    snow = np.where(snow < .5, np.array([112, 143, 194.]) + (np.array([190, 210, 232.]) - np.array([112, 143, 194.])) * snow * 2,
                    np.array([190, 210, 232.]) + (np.array([253, 254, 254.]) - np.array([190, 210, 232.])) * (snow * 2 - 1))
    streak = .6 * noise(3.2, 3.2) + .4 * noise(7, 7)              # cracks and faces too small for the laser
    lit = np.clip(-.10 + .42 * sun + .50 * side ** 1.6 + .30 * tilt + (streak - .5) * .55, 0, 1)[..., None]
    stone = np.array([22, 35, 70.]) * (1 - lit) + np.array([138, 152, 182.]) * lit
    rock = (rock * strength)[..., None]
    return snow * (1 - rock) + stone * rock


def paint_cliffs(im, outline, bands, seed, layered=False):
    """Paints a rocky face onto the slope, before any trees: cool shade under a bright lip, and bare rock along `bands`
    (half its width, line), broken up by snow and by chutes running down through it. All in pixels of the picture. Gives where
    trees are scarce: the corner, and how bare each pixel is."""
    rng = np.random.default_rng(seed); pad = 30
    x0, y0 = (int(v) - pad for v in np.min(outline, 0)); x1, y1 = (int(v) + pad for v in np.max(outline, 0))
    Y, X = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float); shape = X.shape
    noise = lambda *size: cloud(rng, X, Y, *size)
    def mask(draw, soft):
        m = Image.new("L", shape[::-1]); draw(ImageDraw.Draw(m))
        return np.asarray(m.filter(ImageFilter.GaussianBlur(soft))) / 255.
    spot = [(float(x - x0), float(y - y0)) for x, y in outline]
    ragged = (noise(26, 40) - .5) * 9 + (noise(7, 12) - .5) * 5                      # the lip isn't a straight line
    inside = mask(lambda d: d.polygon(spot, fill=255), 1)
    inside = inside[np.clip(Y + ragged, 0, shape[0] - 1).astype(int), X.astype(int)]
    def lifted(d):                               # the same outline drawn upwards too, so only the sides and foot fade out
        for up in range(0, 90, 6): d.polygon([(x, y - up) for x, y in spot], fill=255)
    face = inside * np.clip(mask(lifted, 15) * 2 - .9, 0, 1)

    chute = np.clip((.36 - noise(21, 170, .6)) / .09, 0, 1) * (.6 + .4 * noise(9, 60, .6))        # snow running down
    rock = np.zeros(shape)
    for half, line in bands:
        line = np.array(line, float) - (x0, y0); a, d = line[:-1], np.diff(line, axis=0); far = np.full(shape, 1e9)
        for (ax, ay), (dx, dy) in zip(a, d):
            k = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            far = np.minimum(far, np.hypot(X - ax - k * dx, Y - ay - k * dy))
        rock = np.maximum(rock, 1.15 - far / (half * (.30 + 1.35 * noise(34, 26))))
    grain = .42 * noise(11, 13, .25) + .33 * noise(4, 9, .35) + .25 * noise(2.2, 4.5, .35)          # broken along the fall line
    ledge = noise(16, 3.2, -1.2)                                                      # snow lying on small ledges
    cover = np.clip((np.clip(rock, 0, 1) * .95 + (grain - .5) * 1.5 - .27 - .30 * (ledge > .68)) / .14, 0, 1) * face * (1 - chute)
    relief = np.gradient(grain, axis=1) * 3.2 - np.gradient(grain, axis=0) * 1.5     # lit from the upper left, only slightly
    tone = np.clip(.5 + relief + (noise(5, 8, .35) - .5) * .7, 0, 1)[..., None]

    img = np.asarray(im.crop((x0, y0, x1, y1)).convert("RGB")).astype(float)
    shade = (face * (.92 - .6 * chute) * (.8 + .2 * noise(40, 50, .5)))[..., None]
    img = img * (1 - shade * (1 - np.array([.80, .87, .955])))
    stone = np.array([62, 74, 94.]) * (1 - tone) + np.array([140, 152, 170.]) * tone
    if layered: part, stone = layers(noise, X, Y); cover = np.clip((np.clip(rock, 0, 1) - .30 + (grain - .5) * .9) / .12, 0, 1) * face * part
    img = img * (1 - cover[..., None] * .9) + stone * cover[..., None] * .9
    im.paste(Image.fromarray(np.clip(img, 0, 255).astype("uint8")), (x0, y0))
    return x0, y0, np.maximum(chute * 1.0, np.clip(rock * 1.6, 0, 1) * .62) * face


def build(mid):
    cfg, dem = MOUNTAINS[mid], Dem()
    south, west, north, east = cfg["bbox"]
    lat0, lon0 = (south + north) / 2, (west + east) / 2
    ky, kx = 111320.0, 111320.0 * math.cos(math.radians(lat0))
    th = math.radians(cfg["bearing"])
    forward, rise = cfg.get("view", (FORWARD, LIFT))

    def ground(lat, lon):            # metres: right across the view, and away from the viewer
        e, n = (np.asarray(lon) - lon0) * kx, (np.asarray(lat) - lat0) * ky
        return e * math.cos(th) - n * math.sin(th), e * math.sin(th) + n * math.cos(th)

    def unground(r, f):
        e = r * math.cos(th) + f * math.sin(th)
        n = -r * math.sin(th) + f * math.cos(th)
        return lat0 + n / ky, lon0 + e / kx

    trails, lifts = OrderedDict(), []
    added = [{"id": f"added {name}", "geometry": [{"lat": la, "lon": lo} for la, lo in pts],
              "tags": {"name": name, "piste:type": "downhill", "piste:difficulty": level}}
             for name, level, pts in cfg.get("add", [])]
    added += [{"id": f"added {name}", "geometry": [{"lat": la, "lon": lo} for la, lo in pts], "tags": {"name": name, "aerialway": kind}}
              for name, kind, pts in cfg.get("add_lifts", [])]
    for w in [*split_ways(load_osm(mid, cfg["bbox"]), cfg.get("split", {})), *added]:
        if w["id"] in cfg["skip_ways"]:
            continue
        t = w.get("tags", {})
        raw = " ".join((t.get("name") or t.get("piste:name", "")).split())
        names = cfg["rename"].get(raw, raw)
        names = cfg.get("ways", {}).get(w["id"], names)
        names = names if isinstance(names, tuple) else (names,)
        pts = [(p["lat"], p["lon"]) for p in w["geometry"]] + cfg.get("extend", {}).get(w["id"], [])
        if w["id"] in cfg.get("begin", {}):          # a different start, up to where it meets the way
            first = cfg["begin"][w["id"]]; end = np.array(first[-1])
            a, d = np.array(pts)[:-1], np.diff(pts, axis=0)
            k = np.clip(((end - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-18), 0, 1)
            pts = first + pts[np.hypot(*(a + k[:, None] * d - end).T).argmin() + 1:]
        lat, lon = np.array(pts).T
        if "aerialway" in t:
            if t["aerialway"] not in ("station", "pylon"):
                lifts.append((names[0], t["aerialway"], lat, lon))
            continue
        if t.get("piste:type") != "downhill":
            continue
        area = len(lat) > 3 and t.get("area") != "no" and lat[0] == lat[-1] and lon[0] == lon[-1]
        length = float(np.hypot(np.diff(lat) * ky, np.diff(lon) * kx).sum())
        for name in names:
            slide = name in cfg.get("slides", ())
            glade = name not in cfg.get("runs", ()) and (
                "Glade" in name or name in cfg["glades"] or t.get("gladed") == "yes")
            rec = trails.setdefault(name or f"_{w['id']}", {
                "name": name, "glade": glade or slide, "slide": slide, "parts": [], "part_levels": [], "part_keys": [], "levels": {}, "length": 0, "estimated": w in added})
            level = cfg.get("way_levels", {}).get(w["id"], LEVEL.get(t.get("piste:difficulty")))
            if isinstance(level, tuple):         # one for each half of a split way
                level = level[w.get("half", 0)]
            if slide: level = "expert"
            if level:
                rec["levels"][level] = rec["levels"].get(level, 0) + length
            rec["length"] += length / 2 if area else length      # an outline runs down and back up
            rec["parts"].append((area, lat, lon)); rec["part_levels"].append(level)
            rec["part_keys"].append(f"{w['id']}/{w['half']}" if "half" in w else str(w["id"]))
    for t in trails.values():        # rated by most of its length; "none" if OSM has no rating
        t["level"] = cfg.get("levels", {}).get(t["name"]) or (
            max(t["levels"], key=t["levels"].get) if t["levels"] else "none")

    allr, allf = zip(*[ground(la, lo) for t in trails.values() for _, la, lo in t["parts"]])
    allr, allf = np.concatenate(allr), np.concatenate(allf)
    margin = cfg.get("margin", MARGIN)
    r0, r1 = allr.min() - margin, allr.max() + margin
    f0, f1 = allf.min() - cfg.get("foreground", margin * 1.6), allf.max() + cfg.get("backdrop", margin * 3)
    s = WIDTH / (r1 - r0)
    step = 6.0 if s < 1.15 else 3.0          # finer ground for smaller mountains
    relief = cfg.get("relief")               # carve the ground itself from laser heights, so chutes and ribs are really there
    if relief: dem, step = Laser(dem), 2.0
    R, F = np.meshgrid(np.arange(r0, r1, step), np.arange(f0, f1, step))
    H = blur(dem.at(*unground(R, F)), 1 if relief else int(12 / step))

    def height(r, f):
        i = np.clip((np.asarray(f) - f0) / step, 0, H.shape[0] - 1.01)
        j = np.clip((np.asarray(r) - r0) / step, 0, H.shape[1] - 1.01)
        a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
        return H[a, b]*(1-u)*(1-v) + H[a+1, b]*u*(1-v) + H[a, b+1]*(1-u)*v + H[a+1, b+1]*u*v

    up = lambda f, h: f * forward + h * rise
    vtop = up(F, H).max() + 170
    tr, tf = allr, allf
    vbot = up(tf, height(tr, tf)).min() - (1500 if cfg.get("layout") else 150)      # a bend needs some to spare
    HEIGHT = int((vtop - vbot) * s)
    screen = plain = lambda r, f: ((np.asarray(r) - r0) * s, (vtop - up(np.asarray(f), height(r, f))) * s)
    bent = lambda x, y: (x, y)
    layout = ROOT / "tools" / "layouts" / f"{mid}.json"
    layout = json.loads(layout.read_text("utf8")) if cfg.get("layout") else None
    if layout:                               # bend the picture so landmarks sit where the resort's map has them
        la, lo, x, y = np.array(layout["points"]).T
        (wider, taller), (dx, dy) = layout["scale"], layout["shift"]
        src, dst = np.c_[plain(*ground(la, lo))], np.c_[x * wider + dx, y * taller + dy]
        sky_y = (vtop - up(F, H).max(0)) * s
        bent, unbent = fit_bend(src, dst, layout["size"])
        off = np.hypot(*(np.c_[bent(*src.T)] - dst).T)
        print(f"landmarks: {off.mean():.0f} px off on average, the worst are")
        for i in np.argsort(-off)[:5]: print(f"  {off[i]:.0f} px: {la[i]}, {lo[i]} at {x[i]:.0f}, {y[i]:.0f} on the resort's map")
        crest = np.linspace(0, WIDTH, 200)
        bent, unbent = level_ridge(bent, unbent, (crest, np.interp(crest, np.arange(len(sky_y)) * step * s, sky_y)),
                                   layout["ridge"], layout["size"])
        screen = lambda r, f: bent(*plain(r, f))

    # --- cut mask on the ground plane: no trees on runs, thin trees in glades
    ms = 1 / 3.0
    size = (int((r1 - r0) * ms), int((f1 - f0) * ms))
    cut, thin, gone = (Image.new("L", size) for _ in range(3))   # `gone`: trees taken out without changing the others
    dc, dt, dg = map(ImageDraw.Draw, (cut, thin, gone))
    def cable(r, f, name=""):                    # lifts stay straight between their ends, whatever the bend does to the ground below
        x, y = screen(r, f)
        if layout:
            def corners(i, j):                   # a few lifts really do turn partway: keep those points
                off = abs((r[j] - r[i]) * (f[i:j+1] - f[i]) - (f[j] - f[i]) * (r[i:j+1] - r[i])) / (math.hypot(r[j] - r[i], f[j] - f[i]) or 1)
                k = i + int(off.argmax())
                return corners(i, k)[:-1] + corners(k, j) if off.max() > 20 else [i, j]
            fixed = corners(0, len(r) - 1)
            if name in layout.get("turns", ()):  # drawn with one turn, as on the resort's map: where the ground bends most
                dx, dy = x[-1] - x[0], y[-1] - y[0]
                fixed = sorted({*fixed, int(abs(dx * (y - y[0]) - dy * (x - x[0])).argmax())})
            u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
            x, y = np.interp(u, u[fixed], x[fixed]), np.interp(u, u[fixed], y[fixed])
        return x, y
    def ground_at(x, y, near):                   # the ground seen at a spot in the picture; `near` is roughly how far away
        x, y = unbent(x, y); r, far = r0 + x / s, np.arange(f0, f1, step)
        off = abs(vtop - up(far, height(r[:, None], far[None])) - y[:, None] / s) + .03 * abs(far - near[:, None])
        return r, far[off.argmin(1)]             # where a hill hides it, the spot nearest the real one
    def finer(r, f, gap):                        # with extra points, at most `gap` apart
        R2, F2 = [r[0]], [f[0]]
        for k in range(1, len(r)):
            n = max(1, int(math.hypot(r[k]-r[k-1], f[k]-f[k-1]) / gap))
            for q in range(1, n + 1):
                R2.append(r[k-1] + (r[k]-r[k-1]) * q / n); F2.append(f[k-1] + (f[k]-f[k-1]) * q / n)
        return np.array(R2), np.array(F2)

    # Lifts are drawn straight but the ground bends, so a run that really lies under a lift would drift away from it.
    # `pulls` holds, for each such lift, places along its real line, the way from there to the drawn line, and how
    # much of that to apply (0 where no run follows the lift).
    pulls = []
    if layout:
        lines = [finer(*ground(la, lo), 10) for t in trails.values() for area, la, lo in t["parts"] if not area]
        spots_ = np.concatenate([np.c_[r, f] for r, f in lines])
        ways = np.concatenate([np.c_[np.gradient(r), np.gradient(f)] for r, f in lines])
        ways /= np.maximum(np.hypot(*ways.T), 1e-9)[:, None]
        for name, kind, la, lo in lifts:
            r, f = ground(la, lo)
            if kind == "magic_carpet" or math.hypot(r[-1] - r[0], f[-1] - f[0]) < 150: continue
            p = np.c_[finer(r, f, 10)]; way = np.gradient(p, axis=0); way /= np.maximum(np.hypot(*way.T), 1e-9)[:, None]
            along = (np.hypot(*(p[:, None] - spots_[None]).T).T < 30) & (abs(way @ ways.T) > .92)
            under = np.convolve(np.pad(along.any(1), 6, "edge"), np.ones(13), "valid") >= 9      # most of 130 m
            if not under.any(): continue
            much = np.convolve(np.pad(under.astype(float), 12, "edge"), np.hanning(27)[1:-1] / 13, "valid")
            much = np.minimum(1, much * 1.6)
            q, (cx, cy) = np.c_[screen(*p.T)], cable(r, f, name)
            best, way = np.full(len(q), np.inf), np.zeros_like(q)
            for k in range(len(cx) - 1):         # from each place to the nearest one on the drawn line
                a, d = np.array([cx[k], cy[k]]), np.array([cx[k+1] - cx[k], cy[k+1] - cy[k]])
                to = a + np.clip((q - a) @ d / max(d @ d, 1e-9), 0, 1)[:, None] * d - q
                far = np.hypot(*to.T); way[far < best] = to[far < best]; best = np.minimum(best, far)
            pulls.append((q, way * much[:, None], max(30, 3 * (best * much).max())))
            print(f"runs under {name or 'a lift'}: moved up to {(best * much).max():.0f} px to stay under it")
    def place(r, f):                             # where a trail goes in the picture
        x, y = map(np.asarray, screen(r, f))
        if not pulls: return x, y
        move, total, most = np.zeros((len(x), 2)), np.full(len(x), 1e-9), np.zeros(len(x))
        for q, way, reach in pulls:              # in full close to the lift, fading out so neighbours keep their order
            d = np.hypot(x[:, None] - q[None, :, 0], y[:, None] - q[None, :, 1]); k = d.argmin(1); d = d.min(1)
            u = np.clip((d - 14) / reach, 0, 1); u = 1 - u * u * (3 - 2 * u)
            v = u / (d + 4) ** 2
            move += way[k] * v[:, None]; total += v; most = np.maximum(most, u)
        move *= (most / total)[:, None]
        return x + move[:, 0], y + move[:, 1]

    wide = {k: (t["name"], la, lo) for t in trails.values() if not t["glade"]
            for k, (area, la, lo) in zip(t["part_keys"], t["parts"]) if not area} if cfg.get("widths") else {}
    if wide:
        r, f = map(np.concatenate, zip(*[ground(la, lo) for _, la, lo in wide.values()]))
        least = 17 / np.median(np.abs(screen(r + 5, f)[0] - screen(r - 5, f)[0]) / 10)   # metres that make 17 px, to stay in sight
        wide = widths.load(mid, cfg["bbox"], ROOT, wide, ground, unground, cfg.get("heights", 1))
    for t in trails.values():
        for key, (area, la, lo) in zip(t["part_keys"], t["parts"]):
            d, (r, f) = dt if t["glade"] else dc, ground(la, lo)
            if key in wide:
                r, f = finer(r, f, 5); left, right = widths.sides(wide[key], r, f, ground)
                more = np.maximum(least - left - right, 0) / 2; left, right = left + more, right + more
            if pulls:
                R2, F2 = finer(r, f, 15); (x, y), (x0, y0) = place(R2, F2), screen(R2, F2)
                moved = np.hypot(x - x0, y - y0) > .5
                if moved.any():                  # clear the ground where it's drawn
                    r, f = R2, F2; r[moved], f[moved] = ground_at(x[moved], y[moved], f[moved])
            p = [(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(r, f)]
            if key in wide:                      # its own width at every point
                ahead = np.gradient(np.c_[r, f], axis=0); ahead /= np.maximum(np.hypot(*ahead.T), 1e-9)[:, None]
                edges = [((np.c_[r, f] + np.c_[-ahead[:, 1], ahead[:, 0]] * w[:, None] - (r0, f0)) * ms) for w in (left, -right)]
                for k in range(len(r) - 1):
                    d.polygon([tuple(map(float, e)) for e in (edges[0][k], edges[0][k+1], edges[1][k+1], edges[1][k])], fill=255)
            elif area: d.polygon(p, fill=255)
            else: d.line(p, fill=255, width=int((70 if t["glade"] else 46) * ms), joint="curve")
    for name, _, la, lo in lifts:                # the strip cleared under each lift
        r, f = ground(la, lo)
        if layout:
            x, y = cable(r, f, name)
            u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
            t = np.union1d(np.linspace(0, u[-1], max(2, int(u[-1] / 6))), u)
            r, f = ground_at(np.interp(t, u, x), np.interp(t, u, y), np.interp(t, u, f))
        dc.line([(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(r, f)], fill=255, width=int(24 * ms))

    for wide_, spot in cfg.get("cuts", []):       # strips cut through the woods that aren't trails: seen, never asked
        r, f = finer(*ground(*np.array(spot).T), 5)
        if layout: x, y = place(r, f); r, f = ground_at(x, y, f)
        dc.line([(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(r, f)], fill=255, width=int(wide_ * ms), joint="curve")
    for what, fill in (("clear", 255), ("clumps", 0)):       # open snow that isn't part of a trail; trees standing in the open
        for spot in cfg.get(what, []):
            r, f = ground(*np.array(spot).T)
            dc.polygon([(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(r, f)], fill=fill)

    props, flat = [], []                         # props stand up and are drawn among the trees: (distance, draw)
    rocky, scrubby = (Image.new("L", cut.size) for _ in range(2))        # small trees scattered over cliffs, and in clumps
    for what, mask in (("cliffs", rocky), ("scrub", scrubby)):
        for spot, _ in cfg.get(what, []):
            p = [(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(*ground(*np.array(spot).T))]
            dc.polygon(p, fill=0); ImageDraw.Draw(mask).polygon(p, fill=255)
    scrubby = np.asarray(scrubby); rocky = np.asarray(rocky) * (scrubby == 0); small = rocky | scrubby

    # --- the base village, for mountains that ask for it
    if cfg.get("village"):
        dice = random.Random(11)
        stand = lambda f, y, draw: props.append((-y if layout else f, draw))
        pole = lambda r, f: tuple(map(float, screen(r, f)))
        inside = lambda r, f: r.min() > r0 + 20 and r.max() < r1 - 20 and f.min() > f0 + 20 and f.max() < f1 - 20
        def clear(r, f, wide, area=False, dc=dc):       # no trees here, nor just in front, where they'd hide it
            for near in (0, 12, 24):
                p = [((a - r0) * ms, (c - near - f0) * ms) for a, c in zip(r, f)]
                if area: dc.polygon(p, fill=255)
                dc.line(p, fill=255, width=max(1, int(wide * ms)))
        def footprint(r, f):                         # stands level, at the height of its middle; drawn larger than life
            x, y = map(float, plain(r.mean(), f.mean()))
            if layout:                           # moved and turned by the bend, but stretched only partly
                at = np.c_[bent(np.array([x, x + 6, x]), np.array([y, y, y + 6]))]
                turn = np.c_[at[1] - at[0], at[2] - at[0]] / 6 * (1, forward) / [[1], [forward]]             # as if from straight above
                u, size, v = np.linalg.svd(turn)
                foot = at[0] + np.c_[r - r.mean(), f.mean() - f] @ (u * (size / math.sqrt(size[0] * size[1])) ** .5 @ v).T * (1, forward) * s * 1.25 * math.sqrt(size[0] * size[1]) ** .3
                return [tuple(p) for p in foot.tolist()]
            foot = np.c_[x + (r - r.mean()) * s * 1.25, y - (f - f.mean()) * s * 1.25 * forward]
            return [tuple(p) for p in foot.tolist()]
        def add_building(r, f, foot, tall, wall, lit):
            stand(f.mean() - np.ptp(f) / 2, max(p[1] for p in foot), lambda im: draw_building(im, foot, tall * s, wall, lit, forward))
        area = cfg["village"]                    # True for everything, or (south, west, north, east) for just that part
        count, known = 0, []
        fast_lifts = set(cfg.get("fast_lifts", ()))              # high-speed chairs; names like "Flyer" can mislead
        if fast_lifts - {l[0] for l in lifts}: raise SystemExit(f"fast_lifts not found: {fast_lifts - {l[0] for l in lifts}}")
        ends = []                                # the terminals: name, x, y, way the cable leaves, length, kind, distance
        for name, kind, la, lo in lifts:
            if kind == "magic_carpet": continue
            r, f = ground(la, lo); x, y = cable(r, f, name)
            fast = kind == "gondola" or name in fast_lifts
            style = "tram" if kind == "cable_car" else "hood" if fast else "wheel" if kind == "chair_lift" else "post"
            size = min(50, max(28, 46 * s)) if fast or style == "tram" else min(42, max(24, 42 * s)) if style == "wheel" else 22
            for i, j in ((0, 1), (-1, -2)):
                ends.append((name, x[i], y[i], (x[j] - x[i], y[j] - y[i]), size, style, f[i]))
        raised = lambda pts, h: [pts, [(x, y - h) for x, y in pts]] + [[p, q, (q[0], q[1] - h), (p[0], p[1] - h)] for p, q in zip(pts, pts[1:] + pts[:1])]
        def on_terminal(foot, high):             # the terminal a building gets in the way of, and if it stands right on it
            for end in ends:
                name, x, y, way, size, style, _ = end
                if not (min(p[0] for p in foot) - 80 < x < max(p[0] for p in foot) + 80 and
                        min(p[1] for p in foot) - 80 < y < max(p[1] for p in foot) + 80): continue
                at = terminal_place(x, y, way, size, style)[0]; u0, u1, v = TERMINAL[style]
                box = [at(u, w) for u, w in ((u0, -v), (u1, -v), (u1, v), (u0, v))]
                ground_ = max(overlap([foot], [box]))
                seen_ = max(overlap(raised(foot, high * 1.4), raised(box, size * (.42 if style == "hood" else .45))))
                if ground_ > .12 or seen_ > .08: return end, ground_ > .12
            return None, False
        drawn, moving = [], []                   # outlines of the buildings drawn, and the lodges to move clear of a terminal
        def shift_lodges():
            full = Image.new("L", (WIDTH, HEIGHT)); d = ImageDraw.Draw(full)     # what a moved lodge mustn't hide
            line = lambda x, y, wide: d.line([*zip(map(float, x), map(float, y))], fill=1, width=wide, joint="curve")
            for t in trails.values():
                for area_, la, lo in t["parts"]:
                    if not t["glade"]: line(*place(*finer(*ground(la, lo), 15)), 12)
            for name, _, la, lo in lifts: line(*cable(*ground(la, lo), name), 12)
            for kind, r, f in flat:
                x, y = screen(r, f)
                if kind in ("parking", "water"): d.polygon([*zip(map(float, x), map(float, y))], fill=1)
                else: line(x, y, 14)
            for _, x, y, way, size, style, _ in ends:
                at = terminal_place(x, y, way, size, style)[0]; u0, u1, _ = TERMINAL[style]
                for pts in raised([at(u, v) for u, v in ((u0, -.4), (u1, -.4), (u1, .4), (u0, .4))], size * .45): d.polygon(pts, fill=1)
            for shapes in drawn:
                for pts in shapes: d.polygon(pts, fill=1)
            spots = sorted((math.hypot(dx, 1.4 * dy), dx, dy) for dx in range(-150, 151, 3) for dy in range(-105, 106, 3))
            for name, r, f, foot, tall, wall, lit in moving:
                body = raised(foot, tall * s * 1.75); every = [p for pts in body for p in pts]
                x0, y0 = (int(min(p[i] for p in every)) - 3 for i in (0, 1))
                m = Image.new("L", tuple(int(max(p[i] for p in every)) + 4 - o for i, o in enumerate((x0, y0)))); e = ImageDraw.Draw(m)
                for pts in body:
                    pts = [(x - x0, y - y0) for x, y in pts]; e.polygon(pts, fill=1); e.line(pts + pts[:1], fill=1, width=4)
                m, taken = np.asarray(m) > 0, np.asarray(full); h, w = m.shape
                for far, dx, dy in spots:
                    x, y = x0 + dx, y0 + dy
                    if x < 0 or y < 0 or x + w > WIDTH or y + h > HEIGHT or taken[y:y+h, x:x+w][m].any(): continue
                    foot = [(a + dx, b + dy) for a, b in foot]
                    if far:
                        at = np.array(foot); r, f = ground_at(at[:, 0], at[:, 1], np.full(len(at), f.mean())); clear(r, f, 22, True, dg)
                        print(f"moved {name} {math.hypot(dx, dy):.0f} px, clear of a terminal")
                    for pts in raised(foot, tall * s * 1.75): d.polygon(pts, fill=1)
                    add_building(r, f, foot, tall, wall, lit); break
                else: print(f"left out {name}: no clear spot near its terminal")
        runs = np.asarray(cut) > 0
        scene = load_scene(mid, cfg["bbox"])
        is_road = lambda t: ROAD_LIKE.get(t.get("highway"), t.get("highway")) in ROADS and t.get("service") not in ("driveway", "parking_aisle")
        spot_of = lambda p: (p["lat"], p["lon"])
        scene = scene + missing_links(scene, is_road)
        scene += [{"type": "way", "tags": {"amenity": "parking"}, "geometry": [{"lat": la, "lon": lo} for la, lo in [*lot, lot[0]]]}
                  for lot in cfg.get("parking", [])]
        meets = {}                               # how many roads pass each point
        for e in scene:
            if e["type"] == "way" and is_road(e.get("tags", {})):
                for at in {spot_of(p) for p in e["geometry"]}: meets[at] = meets.get(at, 0) + 1
        for e in scene:
            t = e.get("tags", {})
            if e["type"] == "node":
                continue
            la, lo = np.array([(p["lat"], p["lon"]) for p in e["geometry"]]).T
            if area is not True and not (area[0] < la.mean() < area[2] and area[1] < lo.mean() < area[3]):
                continue
            r, f = ground(la, lo)
            if f.min() > allf.max() + 250: continue       # lost in the hills behind
            if is_road(t):
                if e.get("id") in cfg.get("skip_roads", ()): continue
                road = ROAD_LIKE.get(t["highway"], t["highway"])
                joined = [meets[spot_of(e["geometry"][k])] > 1 for k in (0, -1)]
                u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
                every = np.union1d(u, np.arange(0, u[-1], 10)); r, f = np.interp(every, u, r), np.interp(every, u, f)
                keep = (r > r0 + 5) & (r < r1 - 5) & (f > f0 + 5) & (f < min(f1 - 5, allf.max() + 250))
                if road == "service" and e.get("id") not in cfg.get("whole_roads", ()):     # a road along a run would look like a trail; one that just crosses it is fine
                    seen = keep.copy()
                    keep[keep] = ~runs[((f[keep] - f0) * ms).astype(int), ((r[keep] - r0) * ms).astype(int)]
                    for gap in np.split(np.arange(len(r)), np.flatnonzero(np.diff(keep.astype(int))) + 1)[1:-1]:
                        if seen[gap].all() and every[gap[-1]] - every[gap[0]] < 100: keep[gap] = True
                for some in np.split(np.arange(len(r)), np.flatnonzero(np.diff(keep.astype(int))) + 1):
                    # no scraps, but a short piece that joins other roads stays: OSM splits roads at bridges
                    tied = [j for j, k, n in zip(joined, (0, -1), (0, len(r) - 1)) if some[k] == n]
                    if keep[some[0]] and len(some) > 1 and (every[some[-1]] - every[some[0]] > 40 or tied and all(tied)):
                        flat.append((road, r[some], f[some])); clear(r[some], f[some], {"secondary": 26, "tertiary": 22}.get(road, 18))
            elif not inside(r, f):
                continue
            elif "building" in t:
                size = abs(np.dot(r[:-1], f[1:]) - np.dot(r[1:], f[:-1])) / 2
                if size < 60: continue
                clear(r, f, 22, True); wall = dice.choice(WALLS)
                foot, tall = footprint(r[:-1], f[:-1]), 11 if size < 350 else 15 if size < 1200 else 20
                taken, under = on_terminal(foot, tall * s)
                lodge = size > 1000 or (size > 350 and not under) or ("name" in t and "terminal" not in t["name"].lower())
                if size > 2500:                  # too big to move; a terminal inside it isn't seen
                    if under: ends.remove(taken)
                elif taken and lodge and layout:
                    moving.append((t.get("name", f"a building ({size:.0f} m2)"), r[:-1], f[:-1], foot, tall, wall, size > 350)); continue
                elif taken:                      # most often the shed its chairs are kept in
                    print(f"left out {t.get('name', 'a building')} ({size:.0f} m2): in the way of a terminal of {taken[0] or 'a lift'}"); continue
                count += 1
                if "name" in t: known.append(t["name"])
                drawn.append(raised(foot, tall * s * 1.75))
                add_building(r[:-1], f[:-1], foot, tall, wall, size > 350)
            elif t.get("amenity") == "parking":
                flat.append(("parking", r, f)); clear(r, f, 12, True)
            elif t.get("natural") == "water":
                flat.append(("water", r, f)); clear(r, f, 14, True)
            elif t.get("leisure") == "golf_course":
                dt.polygon([((a - r0) * ms, (c - f0) * ms) for a, c in zip(r, f)], fill=255)
        for name, kind, la, lo in lifts:
            if kind == "magic_carpet": continue
            r, f = ground(la, lo)
            x, y = cable(r, f, name)
            run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
            for i in range(1, len(r) - 1):       # OSM has a point for each tower
                if kind == "cable_car":
                    stand(f[i] - 34, y[i] + 34, lambda im, a=(x[i], y[i], 34): draw_tram_tower(im, *a)); continue
                dx, dy = x[i+1] - x[i-1], y[i+1] - y[i-1]; k = 3.4 / (math.hypot(dx, dy) or 1)
                stand(f[i] - 8, y[i] + 9, lambda im, a=(x[i], y[i], 9, (-dy * k, dx * k * .6)): draw_tower(im, *a))
            spaced = (run[-1] * .3, run[-1] * .7) if kind == "cable_car" else np.arange(14, run[-1] - 10, 24)    # a tram has two cabins
            for far in spaced:
                a, b, c = np.interp(far, run, x), np.interp(far, run, y), np.interp(far, run, f)
                if kind == "cable_car":
                    stand(c - 24, b + 24, lambda im, a=(a, b, 17): draw_tram_cabin(im, *a)); continue
                stand(c - 9, b + 9, lambda im, a=(a, b, 2.2, kind == "gondola"): draw_chair(im, *a))
            for i in (0, -1):
                clear(np.array([r[i] - 14, r[i] + 14]), np.array([f[i], f[i]]), 24)
        for _, x, y, way, size, style, far in ends:
            stand(far - 10, y + size * .4, lambda im, a=(x, y, way, size, style): draw_terminal(im, *a))
        shift_lodges(); count += len(moving)
        props.sort(key=lambda p: -p[0])
        print(f"village: {count} buildings, named ones:", ", ".join(known) or "none")
    cut, thin, gone = map(np.asarray, (cut, thin, gone))

    # --- terrain: paint far-to-near so ridges hide what is behind them
    gy, gx = np.gradient(H, step)
    alpine = None                                # with "alpine": 1 where trees are short and frosted, near a summit
    woods = None                                 # with "woods": how thick the forest really is, 0 to 1, on the same grid as `cut`
    if cfg.get("woods"):
        f, r = np.mgrid[0:cut.shape[0], 0:cut.shape[1]]
        share = widths.cover(CACHE / f"{mid}.woods.png", *unground(r0 + r / ms, f0 + f / ms))
        fit = lambda a: np.asarray(Image.fromarray(a.astype("f4")).resize(cut.shape[::-1], Image.BILINEAR))
        bare_rock = np.clip((np.degrees(np.arctan(np.hypot(fit(gx), fit(gy)))) - 40) / 8, 0, 1)      # shaded cliffs pass for trees
        woods = np.clip((share - .03) / (cfg["woods"] - .03), 0, 1) * (1 - bare_rock)
        def within(spot, soft):                  # 1 inside an outline, 0 outside
            m = Image.new("L", cut.shape[::-1]); ImageDraw.Draw(m).polygon([(float(a - r0) * ms, float(c - f0) * ms) for a, c in zip(*ground(*np.array(spot).T))], fill=255)
            return np.asarray(m.filter(ImageFilter.GaussianBlur(soft))) / 255.
        for thick, spot in cfg.get("woods_fix", []):
            m = within(spot, 6); woods = woods * (1 - m) + thick * m
        if cfg.get("alpine"): alpine = within(cfg["alpine"], 9)
    light = np.array([-.55, .25, .62]); light /= np.linalg.norm(light)
    shade = (-gx * light[0] - gy * light[1] + light[2]) / np.sqrt(gx**2 + gy**2 + 1)
    shade = np.clip((shade - .35) / .6, 0, 1)
    lo, hi = np.array([150, 180, 208.]), np.array([250, 252, 253.])
    lo = lo + (hi - lo) * cfg.get("snow", 0)     # 0 to 1: how much to brighten snow in the shade
    col = lo + (hi - lo) * shade[..., None]
    if cfg.get("steep") or cfg.get("chutes"):    # from sharper heights, so gullies show
        ty, tx = np.gradient(blur(dem.at(*unground(R, F)), 1), step); slope = np.degrees(np.arctan(np.hypot(tx, ty)))
        dim = 1 - np.clip(((-tx * light[0] - ty * light[1] + light[2]) / np.sqrt(tx**2 + ty**2 + 1) - .35) / .6, 0, 1)
        dim = (np.clip((slope - 28) / 18, 0, 1) * (.25 + .75 * dim) * cfg.get("steep", 0))[..., None]
        col = col * (1 - dim) + np.array([108, 138, 186.]) * dim
    if relief:
        runs = Image.new("L", H.shape[::-1]); d = ImageDraw.Draw(runs)       # snow stays on every trail
        for t in trails.values():
            for area, la, lo in t["parts"]:
                if not area: d.line([(float((a - r0) / step), float((c - f0) / step)) for a, c in zip(*ground(la, lo))], fill=255, width=round(16 / step), joint="curve")
        col = sculpt(H, step, light, np.asarray(runs.filter(ImageFilter.GaussianBlur(6 / step))) / 255., relief)
    tone, floor = cfg.get("forest", (1, 1))      # brightness of the trees, and of the snow under them
    if floor != 1:
        open_ = Image.fromarray(cut if woods is None else np.maximum(cut, (255 * (1 - woods)).astype("u1"))).resize((H.shape[1], H.shape[0]), Image.BOX).filter(ImageFilter.GaussianBlur(1))
        near = np.clip((allf.max() + 320 - F) / 260, 0, 1)       # distant hills stay pale
        col = col * (1 - (1 - floor) * near * (1 - np.asarray(open_) / 255.))[..., None]
    sky = np.linspace(0, 1, HEIGHT)[:, None, None] * 3
    img = np.array([126, 172, 208.]) + (np.array([226, 238, 245.]) - np.array([126, 172, 208.])) * np.clip(sky, 0, 1)
    img = np.repeat(img, WIDTH, 1)
    seen = np.full((HEIGHT, WIDTH), np.nan)      # how far away the ground in each pixel is
    xs = np.arange(WIDTH); cj = np.clip((xs / s / step), 0, H.shape[1] - 1.01)
    b = cj.astype(int); v = cj - b
    for i in range(H.shape[0] - 1, -1, -1):
        h = H[i, b] * (1 - v) + H[i, b + 1] * v
        y = (vtop - up(f0 + i * step, h)) * s
        c = col[i, b] * (1 - v)[:, None] + col[i, b + 1] * v[:, None]
        y = np.floor(y).astype(int)
        for k in range(cfg.get("fill", 8)):      # deep enough to close the gap to the next row; steep faces need more
            ok = (y + k >= 0) & (y + k < HEIGHT)
            img[y[ok] + k, xs[ok]] = c[ok]
            seen[y[ok] + k, xs[ok]] = f0 + i * step
    width, tall = WIDTH, HEIGHT
    if layout:
        width, tall = layout["size"]
        x, y = unbent(*np.meshgrid(np.arange(width), np.arange(tall)))
        x, y = np.clip(x, 0, WIDTH - 1.01), np.clip(y, 0, HEIGHT - 1.01)
        i, j = y.astype(int), x.astype(int); u, v = (x - j)[..., None], (y - i)[..., None]
        img = img[i, j] * (1-u) * (1-v) + img[i, j+1] * u * (1-v) + img[i+1, j] * (1-u) * v + img[i+1, j+1] * u * v
        seen, across = seen[i, j], r0 + x / s
    im = Image.fromarray(np.clip(img, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))

    bare = np.zeros((tall, width), "f4")         # how free of trees the cliffs and scrub are
    line = lambda pts, gap_=8: np.c_[screen(*finer(*ground(*np.array(pts).T), gap_))]
    rough = [paint_cliffs(im, line(spot + spot[:1]), [(wide_ * s / 2, line(pts)) for wide_, pts in bands], 31 + n, cfg.get("layered", False))
             for n, (spot, bands) in enumerate(cfg.get("cliffs", []))]
    rough += [paint_scrub(im, line(spot + spot[:1]), line(way, 4), 61 + n) for n, (spot, way) in enumerate(cfg.get("scrub", []))]
    if cfg.get("chutes"):
        ways = [line(np.c_[la, lo], 4) for name in cfg["chutes"] for _, la, lo in trails[name]["parts"]]
        ways = [w if w[-1, 1] > w[0, 1] else w[::-1] for w in ways if abs(w[-1, 1] - w[0, 1]) > .2 * abs(w[-1, 0] - w[0, 0])]     # not links across
        keep = Image.new("L", (width, tall)); d = ImageDraw.Draw(keep)
        for t in trails.values():
            for _, la, lo in t["parts"]: d.line([tuple(map(float, q)) for q in line(np.c_[la, lo], 4)], fill=255, width=15, joint="curve")
        far_ = across if layout else np.broadcast_to(r0 + np.arange(width) / s, seen.shape)
        at = np.clip((np.nan_to_num(seen, nan=f0) - f0) / step, 0, H.shape[0] - 1).astype(int), np.clip((far_ - r0) / step, 0, H.shape[1] - 1).astype(int)
        rough.append(paint_ribs(im, ways, np.asarray(keep.filter(ImageFilter.GaussianBlur(1.5))) / 255. * 1.2, slope[at]))
    for x, y, part in rough:
        up_, left_ = max(0, -y), max(0, -x); part = part[up_:tall - y, left_:width - x]
        old = bare[y + up_:y + up_ + part.shape[0], x + left_:x + left_ + part.shape[1]]; np.maximum(old, part, out=old)

    if flat:                                     # what lies on the ground: roads, parking, ponds
        large = im.resize((width * 2, tall * 2), Image.BICUBIC); d = ImageDraw.Draw(large)
        def trace(r, f):                         # with extra points, to follow the ground
            u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r), np.diff(f)))])
            t = np.union1d(np.linspace(0, u[-1], max(2, int(u[-1] / 15))), u)
            x, y = screen(np.interp(t, u, r), np.interp(t, u, f))
            return [(float(a) * 2, float(c) * 2) for a, c in zip(x, y)]
        order = {"water": 0, "parking": 1, "service": 2, "residential": 3, "tertiary": 4, "secondary": 5}
        flat.sort(key=lambda z: order[z[0]])
        for kind, r, f in flat:
            p = trace(r, f)
            if kind == "water":
                d.polygon(p, fill=(176, 206, 224)); d.line(p, fill=(238, 245, 249), width=4)
            elif kind == "parking":
                d.polygon(p, fill=(158, 166, 174)); d.line(p, fill=(240, 245, 249), width=4)
        roads = [(k, trace(r, f)) for k, r, f in flat if k in ROADS]
        for grow, c in ((5, (240, 245, 249)), (0, (134, 142, 150))):         # snowbanks first
            if not grow:                         # traced lots open onto the road they touch, with no snowbank between
                for lot in cfg.get("parking", []): d.polygon(trace(*ground(*np.array([*lot, lot[0]]).T)), fill=(158, 166, 174))
            for k, p in roads:
                wide = max(2, round(ROADS[k] * s * 2)) + grow; d.line(p, fill=c, width=wide, joint="curve")
                for x, y in p: d.ellipse((x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2), fill=c)     # no cracks at bends or joins
        for k, p in roads:
            if k == "secondary": d.line(p, fill=(214, 200, 140), width=1)
        for kind, r, f in flat:
            if kind != "parking": continue
            spot = Image.new("L", (int(np.ptp(r)) + 1, int(np.ptp(f)) + 1))
            ImageDraw.Draw(spot).polygon([(a - r.min(), c - f.min()) for a, c in zip(r, f)], fill=255)
            spot = np.asarray(spot)
            for c in np.arange(8, spot.shape[0] - 8, 13):
                for a in np.arange(6, spot.shape[1] - 6, 6.5):
                    if spot[int(c), int(a)] and spot[int(c) - 5, int(a)] and dice.random() < .62:
                        x, y = pole(r.min() + a, f.min() + c)
                        d.rectangle([x * 2 - 2, y * 2 - 3, x * 2 + 1, y * 2 + 2], fill=dice.choice(CARS))
        im = large.resize((width, tall), Image.BOX)

    rnd = random.Random(7)
    gap, big = cfg.get("trees", (19, 1))
    gap *= .88
    sprites = tree_sprites(13 * big, rnd, tone)
    rng = np.random.default_rng(7)
    stand, mix, clear = (patches(rng, cut.shape, int(m * ms)) for m in (190, 70, 120))
    h0, h1 = height(tr, tf).min(), height(tr, tf).max()
    low, high = cfg.get("evergreens", (.25, .75))        # share of evergreens at the base and at the top
    back = allf.max() + 60

    def spots():                                 # places for trees, far to near
        if layout:                               # evenly over the bent picture
            y, px = -5.0, gap * s
            while y < tall + 20:
                while props and props[0][0] > -y: props.pop(0)[1](im)
                x = rnd.random() * px
                while x < width:
                    a, c = x + rnd.uniform(-.4, .4) * px, y + rnd.uniform(-.45, .45) * px
                    i, j = min(tall - 1, max(0, int(c))), min(width - 1, max(0, int(a)))
                    x += px
                    if seen[i, j] == seen[i, j]: yield float(across[i, j]), float(seen[i, j]), a, c
                y += px * .9
            return
        f = f1 - 5
        while f > f0:
            while props and props[0][0] > f: props.pop(0)[1](im)
            r = r0 + rnd.random() * 20
            while r < r1:
                a, c = r + rnd.uniform(-8, 8), f + rnd.uniform(-9, 9)
                r += gap
                yield a, c, None, None
            f -= gap * 21 / 19

    rime = random.Random(5)
    if alpine is not None: clump = patches(np.random.default_rng(5), cut.shape, int(30 * ms)) * .6 + patches(np.random.default_rng(6), cut.shape, int(75 * ms)) * .4
    def scrub_tree(a, c, x, y):                  # a few short, squat trees white with frost, closer together than in the woods
        for _ in range(4):
            u, v = x + rime.uniform(-.7, .7) * gap * s, y + rime.uniform(-.7, .7) * gap * s
            row, col_ = min(tall - 1, max(0, int(v))), min(width - 1, max(0, int(u)))
            if seen[row, col_] != seen[row, col_]: continue
            i, j = int((seen[row, col_] - f0) * ms), int((across[row, col_] - r0) * ms)
            if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j] or gone[i, j]: continue
            if rime.random() > woods[i, j] * (1 + float(alpine[i, j]) * (min(1.5, max(.12, 3.4 * clump[i, j] - .75)) - 1)): continue
            tree, fx, fy = rime.choice(sprites["fir", rime.randrange(1, 4)]); e = float(alpine[i, j])
            k = (1 - .68 * e) * rime.uniform(.8, 1.2); w_ = k * (1 + .45 * e)
            tree = tree.resize((max(2, round(tree.width * w_)), max(2, round(tree.height * k))), Image.LANCZOS)
            white = Image.new("RGBA", tree.size, (214, 218, 226, 255)); white.putalpha(tree.getchannel("A"))
            tree = Image.blend(tree, white, e * e * rime.uniform(.12, .46))
            im.paste(tree, (round(u - fx * w_), round(v - fy * k)), tree)

    for a, c, x, y in spots():
        i, j = int((c - f0) * ms), int((a - r0) * ms)
        if alpine is not None and x is not None and 0 <= i < cut.shape[0] and 0 <= j < cut.shape[1] and alpine[i, j] > .25:
            scrub_tree(a, c, x, y); continue
        if not (0 <= i < cut.shape[0] and 0 <= j < cut.shape[1]) or cut[i, j]: continue
        if woods is not None and rnd.random() > woods[i, j] * (.45 if thin[i, j] else 1): continue
        elif woods is None and rnd.random() < (0 if scrubby[i, j] else .50 if rocky[i, j] else .72 if thin[i, j] else .45 if clear[i, j] < .10 else .06): continue
        if x is None: x, y = map(float, screen(a, c))
        sh = float(shade[min(int((c-f0)/step), H.shape[0]-1), min(int((a-r0)/step), H.shape[1]-1)])
        up_hill = min(1, max(0, (float(height(a, c)) - h0) / (h1 - h0)))
        z = stand[i, j] * .7 + mix[i, j] * .3 + rnd.uniform(-.16, .16)      # same kinds grow together
        if rnd.random() < (c - back) / 260: kind = "far"
        elif small[i, j] or up_hill > cfg.get("firs", 2) or mix[i, j] * .6 + rnd.random() * .4 < low + (high - low) * up_hill: kind = "fir"
        else: kind = "slim" if z < .52 else "olive" if z < .80 else "brown"
        n = min(3, max(0, int(sh * 2.6 + rnd.uniform(0, 1.4))))
        sprite, fx, fy = rnd.choice(sprites[kind, n])
        if small[i, j]:
            if rnd.random() < bare[min(tall - 1, max(0, round(y))), min(width - 1, max(0, round(x)))]: continue
            k = rnd.uniform(.45, .68); fx, fy = fx * k, fy * k
            sprite = sprite.resize((max(1, round(sprite.width * k)), max(1, round(sprite.height * k))), Image.LANCZOS)
            fx, fy = round(fx), round(fy)
        if not gone[i, j]: im.paste(sprite, (round(x) - fx, round(y) - fy), sprite)
    im.save(ROOT / "maps" / f"{mid}.webp", quality=84, method=6)

    # --- vectors
    def poly(la, lo):
        x, y = place(*finer(*ground(la, lo), 30))      # extra points so lines follow the terrain
        return [[round(float(a), 1), round(float(c), 1)] for a, c in zip(x, y)]

    fine = Laser(Dem(FINE))
    out = {"id": mid, "name": cfg["name"], "place": cfg["place"], "image": f"maps/{mid}.webp",
           "width": width, "height": tall,
           "extras": cfg.get("extras", "glades"),
           "trails": [{"name": t["name"], "level": t["level"], "glade": t["glade"],
                       "length": round(t["length"]),          # metres on the ground
                       **({"steep": steepness(t["parts"], fine)} if t["name"] else {}),       # for the steepest trails game
                       **({"slide": True} if t["slide"] else {}),
                       **({"estimated": True} if t["estimated"] else {}),
                       "parts": [{"area": bool(a), "pts": poly(la, lo),
                                  **({"level": lv} if cfg.get("mixed") and lv and lv != t["level"] else {})}
                                 for (a, la, lo), lv in zip(t["parts"], t["part_levels"])]}
                      for t in trails.values()],
           "lifts": [{"name": n, "pts": [[round(float(a), 1), round(float(c), 1)] for a, c in zip(*cable(*ground(la, lo), n))]
                      if layout else poly(la, lo)}
                     for n, kind, la, lo in lifts if kind != "magic_carpet"]}
    if fine.missing: print("no laser heights for some trails: their steepness comes from the elevation tiles")
    js = "(window.TRAIL_MAPS = window.TRAIL_MAPS || []).push(" + json.dumps(out, separators=(",", ":")) + ");\n"
    (ROOT / "maps" / f"{mid}.js").write_text(js, "utf8")
    named = [t for t in trails.values() if t["name"]]
    lost = {t["name"] or "(no name)" for t in out["trails"] for p in t["parts"] for x, y in p["pts"]
            if not (20 < x < width - 20 and 20 < y < tall - 20)}
    if lost: print("trails that run off the picture:", ", ".join(sorted(lost)))
    print(mid, width, tall, "named", len(named), "glades", sum(t["glade"] for t in named), "js", len(js))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "gore")
