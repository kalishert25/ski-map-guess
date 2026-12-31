"""The mountains, and how each one is built. Every setting is explained in
.claude/skills/add-mountain/references/settings.md.
"""


MOUNTAINS = {
    "gore": {
        "fast_lifts": {"Adirondack Express", "Hudson Chair", "Burnt Ridge Quad"},
        "village": True, "widths": True, "layout": True, "margin": 640, "foreground": 1900, "backdrop": 700,
        "name": "Gore Mountain",
        "place": "North Creek, New York",
        "bbox": (43.62, -74.08, 43.73, -73.94),   # south, west, north, east
        "bearing": 298, "view": (.616, .788),                       # compass direction you look, base to summit; as from 38 degrees up
        "crest": 120, "mend": True, "heights": 2, "tree_shift": (-2, -6.5),                                  # a lower hill behind would stand above the summit
        # OSM spellings to tidy; segments that end up with one name become one trail
        # soft painted greens with frost on the upper half and open glades, so the runs stand out more than the trees
        "trees": (8.5, 1.15), "evergreens": (.62, .62), "forest": (1, .90), "snow": .35, "bare": (.42, .62), "green": True, "front": 9, "glade": .16, "frost_ridge": (.25, 600),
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
        "trees": (9, 1.35), "evergreens": (.10, .45), "forest": (.91, .96), "snow": .2, "shift_woods": True,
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
        "village": True, "widths": True, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 2400,      # back to the true summit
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
        "bearing": 270, "view": (1.0, .8), "margin": 500, "foreground": 1900, "backdrop": 700, "heights": 2, "tree_shift": (-1, -7.5),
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
        "stops": {"Home Run", "Stowe Derby Trail"},              # a path to the Mountain Glen road; the way to the cross-country center, left out above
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
        "stops": {"Fall Line", "Highridge", "Edgemont/Whiffletree", "Trail Creek", 204609690},       # at the condos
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
        "begin": {1212604292: [(43.46790, -73.80999), (43.46814, -73.8100116)],      # Paul's Peril, from Ridge Run: OSM's line stops 20 m short
                  1212604284: [(43.47172, -73.81350), (43.47190, -73.81369)]},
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
        # trees up to the runs on the open face, which the measured widths take for part of them, and dense woods between the tram and Tuckerman's Chute
        "clumps": [[(44.92214, -72.52337), (44.92228, -72.52350), (44.92262, -72.52380), (44.92290, -72.52414), (44.92308, -72.52434),
                    (44.92352, -72.52477), (44.92385, -72.52503), (44.92415, -72.52535), (44.92434, -72.52567), (44.92447, -72.52563),
                    (44.92453, -72.52544), (44.92467, -72.52540), (44.92472, -72.52526), (44.92488, -72.52522), (44.92498, -72.52502),
                    (44.92519, -72.52489), (44.92526, -72.52471), (44.92540, -72.52458), (44.92523, -72.52431), (44.92398, -72.52386),
                    (44.92302, -72.52312), (44.92266, -72.52296), (44.92240, -72.52308)],
                   [(44.92455, -72.5266), (44.92470, -72.5262), (44.92480, -72.52595), (44.92500, -72.52565), (44.92525, -72.5253),
                    (44.92548, -72.5250), (44.92560, -72.5262), (44.92555, -72.52665), (44.92530, -72.52683), (44.92505, -72.52695),
                    (44.92480, -72.52705), (44.92465, -72.5270)]],
        "firs": .86, "trees": (9, 1.2), "evergreens": (.40, .75), "forest": (.92, .87),
        "relief": True, "rocky": -4, "dusted": .85, "buried": 1.05,
        # forest everywhere, but on the face by the tram: short trees, scattered and half buried at the top, thicker lower down (from photos)
        "woods_fix": [(.94, [(44.90, -72.57), (44.97, -72.57), (44.97, -72.46), (44.90, -72.46)]),
                      (.9, [(44.92199, -72.52371), (44.92213, -72.52385), (44.92246, -72.52416), (44.92274, -72.52450), (44.92293, -72.52469),
                            (44.92336, -72.52514), (44.92369, -72.52539), (44.92399, -72.52571), (44.92418, -72.52603), (44.92455, -72.52590),
                            (44.92473, -72.52571), (44.92556, -72.52494), (44.92570, -72.52447), (44.92497, -72.52411), (44.92416, -72.52371),
                            (44.92335, -72.52308), (44.92266, -72.52273), (44.92215, -72.52289)]),
                      (.28, [(44.92503, -72.52546), (44.92535, -72.52515), (44.92485, -72.52466), (44.92457, -72.52446), (44.92421, -72.52423),
                            (44.92384, -72.52399), (44.92346, -72.52367), (44.92306, -72.52336), (44.92270, -72.52300), (44.92219, -72.52283),
                            (44.92195, -72.52318), (44.92251, -72.52321), (44.92283, -72.52359), (44.92316, -72.52395), (44.92358, -72.52418),
                            (44.92393, -72.52443), (44.92426, -72.52472), (44.92456, -72.52491)]),
                      (.2, [(44.92199, -72.52371), (44.92213, -72.52385), (44.92246, -72.52416), (44.92274, -72.52450), (44.92293, -72.52469),
                            (44.92336, -72.52514), (44.92369, -72.52539), (44.92399, -72.52571), (44.92418, -72.52603), (44.92455, -72.52590),
                            (44.92473, -72.52571), (44.92503, -72.52546), (44.92456, -72.52491), (44.92426, -72.52472), (44.92393, -72.52443),
                            (44.92358, -72.52418), (44.92316, -72.52395), (44.92283, -72.52359), (44.92251, -72.52321), (44.92195, -72.52318)])],
        "alpine": [(44.92199, -72.52371), (44.92213, -72.52385), (44.92246, -72.52416), (44.92274, -72.52450), (44.92293, -72.52469),
                   (44.92336, -72.52514), (44.92369, -72.52539), (44.92399, -72.52571), (44.92418, -72.52603), (44.92455, -72.52590),
                   (44.92473, -72.52571), (44.92556, -72.52494), (44.92570, -72.52447), (44.92497, -72.52411), (44.92416, -72.52371),
                   (44.92335, -72.52308), (44.92266, -72.52273), (44.92215, -72.52289)],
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
        "bearing": 310,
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
        # the bald back of the summit, where the data takes a shaded cliff for trees
        "woods_fix": [(0, [(43.5930, -110.8760), (43.5972, -110.8700), (43.6000, -110.8688), (43.6010, -110.8640), (43.6035, -110.8600),
                           (43.6090, -110.8640), (43.6090, -110.9000), (43.5900, -110.9000)])],
        "skip_roads": {39055279, 39055710, 39057741, 39057760, 39057824, 39057852, 39057969, 39058445,
                       39059291, 39059979, 39059991, 39060407, 39060456, 39061466, 39061915, 318672202,
                       318672203, 318672207, 318672208, 318672209, 388159150, 388159151, 1272902958},      # work roads up the mountain
        "fast_lifts": {"Apres Vous High Speed Quad", "Teewinot High Speed Quad", "Casper Bowl High Speed Quad", "Sublette Quad Chair",
                       "Thunder Quad Chair", "Teton Lift"},
        "trees": (9, 1.05), "evergreens": (.62, 1), "forest": (.92, .9),
        "relief": True, "rocky": 5, "crest": 350, "village": True, "widths": True, "heights": 2, "layout": True, "margin": 600, "foreground": 1900, "backdrop": 1500,
    },
    "silverton": {
        "name": "Silverton Mountain",
        "place": "Silverton, Colorado",
        "bbox": (37.853, -107.690, 37.899, -107.633),
        "bearing": 172,                             # along the ridge, so the runs down both sides of it show
        # checked against the photo maps on the resort's site, which rate nothing: it's all advanced and expert
        "rename": {"Spiltski": "Splitski", "The grande": "The Grande", "ski trail to base": "", "Ski to base": ""},
        "ways": {198246802: "The Chairlift", 391091449: "1/4 Track",    # OSM has two called 1/2 Track; this is the one beside Splitski
                 391115642: "Pope Face"},                          # carries on where Pope Face stops
        "skip_ways": {391115645},                   # the outline of The Lake, a flat basin and not a run
        "split": {391032260: (37.8811, -107.6508, "Sugarhill"),           # where the Cabin bowl narrows to a gully
                  391032263: (37.87815, -107.64905, "Waterfall Ramp")},   # at the cliff band
        "extend": {391032245: [(37.885842, -107.664075)]},        # Dolores, on to the way back to base
        "stops": {"String", "Rope", "1/2 Track", "1/4 Track"},     # their tops: you come in through the trees
        "glades": {"Larry", "Moe", "Curly", "Joey", "100 Acre Woods", "Twig Snapper", "Concussion Woods", "Super Snapper", "Ultimate Snapper"},
        # the first four are OSM's own lines, which the download leaves out because of how they're tagged. The rest aren't in OSM:
        # estimates, down the fall line from where the resort's photos point
        "add": [("Billboard #2", "expert", [(37.86825, -107.65471), (37.86872, -107.65523), (37.86908, -107.65548), (37.86932, -107.65606),
                                            (37.86966, -107.65671), (37.86993, -107.65712), (37.87008, -107.65772), (37.87036, -107.65808)]),
                ("String", "expert", [(37.88585, -107.6542), (37.8865, -107.65463), (37.88778, -107.65484), (37.88837, -107.65512), (37.88899, -107.65541)]),
                ("Rope Dee Dope #4", "expert", [(37.86949, -107.65448), (37.86952, -107.65413), (37.8696, -107.65386), (37.86988, -107.65317),
                                                (37.87004, -107.65287), (37.87036, -107.65237)]),
                ("Rope Dee Dope #3", "expert", [(37.8703, -107.65456), (37.87028, -107.65413), (37.87026, -107.6539), (37.87034, -107.65344),
                                                (37.87047, -107.65285), (37.8706, -107.65236)]),
                ("The Next Frontier", "expert", [(37.85900, -107.65042), (37.85973, -107.65080), (37.86037, -107.65107),
                                                 (37.86102, -107.65127), (37.86145, -107.65192), (37.86160, -107.65274)]),
                ("Vodka Shots", "expert", [(37.87485, -107.64940), (37.87497, -107.64890), (37.87507, -107.64845),
                                           (37.87512, -107.64795)]),
                ("Chaser Face", "expert", [(37.87505, -107.64765), (37.87522, -107.64729), (37.87545, -107.64660),
                                           (37.87580, -107.64590), (37.87640, -107.64510)]),
                ("Larry", "expert", [(37.88275, -107.65110), (37.88300, -107.65000), (37.88330, -107.64910),
                                     (37.88360, -107.64859), (37.88410, -107.64800), (37.88450, -107.64755)]),
                ("Moe", "expert", [(37.88300, -107.65185), (37.88355, -107.65085), (37.88409, -107.64964),
                                   (37.88470, -107.64870), (37.88525, -107.64800)]),
                ("Curly", "expert", [(37.88350, -107.65215), (37.88415, -107.65130), (37.88471, -107.65046),
                                     (37.88540, -107.64960), (37.88620, -107.64890)]),
                ("Joey", "expert", [(37.88430, -107.65200), (37.88500, -107.65120), (37.88543, -107.65070),
                                    (37.88600, -107.65000), (37.88670, -107.64920)]),
                ("100 Acre Woods", "expert", [(37.88440, -107.65430), (37.88490, -107.65370), (37.88550, -107.65325),
                                              (37.88620, -107.65300), (37.88720, -107.65230), (37.88810, -107.65130)]),
                ("Twig Snapper", "expert", [(37.87915, -107.66080), (37.87895, -107.66250), (37.87860, -107.66390),
                                            (37.87835, -107.66500), (37.87860, -107.66610), (37.87910, -107.66730),
                                            (37.87965, -107.66860)]),
                ("Concussion Woods", "expert", [(37.87455, -107.66130), (37.87460, -107.66230), (37.87475, -107.66330),
                                                (37.87530, -107.66410), (37.87610, -107.66495)]),
                ("Super Snapper", "expert", [(37.87410, -107.66200), (37.87405, -107.66380), (37.87400, -107.66549),
                                             (37.87390, -107.66680)]),
                ("Ultimate Snapper", "expert", [(37.86820, -107.66460), (37.86790, -107.66680), (37.86843, -107.66822),
                                                (37.86930, -107.66960), (37.86970, -107.67130)])],
        "lift_turns": {"The Chairlift": [(37.87896, -107.65714), (37.87840, -107.65621)]},     # the two ends of the flat shoulder
        "levels": dict.fromkeys(["The Grande", "Gnar Couloir", "Fat Guy", "Hell's Gate", "The Maze"], "expert"),
        "trees": (9, 1.05), "evergreens": (.8, 1), "forest": (.92, .9),
        "relief": True, "widths": True, "heights": 2, "village": True,
    },
    "magic": {
        "name": "Magic Mountain",
        "place": "Londonderry, Vermont",
        "bbox": (43.180, -72.795, 43.212, -72.750),
        "bearing": 145,                             # between the lifts' own direction and the resort map's, which shows both sides
        # checked against the resort's 2026 map
        "rename": {"Slide Of Hans": "Slide of Hans", "Show Off": "Show-Off", "Lower Red Line": "Lower Redline",
                   "Terrain Park Tow": "Handle Tow"},
        "ways": {
            231018834: "Wand",                      # its first turn, off Upper Magic Carpet
            231035739: "Rabbit Run",
            233075039: "Mystery",                   # where it leaves the Wand on the resort's map, across from Trick
            231035431: "Bailout", 231027417: "Bailout",      # the resort's map carries it on across Black Line and Red Line to the Wand
        },
        "split": {
            231011093: (43.19298, -72.75844, "Betwixt", "White Out"),
            231019953: (43.19996, -72.76384, "Phoenix", "Thorner's Corner"),
            231029074: (43.18912, -72.76547, "Upper Wizard", "Upper Wizard"),            # black from its last bend
            231031018: (43.19711, -72.76811, "Lower Magician", "Heart of Magician"),     # at the link from the Wand
            233527284: (43.19837, -72.75871, "Wand", ""),    # before that it's a cut-through from Up Your Sleeve
        },
        "add": [("Abracadabra", "easy", [(43.19997, -72.77035), (43.20030, -72.77090), (43.20063, -72.77146), (43.20095, -72.77201)]),
                ("Wand", "easy", [(43.19769, -72.76748), (43.19750, -72.76760), (43.19733, -72.76774), (43.19722, -72.76794),
                                  (43.19711, -72.76811)])],      # the link to Lower Magician: a gap in the tree heights
        "mixed": True,
        "way_levels": {
            231011093: ("mid", "easy"), 231026906: "mid", 231029074: ("mid", "hard"), 231019102: "expert",
            231031018: ("hard", "easy"), 231032916: "hard", 231033494: "hard", 231037222: "easy", 231027417: "mid",
        },
        "skip_ways": {233126116},                   # the old tubing tow: the resort lists one handle tow, 600 feet long, and this isn't it
        "glades": set(),
        "skip_roads": {233199748},                  # a work road over the summit
        # the open base between the Red Chair and the Black Line Quad
        "clear": [[(43.20190, -72.77140), (43.20135, -72.77130), (43.20100, -72.77170), (43.20090, -72.77220), (43.20110, -72.77270),
                   (43.20140, -72.77235), (43.20190, -72.77215), (43.20210, -72.77190)]],
        "trees": (10, 1.25), "evergreens": (.25, .55), "forest": (.95, .93), "snow": .35,
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "creek": {
        "name": "Mountain Creek",
        "place": "Vernon, New Jersey",
        "bbox": (41.150, -74.560, 41.208, -74.485),
        "bearing": 146, "parks": True,
        # checked against the resort's map
        "rename": {"GrandPrix": "Grand Prix", "Sliver Fox": "Silver Fox", "Tail Spin": "Tailspin", "Bakers Field": "Bakersfield",
                   "Flying Fox": "Buddy's Way", "Bear Paw": "Al's Alley", "Bird's Eye": "Wacky Way", "The Cabriolet": "Cabriolet"},
        "split": {
            80572317: (41.16937, -74.52651, "Lift Line", "Drivet's Drop"),      # OSM's Cliff Run, at the end of Lark
            206006369: (41.17626, -74.53154, "Arena", "Halley's Comet"),        # OSM's Bear Claw, where Kamikaze comes in
            206006378: (41.18772, -74.50300, "Cab Ride", "Lower Horizon"),      # by the top of the Sugar Quad
        },
        # Race Trail and Big Bear share one wide slope, where OSM has a single line down the middle
        "begin": {80572313: [(41.16965, -74.53072), (41.17050, -74.53050), (41.17120, -74.53030), (41.17190, -74.53018), (41.17247, -74.53017)]},
        "add": [("Race Trail", "advanced", [(41.16980, -74.53022), (41.17050, -74.53000), (41.17120, -74.52970), (41.17190, -74.52950),
                                            (41.17223, -74.52938)]),
                ("Progression Park", "freeride", [(41.18780, -74.50212), (41.18870, -74.50245), (41.18930, -74.50270), (41.18985, -74.50320),
                                                  (41.19030, -74.50370)])],
        "mixed": True,
        "way_levels": {
            80567665: "mid", 80567720: "mid", 206006371: "mid", 206006372: "mid",
            206006369: ("mid", "park"), 80572317: ("park", "park"), 80572318: "park",
            80567664: "park", 80572295: "park", 80572296: "park", 80572300: "park", 80572316: "park", 206006368: "park",
            206006373: "park", 206006374: "park", 206006377: "park", 206006382: "park", 206006383: "park",
        },
        "skip_ways": {
            80572427, 80572466,                     # Lions Den and its tow, no longer on the resort's map
            231662396, 231662420, 231662421, 1199291423, 1199291408,            # zip lines, and the tubing carpet
            # outlines of trails that OSM also has as lines
            1252208334, 1252208335, 1252208336, 1252208337, 1252208338, 1252208339, 1252208340, 1252208341,
            1252208342, 1252208343, 1252211801, 1252211802, 1252211803, 1252211804, 1252698245, 1252698246,
            1252698247, 1252698248, 1252698249, 1252698250, 1252698251, 1252698252, 1252698253, 1252698254,
            1252698255, 1253114955, 1253114956, 1253114957, 1253114958, 1253114959, 1253114960, 1253114961,
            1253114962, 1253114963, 1253114964, 1253114965, 1253114966, 1253121886, 1253121888, 1253121889,
            1253121890, 1253121891, 1253121893, 1253121894, 1253121895, 1253121896, 1253121897, 1253121898,
            1253121899,
        },
        "glades": set(),
        # open snow, from OSM's outlines, and the field at the bottom of the Vernon Triple
        "clear": [[(41.19144, -74.50707), (41.19136, -74.50609), (41.19131, -74.50595), (41.19119, -74.50573), (41.19111, -74.50569), (41.19105, -74.50565),
                   (41.19088, -74.50659), (41.19128, -74.50706)],
                  [(41.19083, -74.50578), (41.19086, -74.50575), (41.19090, -74.50566), (41.19105, -74.50565), (41.19088, -74.50659), (41.19082, -74.50691),
                   (41.19071, -74.50684), (41.19075, -74.50672), (41.19064, -74.50647), (41.19060, -74.50625), (41.19065, -74.50626), (41.19068, -74.50609),
                   (41.19075, -74.50612), (41.19078, -74.50603)],
                  [(41.19046, -74.50329), (41.19066, -74.50379), (41.19073, -74.50402), (41.19068, -74.50480), (41.19046, -74.50486), (41.19042, -74.50492),
                   (41.19045, -74.50572), (41.18970, -74.50560), (41.18990, -74.50506), (41.18988, -74.50497), (41.18976, -74.50492), (41.18968, -74.50437),
                   (41.18970, -74.50426), (41.19033, -74.50466), (41.19039, -74.50402), (41.19056, -74.50416), (41.19061, -74.50411), (41.19063, -74.50399),
                   (41.19054, -74.50393), (41.19045, -74.50390), (41.19040, -74.50387)],
                  [(41.17728, -74.53146), (41.17728, -74.53152), (41.17752, -74.53159), (41.17755, -74.53167), (41.17771, -74.53182), (41.17811, -74.53216),
                   (41.17840, -74.53137), (41.17845, -74.53111), (41.17854, -74.53091), (41.17863, -74.53054), (41.17863, -74.53044), (41.17858, -74.52986),
                   (41.17825, -74.52962), (41.17802, -74.53009), (41.17804, -74.53019), (41.17801, -74.53031), (41.17810, -74.53069), (41.17827, -74.53079),
                   (41.17821, -74.53124), (41.17812, -74.53124), (41.17794, -74.53123), (41.17779, -74.53120), (41.17760, -74.53118), (41.17752, -74.53099),
                   (41.17747, -74.53101), (41.17735, -74.53098)],
                  [(41.18029, -74.50396), (41.18013, -74.50378), (41.18015, -74.50339), (41.18030, -74.50288), (41.18044, -74.50268), (41.18053, -74.50270),
                   (41.18082, -74.50264), (41.18079, -74.50276), (41.18089, -74.50280), (41.18089, -74.50295), (41.18098, -74.50307), (41.18079, -74.50319),
                   (41.18068, -74.50325), (41.18071, -74.50338), (41.18085, -74.50347), (41.18106, -74.50384), (41.18104, -74.50390), (41.18077, -74.50411),
                   (41.18071, -74.50416)],
                  [(41.17613, -74.51028), (41.17620, -74.51070), (41.17631, -74.51083), (41.17635, -74.51085), (41.17642, -74.51067), (41.17667, -74.51092),
                   (41.17670, -74.51109), (41.17666, -74.51051), (41.17656, -74.51027)],
                  [(41.16471, -74.52435), (41.16408, -74.52403), (41.16397, -74.52358), (41.16418, -74.52325), (41.16429, -74.52308), (41.16423, -74.52295),
                   (41.16404, -74.52292), (41.16395, -74.52276), (41.16426, -74.52228), (41.16467, -74.52278), (41.16486, -74.52328), (41.16477, -74.52339),
                   (41.16475, -74.52346), (41.16479, -74.52349), (41.16490, -74.52344), (41.16506, -74.52348), (41.16509, -74.52346), (41.16510, -74.52342),
                   (41.16520, -74.52350), (41.16485, -74.52396)],
                  [(41.16940, -74.53129), (41.16923, -74.53089), (41.16915, -74.53064), (41.16958, -74.53013), (41.16995, -74.53094)],
                  [(41.19095, -74.51120), (41.19080, -74.51300), (41.18930, -74.51340), (41.18890, -74.51130), (41.19000, -74.51090)]],
        "cuts": [(16, [(41.16785, -74.52300), (41.16760, -74.52400), (41.16750, -74.52500)])],       # from Canyon across to Jumpin' Jack
        "trees": (10, 1.25), "evergreens": (.1, .3), "forest": (.95, .93), "snow": .35,
        "fast_lifts": {"South Peak Express", "Bear Peak Express"},   # Doppelmayr detachables from 1998, by Lift Blog
        "village": (41.150, -74.560, 41.208, -74.495),      # leaves out houses behind Vernon Peak, which showed over the ridge
        "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "loveland": {
        "name": "Loveland Ski Area",
        "place": "Georgetown, Colorado",
        "bbox": (39.655, -105.930, 39.710, -105.860),
        "bearing": 215,                             # between the Basin's lifts and the Valley's, which climb the opposite way
        # checked against the resort's map, and its trail report for ratings the map leaves unclear
        "rename": {"Awesome Ungroomed": "", "Bennett's Bowl Ungroomed": "Bennett's Bowl", "Fire Bowl Ungroomed": "Fire Bowl",
                   "Dueces Wild Ungroomed": "Deuces Wild", "Fire Cut": "Firecut", "Fail Safe Catwalk": "Fail Safe",
                   "In The Mood": "In the Mood"},
        "ways": {624146740: "North Chute"},         # the one that crosses Zippity Split
        "split": {
            208425175: (39.67374, -105.89845, "Richard's Run", "Upper Richard's"),       # at Mambo
            377703479: (39.67090, -105.90447, "Blackjack", "South Blackjack"),            # where North Blackjack comes in
            624146746: (39.67520, -105.90997, "Lower Creek Trail", "Creek Trail"),       # at the bottom of Lift 9
        },
        # down the fall line from the knob at gate 1 South, between Jelly Roll and Primer Bowl
        "add": [("Castle Rock", "advanced", [(39.67095, -105.92245), (39.67112, -105.92170), (39.67142, -105.92095), (39.67180, -105.92020),
                                             (39.67215, -105.91960), (39.67244, -105.91924)])],
        "levels": {"Deuces Wild": "easy", "Primer Bowl": "hard", "Marmot": "expert", "Super Nova": "expert",
                   "Royal Flush": "park", "Straight Flush": "park"},
        "skip_ways": {
            1565063675, 1216224217, 1467918862,     # hiking and snowcat routes along the Divide
            208425183, 624124500,                   # outlines of glades that OSM also has as lines
        },
        "glades": {"Cat Walk Trees", "Cat's Nix Trees", "Fail Safe Trees"},
        "fast_lifts": {"Chet's Dream"},             # the only one, by the resort's site and Lift Blog
        "trees": (9, 1.05), "evergreens": (1, 1), "forest": (.92, .9),
        "relief": True, "crest": 350, "village": True, "widths": True, "heights": 2, "layout": True, "margin": 830, "foreground": 1900, "backdrop": 1500,
    },
    "alta": {
        "name": "Alta Ski Area",
        "place": "Alta, Utah",
        "bbox": (40.555, -111.665, 40.605, -111.590),
        "bearing": 170,
        # checked against the resort's 2026-27 map
        "rename": {
            "180° Bend": "180 Bend", "Patsy Marley": "Patsey Marley", "Rock 'n Roll": "Rock 'N Roll", "No name": "No Name",
            "Nina's Curve": "Nina's", "Blackjack Snowbird Return": "Blackjack/Snowbird Return", "East Baldy Traverse": "EBT to Collins",
            "Cecret Cutoff": "Supreme Access", "Alta Lodge Tow": "Lodge Tow", "High Traverse (Upper Level)": "High Traverse", "Main Chute": "Baldy Chutes", "Little Chute": "Baldy Chutes",
            # not on the resort's map
            "Ballroom Traverse": "", "Catherine's Area Traverse": "", "Erosion Gullies": "", "Hourglass Chute": "", "Keyhole Gulch": "",
            "Thirds": "", "Waldron's Way": "",
        },
        "ways": {1336684449: "Upper Sleepy Hollow"},        # OSM has it and No. 9 Express the other way round: No. 9 is the one that turns down
        "split": {
            564199058: (40.57109, -111.60293, "Rock 'N Roll", "Upper Big Dipper"),       # from the lift to where the two part
            564199057: (40.57016, -111.60597, "Big Dipper", "Upper Big Dipper"),
            564199044: (40.57242, -111.60759, "Sleepy Hollow", "No. 9 Express"),         # where Challenger comes in
            564199035: (40.57508, -111.62481, "Chartreuse", "Extrovert"),                # the top is Extrovert's, which then crosses under the lift
            776839674: (40.58051, -111.63454, "", "Jake's"),                             # the rest cuts across West Rustler
        },
        "extend": {1304917769: [(40.58391, -111.61525)]},                                # Crooked Mile's hairpin
        "begin": {564198999: [(40.58272, -111.63335), (40.58352, -111.63408)]},          # Lone Pine leaves Stone Crusher
        # only names on the resort's map, or short of a line in OSM: estimates, by the lie of the ground
        "add": [("Fred's Slot", "advanced", [(40.57298, -111.63335), (40.57420, -111.63400), (40.57550, -111.63470), (40.57680, -111.63540),
                                             (40.57740, -111.63570)]),
                ("High Race Course", "advanced", [(40.57460, -111.63060), (40.57478, -111.63078), (40.57487, -111.63105), (40.57492, -111.63136)]),
                ("High Sunspot", "advanced", [(40.57655, -111.63020), (40.57660, -111.63050), (40.57672, -111.63085), (40.57687, -111.63115)]),
                ("Baldy Shoulder", "advanced", [(40.57301, -111.64066), (40.57336, -111.64029), (40.57371, -111.63993), (40.57412, -111.63970),
                                                (40.57457, -111.63972), (40.57501, -111.63977)]),
                ("Christmas Tree", "advanced", [(40.58212, -111.63235), (40.58228, -111.63340), (40.58250, -111.63430), (40.58285, -111.63530),
                                                (40.58327, -111.63628)]),
                # open bowls, which OSM outlines and the resort's map only names: the natural way down the middle of each outline
                ("Ballroom", "intermediate", [(40.57049, -111.63408), (40.57100, -111.63442), (40.57151, -111.63478), (40.57203, -111.63509)]),
                ("Glory Hole", "advanced", [(40.57190, -111.62844), (40.57221, -111.62780), (40.57256, -111.62720), (40.57300, -111.62672)]),
                ("Castle Apron", "advanced", [(40.56627, -111.61491), (40.56689, -111.61513), (40.56753, -111.61521), (40.56816, -111.61503),
                                              (40.56879, -111.61485), (40.56944, -111.61491), (40.57007, -111.61508)]),
                ("Devil's Castle", "advanced", [(40.56674, -111.62373), (40.56711, -111.62329),
                                                (40.56754, -111.62294), (40.56799, -111.62265), (40.56853, -111.62238)]),
                ("East Baldy", "advanced", [(40.56819, -111.63486), (40.56842, -111.63416), (40.56857, -111.63343), (40.56871, -111.63260)]),
                ("East Castle", "advanced", [(40.56543, -111.60922), (40.56595, -111.60857), (40.56651, -111.60797), (40.56712, -111.60750),
                                             (40.56783, -111.60743), (40.56853, -111.60764), (40.56922, -111.60791)]),
                ("East Greeley", "advanced", [(40.57651, -111.62959), (40.57689, -111.62868), (40.57732, -111.62781),
                                              (40.57780, -111.62698), (40.57840, -111.62630), (40.57877, -111.62561)]),
                ("Greeley Bowl", "advanced", [(40.58214, -111.63215), (40.58221, -111.63083), (40.58230, -111.62951), (40.58253, -111.62823)]),
                ("Greeley Hill", "advanced", [(40.58439, -111.63002), (40.58456, -111.62853), (40.58477, -111.62705), (40.58522, -111.62565)]),
                ("High Greeley", "advanced", [(40.57955, -111.63180), (40.57994, -111.63128), (40.58038, -111.63079),
                                              (40.58107, -111.63011)]),
                ("Spiney Chutes Area", "advanced", [(40.57663, -111.60484), (40.57654, -111.60577), (40.57635, -111.60669), (40.57614, -111.60749)]),
                ("Yellow Trail", "advanced", [(40.57377, -111.63064), (40.57364, -111.62953), (40.57388, -111.62844), (40.57390, -111.62732)])],
        "levels": {**dict.fromkeys(["Gunsight", "High Main Street", "Baldy Chutes", "No. 9 Express", "Upper Sleepy Hollow"], "hard")},   # the map has no double blacks
        "skip_ways": {
            1317044106, 1303379804,                 # links to Snowbird
            1593716580,                             # an area that isn't on the resort's map
            770892103, 770892105, 564162179, 776839654, 776839655, 770892104, 776839650, 776839658, 776839660, 776839661, 776839659,
            1593557153, 776839657,                  # outlines of the bowls, drawn as lines above
            776839632, 1335849267, 1335849274, 1335849275, 1335849276, 1336684445, 1336684447, 1336684451,     # unrated paths and roads
            # Snowbird, Solitude and Brighton, which all touch Alta
            10124737, 10125080, 10125436, 10126153, 31845480, 31845481, 31845482, 31845483, 31845484, 31845485, 137670515,
            137691201, 261410171, 261414377, 261414380, 261414381, 261414384, 261414385, 261414386, 261414387, 261414391,
            261414392, 261414396, 261414397, 261416596, 265142715, 265142717, 265142718, 265142720, 265142721, 265142722,
            265142723, 265142724, 265142726, 265142727, 265142728, 265142730, 265142732, 265142735, 265142736, 265142738,
            266494883, 266494884, 266494886, 266494888, 295816647, 304012027, 328646250, 328647083, 400353161, 422678579,
            422678580, 422678584, 422679154, 422679158, 422679160, 445128732, 518596513, 557341956, 557341963, 557341966,
            557341967, 557341968, 557341969, 557341970, 557341971, 557341972, 557341973, 557341974, 557341975, 557341976,
            557341977, 557341979, 557341981, 557341983, 557341986, 557341988, 557341991, 557341994, 557341999, 557342004,
            557342006, 557342007, 557342008, 557342011, 557342013, 557342014, 557342015, 557342017, 557342018, 557342019,
            557342020, 557342021, 557342022, 557342024, 557342025, 557342026, 557342027, 557342028, 557342029, 557342030,
            557342032, 557342037, 557342039, 557342044, 557342047, 557342049, 557342052, 557342056, 557342058, 557342061,
            557342064, 557342072, 557342075, 557342084, 557342091, 557342094, 557342097, 557342100, 564160429, 618352217,
            618355795, 618355989, 618356428, 618358881, 618358883, 618365029, 618365030, 618365031, 618365032, 618391941,
            618578232, 618578796, 618584850, 618584851, 618584852, 618584855, 618584856, 776844932, 776844933, 776844934,
            776844935, 776844936, 776844937, 776844938, 776844939, 776844941, 776844942, 776844943, 776844944, 776844945,
            776844946, 776844947, 776844948, 776844949, 776844950, 776844958, 776844960, 776844961, 776844962, 776844963,
            776844964, 776844965, 776844966, 776844967, 776844968, 846892617, 914396271, 914396272, 967124132, 967124133,
            967124134, 967124135, 967124136, 976137517, 977024758, 977024759, 978281029, 978281030, 978281032, 978281033,
            978281034, 990969459, 990969460, 994105784, 994105785, 994105786, 994105787, 994105788, 994105789, 994105790,
            994105791, 994105793, 994105794, 994105796, 1024649983, 1024651016, 1037247311, 1037247312, 1037396994,
            1037396996, 1037396997, 1037396998, 1039145188, 1039145190, 1039145191, 1039145194, 1086295672, 1091698459,
            1091698460, 1096815990, 1125771402, 1125771403, 1125771404, 1213734247, 1303379803, 1304551685, 1305299819,
            1305299850, 1305308266, 1305308275, 1305308276, 1305308277, 1305308310, 1305308311, 1305318972, 1305318973,
            1305318974, 1305318976, 1305318977, 1305318994, 1305318995, 1305318996, 1305323423, 1306006500, 1306467016,
            1306467017, 1306467021, 1306467044, 1306467045, 1306467046, 1306467047, 1335849278, 1335849279, 1335849280,
            1335849281, 1336352542, 1382646253, 1384709506, 1465441869, 1465441870, 1465441871, 1465441872, 1465441873,
            1465441874, 1546418560, 1558377789, 1566310673, 1566311364, 1566311365, 1566311366, 1566311367, 1566311368,
            1566312920, 1566312921, 1566312922, 1566312923, 1591795257,
        },
        "glades": set(),
        "skip_roads": {10133310, 10142601, 1176311930, 1076253642, 994112950, 1176311931, 295761391, 1176311928, 994825966, 604072081,
                       604078720, 1076253643, 608211818, 1176012643, 10133311, 834191518, 10133566,       # summer roads in Albion Basin, under snow
                       10140584, 256044498, 256044499, 10124977, 10124978, 774950937, 1420298038},                                                # the bypass and side roads at Snowbird
        "fast_lifts": {"Collins", "Sugarloaf", "Supreme", "Sunnyside"},          # by Lift Blog
        "trees": (9, 1.05), "evergreens": (.75, 1), "forest": (.92, .9),
        "relief": True, "stone": ((46, 38, 36), (172, 146, 120)),       # brown, as in the Street View photos
        "crest": 350, "heights": 2, "village": (40.566, -111.6506, 40.600, -111.598), "widths": True, "camera": True, "margin": 700,
        # the far side of the canyon rises toward the viewer and would hide the road and lodges
        "near_side": (.3, [(40.5833, -111.6568), (40.5854, -111.6538), (40.5875, -111.6517), (40.5881, -111.6495), (40.5889, -111.6472),
                           (40.5890, -111.6451), (40.5893, -111.6417), (40.5896, -111.6404), (40.5904, -111.6360), (40.5917, -111.6319),
                           (40.5921, -111.6283), (40.5930, -111.6246)]),
        "foreground": 1900, "backdrop": 1500,
        "stops": {"Blackjack/Snowbird Return"},                     # at the condos on Blackjack Road
    },
    "butternut": {
        "name": "Ski Butternut",
        "place": "Great Barrington, Massachusetts",
        "bbox": (42.163, -73.338, 42.193, -73.300),
        "bearing": 170,
        # checked against the resort's 2025 map
        "rename": {"Nut Hatch": "Nuthatch", "Paddy Wagon": "Paddy's"},
        "extend": {143792513: [(42.17446, -73.32078)]},      # Pied Piper runs on to Crosstown
        # on the resort's map but not in OSM: an estimate, between Cruiser and its lift
        "add": [("Cruiser Progression Park", "freeride", [(42.18105, -73.31540), (42.18170, -73.31610), (42.18230, -73.31675), (42.18285, -73.31730)])],
        "skip_ways": set(),
        "glades": set(),
        # the open base, from Cruiser to Jane's Quad
        "clear": [[(42.1830, -73.3176), (42.1825, -73.3190), (42.1821, -73.3200), (42.1821, -73.3207), (42.1821, -73.3220), (42.1822, -73.3230),
                   (42.1831, -73.3230), (42.1829, -73.3218), (42.1830, -73.3207), (42.1832, -73.3198), (42.1834, -73.3190), (42.1836, -73.3178)]],
        # colored like the resort's painted map: rust, mauve and frost going up, and its solid stands of evergreens
        "trees": (7.5, 1.4), "evergreens": (.34, .1), "forest": (1, .84), "painted": (.34, .58), "strokes": True,
        "pines": [[(42.1747, -73.3208), (42.1743, -73.3212), (42.1758, -73.3219), (42.1775, -73.3225), (42.1785, -73.3222), (42.1785, -73.3214),
                   (42.1766, -73.3210), (42.1756, -73.3208)],                                                            # Twist to Fiddler
                  [(42.1795, -73.3228), (42.1812, -73.3228), (42.1822, -73.3222), (42.1820, -73.3219), (42.1812, -73.3221), (42.1800, -73.3224)],
                  [(42.1800, -73.3231), (42.1806, -73.3238), (42.1816, -73.3233), (42.1819, -73.3229), (42.1812, -73.3229)],
                  [(42.1813, -73.3242), (42.1822, -73.3240), (42.1826, -73.3231), (42.1822, -73.3230), (42.1817, -73.3235)],     # around the foot of Downspout
                  [(42.1795, -73.3147), (42.1800, -73.3163), (42.1805, -73.3180), (42.1827, -73.3191), (42.1829, -73.3185), (42.1832, -73.3180),
                   (42.1812, -73.3158)],                                                                                 # Cruiser Quad to Hob Nob
                  [(42.1810, -73.3143), (42.1816, -73.3152), (42.1828, -73.3162), (42.1832, -73.3150), (42.1822, -73.3135)]],
        # the photo behind the tree heights lies about 7 m too far northeast here: runs, lifts, roads and buildings all agree
        "tree_shift": (5.5, 5), "front": 11,
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700,
    },
    "okemo": {
        "name": "Okemo Mountain",
        "place": "Ludlow, Vermont",
        "bbox": (43.379, -72.764, 43.436, -72.703),
        "bearing": 280,
        # checked against the resort's 2025-26 map
        "rename": {
            "Catnap": "Cat Nap",
            "Hot Dog Hill": "Hotdog Hill",
            "Rimrock": "Rim Rock",
            "Route 103": "Rt. 103",
            "Side Kick": "Sidekick",
            "Side Out": "Sideout",
            "Snow Trak": "Snow Track",
            "Sun Dog": "Sundog",
            "Upper Tomahawk": "Tomahawk",
            "Lower Tomahawk": "Tomahawk",          # the terrain park below Express Lane
            "South Ridge Quad A": "A Quad",
            "South Ridge Quad B": "B Quad",
        },
        "ways": {
            257538760: "Upper Mountain Road", 617397997: "Upper Mountain Road",            # down to Easy Rider
            617397998: "Lower Mountain Road", 1089488596: "Lower Mountain Road",           # below Exhibition
            1089488595: "Fairway",                                                         # beside the F-10 Carpet
        },
        "mixed": True,
        "way_levels": {257641877: "park", 257636576: "hard"},              # the lower half of Tomahawk, The Narrows
        "levels": {"Buckhorn": "easy"},
        "parks": True,
        # the kids' forest zones and the Moose Trek between them, which have no rating or aren't on the resort's map,
        # and the outlines of the glades and the halfpipe, which each have a line too
        "skip_ways": {1581722696, 1581722699, 1590000959, 257775199, 1418781215, 1589997999, 1589998764,
                      1089488618, 257664973, 1019609430, 257513577, 257512577, 257664607, 1580321010, 1580321011},
        "glades": {"The Narrows"},
        # bare hardwoods and clumps of evergreens in brush strokes, like the resort's painted map, with frost at the top
        "trees": (8.5, 1.2), "evergreens": (.38, .33), "forest": (1, .96), "bare": (.6, .95),
        "fast_lifts": {"Sunburst Six", "Quantum Six", "Evergreen Summit Express", "Solitude Express Quad", "South Face Express Quad",
                       "Coleman Brook Express Quad"},
        # the photo behind the tree heights lies 12.5 m too far north here: runs, lifts, roads and buildings all agree
        "tree_shift": (0, 12.5), "front": 9,
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 650, "foreground": 2100, "backdrop": 700,
        "stops": {"Snow Track"},              # at the houses along Snow Track North
    },
    "bachelor": {
        "name": "Mt. Bachelor",
        "place": "Bend, Oregon",
        "bbox": (43.945, -121.745, 44.020, -121.625),
        "bearing": 195, "view": (.42, 1.12),       # lower than the resort's painted map, which looks steeply down, and close to its maps of 1993 and 2014
        "rename": {
            "Back Bowls": "Backside Bowls", "Cows Face": "Cow's Face", "Red Lift Line": "Red Liftline",
            "Rooster Tail": "Roostertail", "Sundog": "Sun Dog",
            "Canon Beach": "Cannon Beach", "Halfpipe": "13' Half Pipe", "Milkey Way": "Progression Park",
            "Pecker Woods": "Peckerwoods",
        },
        "ways": {
            160695437: "Healy Heights", 209483176: "Beverly Hills", 161136432: "Summit Crossover",
            163902396: "Bushwhacker", 209712006: "Boomerang", 163902408: "Ed's Garden", 209712004: "Outback Way",
            163902407: "Snapshot Alley", 1305477010: "Chadalak", 163902414: "West Boundary",
            1305477684: "Sparks Lake Run", 1305626019: "Osprey Way", 163902405: "Osprey Way",
            163902411: "Downunder West", 775110284: ("Downunder West", "Wallaby"),       # Wallaby on the map of 2014
            1306297460: "Chicken Foot", 1328079796: "Dilly Dally Alley", 278750510: "Cary's Runway",
            775110302: "Upper Sunrise Getback", 1559265633: "Middle Sunrise Getback", 163681305: "Lower Sunrise Getback",
        },
        "split": {163902399: (44.00031, -121.71258, "Northwest Connection", "Huckleberry Picker")},
        "mixed": True,
        "way_levels": {1436863802: "hard", 163902406: "mid", 363297444: "mid", 1307649525: "easy",
                       **{k: "park" for k in (134866493, 219484673, 1307649527, 219484675, 775110276, 775110278, 775110279, 1559250450, 1559265630, 775110282)}},
        "parks": True,
        "add": [        # only names on the open slopes there, between Wanoga Way, Healy Heights and Beverly Hills
            ("East Healy", "intermediate", [(43.9786, -121.6800), (43.9791, -121.6785), (43.9796, -121.6765), (43.9802, -121.6750)]),
            ("Bev's East", "intermediate", [(43.9806, -121.6785), (43.9816, -121.6770), (43.9824, -121.6757), (43.9830, -121.6745)]),
            # OSM outlines these, but each is a run: a line down the middle
            ("Hourglass", "expert", [(43.97960, -121.68840), (43.97979, -121.68818), (43.98004, -121.68796), (43.98014, -121.68765), (43.98026, -121.68732), (43.98040, -121.68696), (43.98054, -121.68667)]),
            ("West Ridge", "advanced", [(43.98018, -121.68879), (43.98095, -121.68852), (43.98198, -121.68876), (43.98316, -121.68804), (43.98396, -121.68722), (43.98476, -121.68629), (43.98544, -121.68560)]),
            ("Sparks Lake Bowl", "advanced", [(43.98385, -121.69600), (43.98421, -121.69645), (43.98484, -121.69691), (43.98521, -121.69776), (43.98561, -121.69871), (43.98627, -121.69944), (43.98677, -121.69999)]),
            ("Hidden Valley", "advanced", [(43.99580, -121.69605), (43.99618, -121.69659), (43.99674, -121.69686), (43.99717, -121.69744), (43.99768, -121.69803), (43.99831, -121.69866), (43.99890, -121.69939)]),
            ("Peckerwoods", "advanced", [(43.99574, -121.69046), (43.99656, -121.69117), (43.99746, -121.69223), (43.99828, -121.69341), (43.99941, -121.69431), (44.00021, -121.69587), (44.00126, -121.69755), (44.00182, -121.69836), (44.00201, -121.69888)]),
            # only on the resort's map of 2014, mostly as names on open slopes: placed by working out where its pictures were seen from,
            # then drawn straight down the slope, to the trail that catches them all below
            ("Long Bowl", "expert", [(43.97401, -121.69695), (43.97330, -121.69772), (43.97253, -121.69876), (43.97201, -121.69978), (43.97147, -121.70062), (43.97090, -121.70141), (43.97050, -121.70240)]),
            ("Phat Bowl", "expert", [(43.97290, -121.69564), (43.97226, -121.69651), (43.97144, -121.69748), (43.97079, -121.69835), (43.97019, -121.69910), (43.96960, -121.69987), (43.96910, -121.70065)]),
            ("Shorty Bowl", "expert", [(43.97155, -121.69459), (43.97087, -121.69541), (43.96997, -121.69622), (43.96913, -121.69667), (43.96840, -121.69715), (43.96819, -121.69735)]),
            ("Smokey Bowl", "expert", [(43.97197, -121.69262), (43.97114, -121.69309), (43.97018, -121.69377), (43.96946, -121.69451), (43.96885, -121.69525), (43.96823, -121.69596), (43.96768, -121.69639)]),
            ("Surfer Bowl", "expert", [(43.97089, -121.69010), (43.97000, -121.69026), (43.96892, -121.69036), (43.96815, -121.69096), (43.96775, -121.69147)]),
            ("Curly", "expert", [(43.97312, -121.68926), (43.97222, -121.68936), (43.97151, -121.68941), (43.97061, -121.68944), (43.96980, -121.68948), (43.96900, -121.68960), (43.96823, -121.68977)]),
            ("Moe", "expert", [(43.97219, -121.68811), (43.97165, -121.68806), (43.97094, -121.68792), (43.97042, -121.68774), (43.96963, -121.68753), (43.96891, -121.68742)]),
            ("Larry Valley", "expert", [(43.97332, -121.68528), (43.97243, -121.68550), (43.97138, -121.68578), (43.97050, -121.68560), (43.97009, -121.68544)]),
            ("Route 68", "expert", [(43.97341, -121.68352), (43.97256, -121.68313), (43.97150, -121.68283), (43.97062, -121.68260), (43.96997, -121.68237)]),
            ("21 Bowl", "expert", [(43.97457, -121.69961), (43.97442, -121.70015), (43.97395, -121.70106), (43.97358, -121.70206), (43.97350, -121.70317), (43.97351, -121.70416), (43.97345, -121.70491), (43.97341, -121.70590)]),
            ("Upper Plains", "expert", [(43.97654, -121.68822), (43.97569, -121.68863), (43.97468, -121.68916), (43.97382, -121.68948)]),
            ("Land of Plenty", "expert", [(43.97388, -121.69356), (43.97326, -121.69446), (43.97237, -121.69529), (43.97167, -121.69607)]),
            ("Boundary Bowl", "expert", [(43.97836, -121.69800), (43.97826, -121.69949), (43.97815, -121.70073), (43.97804, -121.70222), (43.97793, -121.70333), (43.97780, -121.70444), (43.97761, -121.70553), (43.97740, -121.70662), (43.97724, -121.70772), (43.97716, -121.70860)]),
            ("Who-Da-Thunk", "expert", [(43.97689, -121.70046), (43.97651, -121.70186), (43.97620, -121.70303), (43.97593, -121.70448), (43.97570, -121.70556), (43.97546, -121.70685)]),
            ("Deadwood Canyon", "expert", [(43.97483, -121.69907), (43.97422, -121.70031), (43.97363, -121.70124), (43.97282, -121.70223), (43.97220, -121.70294), (43.97161, -121.70371), (43.97129, -121.70418)]),
            ("Mirror Bowl", "expert", [(43.98185, -121.69896), (43.98229, -121.69984), (43.98245, -121.70107), (43.98258, -121.70256), (43.98280, -121.70377), (43.98302, -121.70485), (43.98326, -121.70592), (43.98353, -121.70698), (43.98375, -121.70806), (43.98395, -121.70915), (43.98406, -121.71026), (43.98422, -121.71137), (43.98448, -121.71243), (43.98479, -121.71346), (43.98499, -121.71449)]),
            ("Island Bowl", "expert", [(43.98069, -121.69982), (43.98083, -121.70078), (43.98094, -121.70201), (43.98127, -121.70344), (43.98170, -121.70453), (43.98203, -121.70555), (43.98220, -121.70665), (43.98225, -121.70777), (43.98221, -121.70889), (43.98218, -121.71001), (43.98210, -121.71113), (43.98196, -121.71224), (43.98180, -121.71282)]),
            ("White Room", "expert", [(43.98677, -121.69999), (43.98697, -121.70110), (43.98732, -121.70217), (43.98772, -121.70301), (43.98820, -121.70406), (43.98862, -121.70490), (43.98926, -121.70548), (43.98966, -121.70577)]),
            ("Lava Flow", "advanced", [(43.98764, -121.69184), (43.98831, -121.69221), (43.98882, -121.69244), (43.98945, -121.69292)]),
            ("West Wall", "expert", [(43.98259, -121.68775), (43.98277, -121.68679), (43.98302, -121.68585), (43.98329, -121.68492)]),
            ("Chute 1", "expert", [(43.97903, -121.68585), (43.97956, -121.68571), (43.97991, -121.68562), (43.98043, -121.68540)]),
            ("Chute 2", "expert", [(43.97905, -121.68673), (43.97954, -121.68641), (43.97985, -121.68618), (43.98033, -121.68583)]),
            ("Chute 3", "expert", [(43.97914, -121.68751), (43.97955, -121.68703), (43.97984, -121.68671), (43.98026, -121.68625)]),
            ("The Tube", "advanced", [(43.98389, -121.67750), (43.98450, -121.67697), (43.98511, -121.67644), (43.98559, -121.67570)]),
            ("The Moraine", "advanced", [(43.98541, -121.67925), (43.98586, -121.67847), (43.98631, -121.67770), (43.98677, -121.67693)]),
            ("The Cone", "expert", [(44.00018, -121.68641), (44.00061, -121.68561), (44.00104, -121.68482), (44.00149, -121.68403)]),
            ("Inner Cone", "expert", [(43.99912, -121.68884), (43.99962, -121.68855), (44.00013, -121.68830), (44.00065, -121.68845)]),
            ("Parking Lot Glade", "expert", [(44.00272, -121.68728), (44.00314, -121.68652), (44.00342, -121.68533), (44.00368, -121.68440)]),
            ("West Traverse", "expert", [(43.98438, -121.69476), (43.98477, -121.69542), (43.98401, -121.69626), (43.98349, -121.69711), (43.98237, -121.69846), (43.98106, -121.69972), (43.98015, -121.69997), (43.97862, -121.70096), (43.97762, -121.70111), (43.97415, -121.69886), (43.97356, -121.69857), (43.97316, -121.69825), (43.97259, -121.69789)]),
            ("High Traverse", "expert", [(43.97710, -121.68600), (43.97669, -121.68673), (43.97644, -121.68775), (43.97640, -121.68875), (43.97637, -121.69078), (43.97685, -121.69235), (43.97733, -121.69289), (43.97786, -121.69334), (43.97889, -121.69324), (43.97988, -121.69152), (43.98142, -121.69042), (43.98212, -121.68979), (43.98274, -121.68901)]),
        ],
        # drawn as lines, above; The Moraine's outline is the landform
        "skip_ways": {1305506568, 1436863805, 1436863804, 1305493038, 1305503050, 1305477685},
        "glades": set(),
        "clumps": [         # the bowls have scattered trees, where the tree heights show them
            [(43.9702, -121.6793), (43.9704, -121.6782), (43.9705, -121.6771), (43.9709, -121.6760), (43.9710, -121.6748), (43.9713, -121.6737), (43.9718, -121.6727), (43.9725, -121.6715), (43.9731, -121.6706), (43.9736, -121.6695), (43.9742, -121.6685), (43.9750, -121.6675), (43.9758, -121.6667), (43.9766, -121.6667), (43.9769, -121.6676), (43.9768, -121.6688), (43.9768, -121.6699), (43.9770, -121.6710), (43.9771, -121.6721), (43.9773, -121.6733), (43.9775, -121.6744), (43.9774, -121.6755), (43.9772, -121.6766), (43.9769, -121.6778), (43.9761, -121.6774), (43.9753, -121.6772), (43.9745, -121.6772), (43.9737, -121.6778), (43.9734, -121.6788), (43.9733, -121.6799), (43.9730, -121.6811), (43.9721, -121.6814), (43.9713, -121.6811), (43.9705, -121.6808), (43.9704, -121.6797)],      # East Bowls
            [(43.9662, -121.6736), (43.9664, -121.6721), (43.9662, -121.6706), (43.9665, -121.6691), (43.9670, -121.6676), (43.9679, -121.6661), (43.9688, -121.6648), (43.9697, -121.6633), (43.9706, -121.6618), (43.9717, -121.6603), (43.9726, -121.6588), (43.9737, -121.6583), (43.9748, -121.6577), (43.9759, -121.6569), (43.9768, -121.6576), (43.9771, -121.6591), (43.9772, -121.6606), (43.9769, -121.6621), (43.9768, -121.6636), (43.9761, -121.6648), (43.9750, -121.6657), (43.9741, -121.6669), (43.9732, -121.6683), (43.9724, -121.6696), (43.9720, -121.6711), (43.9711, -121.6724), (43.9705, -121.6739), (43.9703, -121.6754), (43.9700, -121.6769), (43.9696, -121.6783), (43.9685, -121.6791), (43.9674, -121.6787), (43.9664, -121.6777), (43.9665, -121.6762), (43.9663, -121.6747)],      # The Low East
            [(43.9792, -121.6936), (43.9792, -121.6926), (43.9799, -121.6926), (43.9806, -121.6926), (43.9813, -121.6930), (43.9817, -121.6940), (43.9820, -121.6950), (43.9826, -121.6959), (43.9831, -121.6968), (43.9838, -121.6975), (43.9842, -121.6983), (43.9847, -121.6993), (43.9853, -121.7002), (43.9856, -121.7012), (43.9860, -121.7021), (43.9858, -121.7030), (43.9852, -121.7039), (43.9845, -121.7045), (43.9838, -121.7046), (43.9831, -121.7052), (43.9824, -121.7057), (43.9817, -121.7058), (43.9810, -121.7057), (43.9803, -121.7050), (43.9800, -121.7040), (43.9798, -121.7030), (43.9798, -121.7021), (43.9798, -121.7011), (43.9796, -121.7001), (43.9794, -121.6991), (43.9793, -121.6982), (43.9793, -121.6972), (43.9794, -121.6962), (43.9794, -121.6953), (43.9793, -121.6943)],      # West Bowls
            [(43.9686, -121.6905), (43.9691, -121.6891), (43.9702, -121.6883), (43.9714, -121.6875), (43.9725, -121.6873), (43.9736, -121.6872), (43.9748, -121.6870), (43.9759, -121.6866), (43.9769, -121.6879), (43.9771, -121.6895), (43.9768, -121.6911), (43.9774, -121.6921), (43.9785, -121.6922), (43.9791, -121.6929), (43.9793, -121.6944), (43.9793, -121.6960), (43.9793, -121.6976), (43.9794, -121.6992), (43.9798, -121.7007), (43.9797, -121.7023), (43.9792, -121.7035), (43.9781, -121.7034), (43.9769, -121.7037), (43.9758, -121.7035), (43.9747, -121.7037), (43.9740, -121.7023), (43.9740, -121.7007), (43.9729, -121.7001), (43.9718, -121.6986), (43.9707, -121.6979), (43.9696, -121.6974), (43.9691, -121.6959), (43.9691, -121.6943), (43.9689, -121.6927), (43.9686, -121.6911)],      # Backside Bowls
            [(43.9833, -121.6965), (43.9833, -121.6961), (43.9836, -121.6959), (43.9838, -121.6958), (43.9841, -121.6957), (43.9843, -121.6953), (43.9845, -121.6955), (43.9847, -121.6958), (43.9850, -121.6961), (43.9852, -121.6964), (43.9854, -121.6967), (43.9854, -121.6971), (43.9855, -121.6975), (43.9857, -121.6979), (43.9860, -121.6982), (43.9862, -121.6986), (43.9865, -121.6990), (43.9867, -121.6993), (43.9870, -121.6996), (43.9871, -121.7000), (43.9870, -121.7003), (43.9867, -121.7004), (43.9865, -121.7003), (43.9862, -121.7000), (43.9859, -121.6997), (43.9857, -121.6996), (43.9854, -121.6994), (43.9852, -121.6991), (43.9850, -121.6988), (43.9849, -121.6984), (43.9848, -121.6980), (43.9847, -121.6976), (43.9845, -121.6974), (43.9842, -121.6973), (43.9839, -121.6971), (43.9837, -121.6970), (43.9834, -121.6968)],      # Sparks Lake Bowl
        ],
        "trees": (8, 1.0), "evergreens": (1, 1), "forest": (1, 1), "bare": (.02, .6), "front": 8, "woods": .35,
        "paints": {                                                        # measured from the resort's painted map: green below, blue above
            "pine": ((78, 116, 88), (150, 174, 124), (38, 70, 54)), "snowy": ((82, 136, 156), (152, 188, 202), (40, 92, 110)),
            "tan": ((100, 134, 92), (168, 186, 136), (54, 86, 64)), "umber": ((84, 122, 96), (152, 176, 138), (44, 76, 62)),
            "slate": ((84, 140, 156), (148, 184, 198), (42, 98, 116)), "rime": ((100, 152, 182), (164, 194, 216), (56, 116, 150)),
        },
        "stone": ((58, 62, 70), (128, 134, 144)),
        "fast_lifts": {"Summit Express", "Pine Marten Express", "Skyliner Express", "Sunrise Express", "Outback Express", "Northwest Express", "Cloudchaser",
                       "Little Pine"},
        "relief": True, "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 900, "fine": 2,
        "village": True, "true_lifts": True,
        # the side facing away, which the resort's map of 2014 shows as its southwest view
        "inset": {"name": "backside", "title": "Backside", "at": (560, 30), "across": 880, "haze": .65, "detail": 2.5, "bearing": 12, "view": (.42, 1.12),
                  "margin": 120, "foreground": 500, "backdrop": 900, "room": (120, 45), "layout": False, "village": False, "fine": 1,
                  "fast_lifts": {"Summit Express", "Northwest Express"},
                  "ridge": ((43.9752, -121.6843), (43.9795, -121.6905)),       # along the skyline at the summit
                  "within": (43.9600, -121.7080, 43.9800, -121.6660), "beyond": (43.9550, -121.7055, 43.9740, -121.6800),
                  "only": {"Backside Bowls", "Cow's Face",
                           *("added "+n for n in ("Upper Plains", "Land of Plenty", "Boundary Bowl", "Who-Da-Thunk", "Deadwood Canyon", "Long Bowl", "Phat Bowl", "Shorty Bowl",
                                                   "Smokey Bowl", "Surfer Bowl", "Curly", "Moe", "Larry Valley", "Route 68", "21 Bowl"))},
                  "both": {"West Catchline", "East Catchline", "Upper Sunrise Getback", "Middle Sunrise Getback", "Lower Sunrise Getback", "added High Traverse", "added West Traverse"}},
    },
    "targhee": {
        "name": "Grand Targhee",
        "place": "Alta, Wyoming",
        "bbox": (43.750, -110.985, 43.815, -110.900),
        "bearing": 77, "view": (1.0, .8),      # looks down more, as the resort's map does
        # checked against the resort's 2026-27 map
        "rename": {"Redezvous": "Rendezvous", "Screaming Cheatah": "Screaming Cheetah", "Quiver.": "Quiver", "Watchabe Woods": "Wachabe Woods",
                   "Croazy Horse Woods": "Crazy Horse Woods", "Chief Joe Bowl": "Chief Joseph Bowl", "Lost Groomer": "Lost Groomers",
                   "Instructor's Chute": "Instructor Chute", "Little Bighorn": "Little Big Horn", "Tanglewood": "Tanglefoot", "Wacky Weasel Way": "",
                   "Colter Lift": "Colter"},
        "levels": {"Screaming Cheetah": "hard", "Powder Reserve Traverse": "mid", "North Pole": "park"},
        "skip_ways": {1479950102, 1286452784, 1286452788},                 # an outline, and hikes
        "ways": {1274760553: "Rendezvous"},
        "glades": {"East Woods", "Crazy Horse Woods", "Lightning Trees", "Thunder Trees", "Wachabe Woods", "Tanglefoot"},
        "trees": (10, 1.2), "evergreens": (.78, 1), "forest": (1, 1), "bare": (.8, 1.4), "front": 8, "woods": .35,
        "paints": {                                                        # measured from the resort's painted map: green evergreens, pale tan aspens low down
            "pine": ((67, 97, 80), (110, 141, 110), (30, 66, 56)), "snowy": ((92, 122, 104), (141, 165, 132), (56, 88, 78)),
            "tan": ((172, 166, 150), (208, 204, 192), (126, 122, 108)), "umber": ((158, 151, 134), (196, 190, 176), (112, 110, 94)),
            "slate": ((166, 166, 156), (206, 206, 198), (120, 122, 116)), "rime": ((190, 192, 186), (226, 228, 224), (142, 146, 144)),
        },
        "stone": ((72, 70, 68), (152, 138, 126)), "fast_lifts": {"Dreamcatcher", "Sacajawea", "Colter"}, "fine": 2,
        "relief": True, "widths": True, "heights": 2, "layout": True, "margin": 500, "foreground": 1900, "backdrop": 700, "village": True, "true_lifts": True,
    },
    "bigsky": {
        "name": "Big Sky",
        "place": "Big Sky, Montana",
        "bbox": (45.235, -111.495, 45.335, -111.335),
        "bearing": 207, "parks": True, "mixed": {"Take a Bough", "Elkhorn", "PB&J Way"},
        # checked against the resort's maps, and its own list of trails where the main map is older
        "rename": {"Wolf": "", "Jockstrap": "", "Low Bid": "", "Bad Dog Gully": "", "Old Rosebud Access": "", "Lower South Glades": "South Glades",
                   "Lower Pine Marten": "Pine Marten", "Liftline Cut": "", "Upper Morningstar": "Morningstar",
                   "Meriwether Cuttoff": "Meriwether Cutoff", "Pack Saddle Glades": "Pack Saddle", "Ski time": "Ski Time",
                   "Broken promise": "Broken Promise", "Hells Half Acre": "Hell's Half Acre", "Bone Crusher Hiking Area": "Bone Crusher",
                   "The Gullies Traverse": "Gullies Traverse", "Bitteroot": "Bitterroot", "DTM": "Don't Tell Mama",
                   "Ramcharger 8 - High Speed": "Ramcharger 8", "Shedhorn 4 - High Speed": "Shedhorn 4",
                   "Lewis and Clark 4 - High Speed": "Lewis and Clark 4", "Lone Moose Triple": "Lone Moose 3",
                   "Explorer Gondola Lower": "Explorer Gondola", "Explorer Gondola Upper": "Explorer Gondola", "Highlands": "Highlands 3",
                   "Jayhawk": "Jayhawk 3", "Southern Comfort": "Southern Comfort 4", "Stagecoach": "Stagecoach 2", "Thunder Wolf": "Thunder Wolf 4",
                   "Homer": "Homer Poma", "Tweener": "Tweener Poma", "Pull-Up": "Pull-Up Tow", "Bear Back Poma": "Bear Back", "S7": "", "S8": ""},
        "ways": {1461366087: "Ore Cart", 1463031417: "Lower Mr. K", 1461982315: "Lower Mr. K", 1467806478: "Class 6", 1461440233: "The Elbow",
                   1462099832: "Oxbow", 1461636941: "South Glades"},
        "levels": {**dict.fromkeys(["Africa", "Ambush", "Ambush Meadows", "Congo", "Congo Line", "Hangman's", "Madagascar", "Old Tippy's",
                                          "Silver Knife", "Tippy's Tumble", "Freemont's Forest", "Pomp", "The Nile", "Chuckles", "Hook 'em Home",
                                          "Ore Cart", "Robbie's Runout", "Big Horn", "Big Horn Cut-Off", "Elk Park Meadows", "Elk Park Ridge",
                                          "Madison Avenue", "Big Tree Cutoff", "Ice House", "Lookout Ridge", "Whiskey", "White Witch",
                                          "Community Matters", "Daku's Dip", "Flyrock Gully", "Jaws", "Silver Fox Gully", "Sticks & Stones",
                                          "Forbidden Forest", "Taylor's Trees", "Gun Mount", "Ski Time", "Calamity Jane", "Chuck's Run",
                                          "Lobo Meadows", "White Magic", "Wild Bill"], "mid2"),        # "advanced intermediate"
                   **dict.fromkeys(["Firehole", "Hellroaring", "Hell's Half Acre", "Jack Creek", "Rock Creek", "Three Forks", "Whitetail",
                                          "Class 4", "Class 6", "The Elbow", "Don't Tell Mama", "Obsidian", "Great Falls", "North Summit Snowfield",
                                          "Rips", "Big Couloir", "Castro's", "Otter Slide", "5th Gully", "6th Gully", "A-Z Chutes",
                                          "Upper A-Z Chutes", "Kastle Rock", "Double Direct", "Summit Direct", "Orbit", "Tears", "Trident"], "triple"),        # "high exposure"
                   "Jay Walk": "mid", "Dogwood/Lost Frontier": "mid", "Lower Mr. K": "easy", "Plenty Coup": "easy", "Liberty Bowl": "hard",
                   "Stillwater Bowl": "hard", "Deepwater Bowl": "hard", "Great Falls Gully": "hard", "Oxbow": "hard", "17 Green": "expert",
                   "LRT Traverse": "expert", "Yeti Traverse": "expert", "Ram's Glade": "expert", "Swifty Park": "park", "Stutzman's Rock": "none",
                   "Kircher's Cliffs": "none", "4th Gully": "expert"},
        "split": {260323391: (45.28441, -111.41366, "Mr. Ed")},
        "add": [                                                           # on the resort's maps but not in OSM: placed by eye
            ("Trident", "extreme", [(45.283, -111.4473), (45.2835, -111.4474), (45.284, -111.4477), (45.28445, -111.4481)]),
            ("Orbit", "extreme", [(45.2822, -111.4486), (45.28273, -111.44853), (45.2833, -111.4486), (45.2838, -111.4488), (45.2843, -111.4491)]),
            ("Double Direct", "extreme", [(45.2818, -111.4496), (45.2823, -111.44989), (45.28283, -111.45), (45.28337, -111.44998), (45.2839, -111.45009), (45.28441, -111.45033)]),
            ("Summit Direct", "extreme", [(45.2819, -111.4503), (45.2825, -111.45065), (45.2832, -111.4508), (45.2839, -111.45095), (45.2845, -111.451)]),
            ("Tears", "extreme", [(45.28285, -111.4516), (45.2834, -111.4514), (45.284, -111.4514), (45.28465, -111.4515)]),
            ("Kastle Rock", "extreme", [(45.283, -111.4392), (45.28246, -111.43913), (45.28193, -111.43908), (45.28139, -111.43901)]),
            ("Cache Trees", "expert", [(45.283, -111.4335), (45.28268, -111.43289), (45.28235, -111.43228), (45.28206, -111.43163)]),
            ("Little Gullies", "expert", [(45.2826, -111.43415), (45.2822, -111.43364), (45.28179, -111.43314), (45.28148, -111.43252)]),
            ("Zucchini Patch", "expert", [(45.2838, -111.4325), (45.28354, -111.43183), (45.28321, -111.43122), (45.28296, -111.43055)]),
            ("Ramcharger Lift Line", "intermediate", [(45.27285, -111.39585), (45.27525, -111.39713), (45.2782, -111.3987), (45.2808, -111.40008), (45.2825, -111.401)]),
            ("17 Green", "expert", [(45.28548, -111.43287), (45.28583, -111.43155), (45.28614, -111.43009), (45.28644, -111.42862), (45.28676, -111.42715), (45.28731, -111.42532)]),       # OSM has it on the other side of the lift
            ("Challenger Lift Line", "advanced", [(45.28465, -111.43425), (45.2855, -111.4303), (45.28635, -111.4263), (45.2871, -111.4227), (45.2878, -111.4195)]),
        ],
        "skip_ways": {261246274, 282577247, 282577249, 282577250, 282577251, 282577252, 282577253, 282577254, 282577377, 282577378, 282577465, 384709200,
                      766531888, 766531889, 766531894, 766531917, 766531921, 766531922, 766531923, 766531924, 766531925, 766531926, 766531927,
                      766531930, 766531931, 766531932, 766531933, 766531934, 766531935, 766531936, 766531937, 766531938, 766531939, 766531940,
                      766531941, 766531942, 766531943, 766531944, 766531945, 766531946, 766531947, 766531948, 766531949, 766531952, 766531953,
                      766531954, 766531955, 766531956, 766531957, 766531958, 766531959, 766531960, 766531961, 766531962, 766531963, 766531964,
                      770680804, 775774274, 775774276, 775774277, 775774278, 775774279, 775774282, 775774283, 775774284, 775774285, 775774286,
                      775774287, 775774288, 775774289, 775774290, 775774291, 775774292, 775774293, 775774294, 775774295, 775774296, 775774297,
                      775774298, 776586443, 776587616, 845762278, 845762279, 845762280, 898751339, 898751341, 898809458, 1143682173, 1143682174,
                      1198062149, 1198062150, 1198062151, 1198062152, 1198062153, 1235067967, 1366303377, 1461366086, 1461424415, 1461424416,
                      1461424417, 1461424418, 1461424419, 1461424420, 1461424421, 1461424422, 1461424423, 1461424424, 1461424425, 1461424426,
                      1461424427, 1461424428, 1461424429, 1564278327, 1573500635, 1573500636},          # the private Yellowstone Club next door and links to it, and outlines
        "glades": {"Taylor's Trees", "St. Alphonse Trees", "Cache Trees", "Patrol Trees", "Forbidden Forest", "Bavarian Forest", "Erika's",
                   "Pack Saddle", "Zucchini Patch", "Rice Bowl", "Comet", "Todd's Hole", "Whitebark", "Little Tree", "Dude Park", "Marlboro Country",
                   "Bolivia", "Peru"},
        "trees": (7.5, 1.1), "evergreens": (.96, 1), "forest": (1, 1), "bare": (.3, 1.05), "front": 8,
        "paints": {                                                        # measured from the resort's painted map: all evergreens, green below and blue above
            "pine": ((88, 118, 102), (156, 182, 152), (44, 70, 68)), "snowy": ((84, 118, 136), (150, 182, 198), (48, 74, 98)),
            "tan": ((122, 146, 112), (188, 204, 160), (66, 92, 78)), "umber": ((104, 134, 112), (170, 192, 160), (56, 82, 74)),
            "slate": ((96, 130, 142), (160, 190, 200), (54, 82, 100)), "rime": ((120, 152, 172), (186, 208, 222), (70, 100, 126)),
        },
        "stone": ((62, 64, 80), (176, 168, 164)),
        "fast_lifts": {"Ramcharger 8", "Swift Current 6", "Powder Seeker 6", "Madison 8", "Southern Comfort 4", "Thunder Wolf 4", "Lewis and Clark 4"},
        "relief": True, "widths": True, "heights": 2, "layout": True, "margin": 1000, "foreground": 2500, "backdrop": 700, "fine": 2, "true_lifts": True,
        "crest": [((45.2523, -111.3725), 2500), ((45.261, -111.3858), 2000), ((45.2706, -111.3987), 120)],       # hides the hill behind Andesite, not the houses above Spirit Mountain
        "village": [(45.268, -111.4425, 45.325, -111.355), (45.274, -111.470, 45.325, -111.4425), (45.249, -111.388, 45.268, -111.355)],       # leaves out what's over the ridge
        # the south face and the bowl, which the resort's map shows as two insets: one view from the southeast sees both
        "inset": {"name": "lone-peak", "title": "The Bowl & South Face", "at": (40, 40), "across": 1040, "detail": 2, "bearing": 300, "view": (.4, 1.0),
                  "ridge": ((45.27522, -111.43192), (45.27828, -111.45056)),       # from the top of Swift Current up to the tram
                  "margin": 120, "foreground": 500, "backdrop": 900, "room": (120, 45), "layout": False, "village": True, "fast_lifts": {"Powder Seeker 6", "Shedhorn 4"}, "within": (45.2585, -111.4600, 45.2860, -111.4235), "beyond": (45.2500, -111.4700, 45.2712, -111.4255),
                  "only": {"Liberty Bowl", "Rock Valley", "Badlands", "Dakota Gully", "Cardio Trio", "Nebraska", "Screaming Left", "Bavarian Forest", "Erika's",
                           "Aspen Meadows", "Yellow Mule", "Larkspur", "Bitterroot", "White Pine", "Beargrass", "Dude Park", "Pack Saddle", "Bacon Rind",
                           "Chicken Head Bowl", "Yeti Traverse", "Lenin", "Marx", "Gullies Traverse", "Dictator Chutes", "The Wave", "Vuarnet Cliffs",
                           "Rockville Bowl", "Tohelluride", "Ace", "King", "Dirtbag Wall", "Otter Slide", "Castro's", "Kircher's Cliffs", "Upper Sunlight",
                           "Sunlight", "Mule Skinner", "Dakota Road", "Hippy Highway", "Lupine", "Duck Walk", "Upper A-Z Chutes", "Kastle Rock",
                           "A-Z Chutes", "Parachute", "Three Moons", "Upper Pinnacles", "Lower Pinnacles", "LRT Traverse", "Cache Trees", "Little Gullies",
                           "Little Tree", "Zucchini Patch", "Exit Chute", "Steep & Deep", "Never Sweat", "Blackrock Gully", "Dead Top", "Stutzman's Rock",
                           "Gun Mount", "Ski Time", "The Bowl", "Shedhorn 4", "Dakota 3", 776654775, 1370932163, 1461440224, 1461982319,
                           1461982321, 1461982322, 1462099838, 1463179686, 1463179687, 1463179691, 1463179698, 1463179700, 1463230591, 1463230593,
                           1467806486, 770680823, 593488064, 1370932168, 1461366083, 1461366084, 1463179690,
                           1463179694, 1467806480, 1467806481, 1467806482, 1467806484, 1467806485},
                  "both": {"1st Gully", "2nd Gully", "3rd Gully", "4th Gully", "5th Gully", "6th Gully", "Big Couloir", "Turkey Traverse", "South Wall", "Cron's",
                           "Paradise", "Bone Crusher", "Cow Flats", "Old Cow Flats", "Chuck's Run", "Lobo Meadows", "Lobo", "Calamity Jane", "Skittles Road",
                           "Morningstar", "Jay Walk", "CJ Rd", "Great White", "Rice Bowl", "Buffalo Jump", "Soul Hole", "Crazy Horse", "Taylor's Trees",
                           "Harbor's Natural Halfpipe", "Mr. K", "White Wing", "Highway", "Country Club", "Blue Moon", "St. Alphonse Trees",
                           "Forbidden Forest", "Powder Seeker 6", "Lone Peak Tram", 1366368874, 1366368877, 1461440213, 1461440217, 1461961700,
                           1461961719, 1463031408, 1463031409, 1463031411}},
        "stops": {1462077746},                # a footpath to the houses on White Grass
    },
    "steamboat": {
        "name": "Steamboat",
        "place": "Steamboat Springs, Colorado",
        "bbox": (40.425, -106.825, 40.495, -106.715),
        "bearing": 91, "parks": True,
        # checked against the resort's map
        "begin": {902039607: [(40.45587, -106.73876)],         # East Face, from the ridge: OSM's line first crosses the summit and doubles back
                  902039604: [(40.45598, -106.74020), (40.45603, -106.74085), (40.4560113, -106.741408)]},       # The Gully, from the summit of Mt. Werner, as on the resort's map
        "rename": {"Alarm CLock": "Alarm Clock", "BC Liftline": "BC Lift Line", "Buddy's Run Lower": "Buddy's Run", "Buddy's Run Upper": "Buddy's Run",
                   "Bug's Run": "Bugs' Run", "Eagle's Nest": "Eagles Nest", "Fool's Gold": "Fools Gold", "Four Points Lift Line": "Four Points Liftline",
                   "Headwall": "Head Wall", "High Line": "Highline", "Jess' Cut Off": "Jess' Cut-Off", "Legend's Trees": "Legends Trees",
                   "Lil' Rodeo Park": "Lil' Rodeo Terrain Park", "Maverick's Half Pipe": "Maverick's Superpipe", "North St Pats": "North St. Pats",
                   "Pony Express Lift Line": "Pony Express Liftline", "Rainbow Lower": "Rainbow", "Rainbow Upper": "Rainbow", "Right-o-Way": "Right-O-Way",
                   "Ski Daddle": "Skidaddle", "Snooze bar": "Snooze Bar", "South Peak flats": "South Peak Flats",
                   "Sunshine Lift Line Upper": "Sunshine Lift Line", "Sunshine Liftline Lower": "Sunshine Lift Line",
                   "Vagabond Lower": "Vagabond", "Vagabond Upper": "Vagabond", "Why Not Lower": "Why Not", "Why Not Upper": "Why Not",
                   "Elkhead Liftline": "",
                   "Bar UE": "Bar-UE", "Morningside Lift": "Morningside", "Wild Blue Gondola I": "Wild Blue Gondola", "Wild Blue Gondola II": "Wild Blue Gondola"},
        "levels": {"Chaps": "mid2", "Eclipse": "mid2", "Flying Z Gulch": "mid2", "Half Hitch": "mid2", "Longhorn": "mid2", "Skeeter's Run": "mid2",
                   "Sunnyside": "mid2", "Sunset": "mid2", "Surprise": "mid2", "Two O'Clock": "mid2",         # "advanced intermediate"
                   "Lil' Rodeo Terrain Park": "park", "Rabbit Ears Terrain Park": "park", "Maverick's Superpipe": "park",
                   "Maverick's Terrain Park": "park", "Mini Mav's Pipe": "park",
                   "Hike Out": "none", "To Pony": "none"},          # the map marks these as hikes or traverses, with no rating
        "add": [                                                           # on the resort's map but not in OSM: placed by eye
            ("Crowtrack", "advanced", [(40.45523, -106.74422), (40.45493, -106.74519), (40.45485, -106.74657), (40.45477, -106.74817), (40.45461, -106.74923), (40.45438, -106.74998)]),
            ("Kit", "intermediate", [(40.44684, -106.7465), (40.44615, -106.74678), (40.44547, -106.74685), (40.44494, -106.7469), (40.44457, -106.74705)]),
            ("Tomahawk Walk", "unknown", [(40.44845, -106.74042), (40.44803, -106.74084), (40.44741, -106.74155), (40.44667, -106.742), (40.44592, -106.74213), (40.44527, -106.7424), (40.44463, -106.74298), (40.44422, -106.74379), (40.44401, -106.74468), (40.44408, -106.74522), (40.44424, -106.74544)]),
            ("Mini Mav's Pipe", "freeride", [(40.45798, -106.8014), (40.45778, -106.8024)]),
        ],
        "skip_ways": {237694598, 397898190, 1303329514, 1303329515, 1450075209},      # the village gondola and a path to it, off the resort's map, and unnamed outlines
        "glades": {"Bird's Beak", "Boulder Field", "Closets", "Endless Gully", "Granola Bowl", "Legends Trees", "Nostrils", "Shadows", "Thick of It",
                   "Two Step", "Ultimate Glades"},
        "trees": (10, 1.25), "evergreens": (.2, .75), "forest": (1, .97), "bare": (.75, 1.3), "front": 8,
        "paints": {                                                        # measured from the resort's painted map
            "pine": ((75, 106, 100), (126, 148, 140), (44, 73, 72)), "snowy": ((105, 124, 116), (168, 184, 178), (62, 84, 86)),
            "tan": ((184, 178, 164), (228, 221, 205), (136, 134, 134)), "umber": ((172, 164, 150), (214, 205, 189), (124, 119, 119)),
            "slate": ((164, 170, 172), (212, 216, 214), (114, 120, 130)), "rime": ((192, 200, 202), (232, 238, 238), (140, 152, 164)),
        },
        "fast_lifts": {"Storm Peak Express", "Thunderhead Express", "Sundown Express", "Christie Peak Express", "Elkhead Express", "Pony Express",
                       "Sunshine Express", "Mahogany Ridge Express", "Greenhorn Ranch Express"},
        "village": (40.4505, -106.8085, 40.4685, -106.720), "widths": True, "heights": 2, "camera": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "skip_roads": {17136875, 17137705, 238398865, 238398866, 238398868, 376743441, 519115030, 519115031, 795409411, 795410662, 1282357296, 1282359225,
                       1282359226, 1282359227, 1282359234, 1282359235, 1282583881, 1282583891, 1286152058, 1303207268, 1303207568, 1303324903, 1303324904,
                       1549162044, 1557420750},                            # work roads on the mountain, which show only in loose bits
        # the back side, which the resort's map also draws on its own, seen from the east
        "inset": {"name": "morningside", "title": "Morningside Park", "at": (40, 40), "across": 960, "bearing": 300, "view": (.3, 1.425),      # half again as tall as it is: a gentle bowl, which the resort's map draws as a deep valley
                   "margin": 120, "foreground": 500, "backdrop": 900, "room": (120, 45), "layout": False, "fast_lifts": set(),
                  "trees": (7.5, 1.25), "evergreens": (.5, .8),          # as thick, and as green, as the same ridge on the main view
                  "only": {862397841, 1049322885, 961828713, 961828711, 862397844, 387939510, 1343906349, 961828712, 961828709, 862397843, 1049322886,
                           961812244, 387939512, 862397842, 387939513, 862397845, 51722274, "added Tomahawk Walk"}},
    },
    "sugarloaf": {
        "name": "Sugarloaf",
        "place": "Carrabassett Valley, Maine",
        "bbox": (45.020, -70.345, 45.085, -70.270),
        "bearing": 177,
        # checked against the resort's 2026-27 map
        "rename": {
            "Adroscoggin Glade": "Androscoggin Glade",
            "Awesome": "Elevator Shaft",
            "Beaver Trail": "Beaver Tail",
            "Birches Slope": "Natalie's Birches",
            "Can't Dog 1": "Cant Dog Glade 1",
            "Can't Dog 2": "Cant Dog Glade 2",
            "Edger 1": "Edger Glade 1",
            "Edger 2": "Edger Glade 2",
            "Hard Track": "Hard Tack",
            "Haul Back": "Haulback",
            "Hayburnder": "Hayburner",
            "High Rigger (Back Side)": "High Rigger",
            "L. Boomauger": "Lower Boomauger",
            "L. Bubblecuffer": "Lower Bubblecuffer",
            "L. Cruiser": "Lower Cruiser",
            "L. Narrow Gauge": "Lower Narrow Gauge",
            "Lower Poleline": "Lower Pole Line",
            "Lower Stub's": "Lower Stub's Trail",
            "Mid-Station X-Cut": "Mid Station X-Cut",
            "Narrow Gauge": "Middle Narrow Gauge",
            "Pipeline": "Drop Line",
            "Sweeper 1": "Sweeper Glade 1",
            "Sweeper 2": "Sweeper Glade 2",
            "Tote Road Crosscut": "Tote Road X-Cut",
            "U. Binder": "Upper Binder",
            "U. Bubblecuffer": "Upper Bubblecuffer",
            "U. Cruiser": "Upper Cruiser",
            "U. Glancer": "Upper Glancer",
            "Upper Poleline": "Upper Pole Line",
            "West Mountain Crosscut": "West Mountain X-Cut",
            "Winter's Way Crosscut": "",
            "[condo access]": "",
            "Doubble Runner West": "Double Runner West",
            "Snubber Lower": "Snubber",
            "Whiffletree SuperQuad": "Whiffletree",
            "Wiffletree Egress": "Whiffletree Egress",
        },
        "ways": {137782315: "The Yard"},                                   # OSM calls it Skybound, which runs under the chair beside it
        "split": {
            137918272: (45.04208, -70.3177, "Lower Skidder", "Upper Skidder"),             # at Tote Road X-Cut
            961456431: (45.04192, -70.31666, "Sheer Boom", "Upper Sheer Boom"),
            198960323: (45.04436, -70.32025, "Lower Double Bitter", "Double Bitter"),      # at Peavy X-Cut
        },
        "add": [                                                           # these two are under a chair, in cuts seen from above
            ("Lower Sheer Boom", "advanced", [(45.04437, -70.31537), (45.0454, -70.3148), (45.0464, -70.3142)]),
            ("Skybound", "easy", [(45.04762, -70.3065), (45.04898, -70.3063), (45.05064, -70.30603)]),
            # points: the resort's map shows these by a number alone. Ratings are from its mountain report
            ("Cant Hook Glade", "expert", [(45.03476, -70.31092)]),
            ("Blade Glade", "expert", [(45.03511, -70.31185)]),
            ("Stump Shot Glade", "expert", [(45.03533, -70.31462)]),
            ("Fred's Pitch Glade", "advanced", [(45.03862, -70.30440)]),
            ("Boomer Glade", "advanced", [(45.03934, -70.30691)]),
            ("Kickback", "advanced", [(45.04103, -70.31941)]),
            ("Swedish Fiddle Glade", "advanced", [(45.04076, -70.32102)]),
            ("Raker Tooth Glade", "advanced", [(45.04570, -70.32456)]),
            ("Broccoli Garden", "advanced", [(45.04229, -70.30301)]),
            ("Stub's Glade", "advanced", [(45.04548, -70.30141)]),
            ("Blueberry's Grove", "intermediate", [(45.04537, -70.30581)]),
            ("Rookie River", "advanced", [(45.04318, -70.30950)]),
            ("Lower Rookie River", "advanced", [(45.04622, -70.30910)]),
            ("Kerf Glade", "advanced", [(45.04362, -70.31221)]),
            ("Ram Pasture Glade", "advanced", [(45.04888, -70.31749)]),
            ("Boomscooter", "intermediate", [(45.05070, -70.31928)]),
            ("Barber Chair Glade", "intermediate", [(45.03153, -70.31870)]),
            ("Skid Road", "intermediate", [(45.03623, -70.32237)]),
            ("Jackpot Glade", "intermediate", [(45.04348, -70.30571)]),
            ("Branding Ax Glade", "advanced", [(45.04093, -70.32224)]),
            ("Greenhorn Glade", "intermediate", [(45.04661, -70.33068)]),
            ("Gondi Glade", "expert", [(45.03582, -70.31295)]),
            ("Alice's Winterland Glade", "easy", [(45.05131, -70.30846)]),
            ("Red Horse Glade", "intermediate", [(45.04810, -70.29769)]),
            ("Blacksmith Glade", "intermediate", [(45.05129, -70.29750)]),
            ("High Ball Glade", "intermediate", [(45.05615, -70.29873)]),
            ("Slashfire Glade", "expert", [(45.03450, -70.29903)]),
        ],
        # Logging Road goes on to Lower Stub's Trail; OSM has that stretch only as part of Whiffletree Egress
        "extend": {1510195787: [(45.054527, -70.3003423), (45.0544714, -70.3004109), (45.0545286, -70.3005283), (45.0545113, -70.300612), (45.0544733, -70.300746),
                                (45.0544547, -70.3008559), (45.0543358, -70.3009251), (45.0541651, -70.3011998), (45.0540572, -70.3014691), (45.054013, -70.3016562)]},
        "mixed": True,
        "trees": (8.5, 1.2), "evergreens": (.08, 1.3), "forest": (1, .96), "bare": (.5, .85), "front": 9,
        "paints": {                                                        # measured from the resort's painted map
            "pine": ((76, 118, 80), (140, 172, 112), (50, 86, 72)), "snowy": ((78, 122, 146), (142, 184, 204), (46, 88, 114)),
            "slate": ((120, 160, 190), (184, 212, 230), (86, 122, 160)), "umber": ((132, 156, 184), (190, 206, 222), (92, 118, 154)),
            "tan": ((172, 162, 160), (232, 204, 172), (112, 128, 154)), "rime": ((148, 180, 198), (202, 220, 230), (102, 138, 164)),
        },
        "alpine": [(45.0349, -70.3215), (45.0349, -70.3065), (45.0325, -70.3055), (45.0295, -70.3065), (45.0295, -70.3215)],
        "woods_fix": [(.4, [(45.0343, -70.3190), (45.0343, -70.3085), (45.0325, -70.3078), (45.0317, -70.3105), (45.0317, -70.3190)])],
        "fast_lifts": {"Whiffletree", "Sugarloaf SuperQuad", "Bucksaw Express"},
        "village": True, "widths": True, "heights": 2, "layout": True, "margin": 650, "foreground": 2100, "backdrop": 700,
        "way_levels": {198538959: "mid", 198997269: "easy", 198987684: "mid", 263540988: "mid", 961456430: "mid", 1356016980: "mid", 137782843: "easy", 1510197452: "expert", 137918272: ("expert", "hard"),
                       # Golden Road, Logging Road, and Rough Cut, Kennebec and Little Androscoggin Glades: the map only shades
                       # their area as double black, so these are from the resort's mountain report
                       1510195777: "expert", 1510195787: "mid", 1510195785: "mid", 1510195781: "hard", 1510195782: "hard"},
        "levels": {"The Landing": "easy"},
        "skip_ways": {770748719, 372778061, 770748721, 137779427},         # outlines of the sidecountry, and the tubing park's carpet
        "glades": {"Kickback", "Broccoli Garden", "Blueberry's Grove", "Rookie River", "Lower Rookie River", "Boomscooter", "Skid Road"},
        "stops": {"Snubber Egress", 263540987},                    # at Winter Brook Lane; at the condos
    },
    "snowbird": {
        "name": "Snowbird",
        "place": "Snowbird, Utah",
        "bbox": (40.545, -111.695, 40.595, -111.615),
        "bearing": 167, "mixed": {"White Diamonds"},
        # checked against the resort's 2026-27 map, and its own list of trails
        "rename": {
            "Almony Chutes": "Alimony Chutes", "Niagra": "Niagara", "Path To Paradise": "Path to Paradise", "Dick Bass Highway": "Bass Highway",
            "Get Serious Chute #1": "Get Serious Chutes", "Get Serious Chute #2": "Get Serious Chutes", "Get Serious Chute #3": "Get Serious Chutes",
            "Upper Mini Miners' Camp": "Mini Miners' Camp", "Lower Mini Miners' Camp": "Mini Miners' Camp", "West 2nd Short": "W. 2nd Short",
            "West 2nd South Long": "W. 2nd Long", "West 2nd South On-Ramp": "W. 2nd S. On-Ramp", "Lautrenoe": "Roger's Run",
            "Pearly Gates": "Lower Tiger Tail", "Mount Baldy Trail": "High Baldy Traverse", "Peruvian Gulch Trail": "Chip's Run/Phone 3 Road",
            "Peruvian Gulch Road": "Upper Chip's Run", "Condo & Bypass Rd. Parking Access": "Condo & By-Pass Rd. Parking Access",
            "Mid-Gad Lift": "Mid-Gad", "Chickadee Lift": "Chickadee",
            # not on the resort's map
            "Gad Valley Road": "", "Big Emma": "", "Big Mountain Trail": "", "Cirque Trail": "", "High Ridge 3": "", "Round the World Traverse": "",
            "Bookends Bowl Return Road": "", "Figure 8 Gully": "", "Sugarloaf Connector": "",
        },
        # stretches OSM names after the summer roads
        "ways": {994105786: "Roger's Run", 994105790: "Fluffy Bunny", 976837160: "Easy Street", 10126153: "Upper Big Emma", 1037396996: "Chip's Bypass",
                 557342084: "Chip's Access", 978281033: "", 261414384: ""},
        "split": {
            557341964: (40.56805, -111.66691, "Lower Tiger Tail"),                       # where Ted's Bowl turns off
            557342052: (40.55471, -111.65346, "Knucklehead Traverse", "Road to Provo"),  # at Rasta Chutes
            776844954: (40.56902, -111.66966, "Mushroom Land", "Thunder Bowl"),          # Thunder Bowl comes back to Exit Gully
            266494881: (40.56902, -111.66966, "Exit Gully", ""),
            557341960: (40.56699, -111.67203, "", "High Saddle"),
        },
        # Creek Road, Road to Provo and Who Dunnit follow OSM's roads; the rest are only on the resort's map: placed by eye
        "add": [("Creek Road", "easy", [(40.58174, -111.65298), (40.58132, -111.65459), (40.5811, -111.65481), (40.58034, -111.65519), (40.57973, -111.65655), (40.57954, -111.65722), (40.57952, -111.65887)]),
                ("Creek Road", "easy", [(40.57948, -111.65802), (40.57903, -111.65886), (40.57892, -111.66053), (40.57898, -111.66125), (40.57917, -111.66182), (40.57905, -111.66231), (40.57892, -111.66269), (40.57889, -111.66474), (40.57867, -111.66516), (40.57832, -111.66553), (40.57795, -111.6664)]),
                ("Road to Provo", "advanced", [(40.55868, -111.64588), (40.55621, -111.64752), (40.55536, -111.64838), (40.5549, -111.64909), (40.55436, -111.65005), (40.55439, -111.65091)]),
                ("Who Dunnit", "intermediate", [(40.5757, -111.64726), (40.57591, -111.64709), (40.57613, -111.64655), (40.57636, -111.64641), (40.57746, -111.6466), (40.57812, -111.64688), (40.57838, -111.64688), (40.57835, -111.64699), (40.57803, -111.64717), (40.57801, -111.64728), (40.57999, -111.64848), (40.58036, -111.64842), (40.58085, -111.64801), (40.58298, -111.64759)]),
                ("Old Hollywood", "advanced", [(40.57509, -111.65829), (40.57593, -111.65882), (40.57659, -111.65931), (40.57692, -111.65979), (40.57773, -111.66038), (40.57843, -111.66091), (40.5791, -111.66159)]),
                ("Old Same Place", "advanced", [(40.57613, -111.65499), (40.57666, -111.65538), (40.57722, -111.65577), (40.57777, -111.65611), (40.57832, -111.65646)]),
                ("Gad Gully", "advanced", [(40.56821, -111.66195), (40.56884, -111.66249), (40.56952, -111.6631), (40.57015, -111.66371), (40.57083, -111.66439)]),
                ("Chickadee Chutes", "easy", [(40.58132, -111.65625), (40.58195, -111.65632), (40.58262, -111.65605), (40.58326, -111.6555)]),
                ("Mozzarella Bowl", "advanced", [(40.57206, -111.66679)])],
        "levels": {**dict.fromkeys(["Rothman Way", "Lazy Susan", "Tiny Tiger", "W. 2nd S. On-Ramp"], "mid"), "Upper Mach Schnell": "expert",
                   "Chickadee": "easy"},
        "way_levels": {261414384: "easy"},
        "skip_ways": {10130257, 10136602, 10140309, 129898822, 137670512, 232716841, 256078977, 257809595, 257809596, 257809597, 564162179,
                      564198993, 564198994, 564198995, 564198996, 564198997, 564198998, 564198999, 564199000, 564199001, 564199002, 564199003,
                      564199004, 564199005, 564199007, 564199008, 564199009, 564199010, 564199011, 564199012, 564199013, 564199014, 564199015,
                      564199016, 564199017, 564199018, 564199019, 564199020, 564199021, 564199022, 564199025, 564199027, 564199029, 564199030,
                      564199031, 564199032, 564199033, 564199034, 564199035, 564199036, 564199037, 564199038, 564199039, 564199040, 564199041,
                      564199042, 564199049, 564199050, 564199051, 564199052, 564199053, 564199054, 564199055, 564199057, 564199058, 770892103,
                      770892104, 770892105, 770892106, 770892107, 770892108, 770892109, 770892110, 770892111, 770892112, 776839632, 776839634,
                      776839635, 776839638, 776839639, 776839651, 776839652, 776839653, 776839654, 776839655, 776839656, 776839657, 776839658,
                      776839659, 776839660, 776839661, 776839662, 776839663, 776839664, 776839665, 776839666, 776839667, 776839668, 776839669,
                      776839670, 776839671, 776839672, 776839673, 776839674, 776839675, 776839676, 776839677, 776839678, 776844940, 776844968,
                      967124132, 967124133, 967124134, 967124135, 967124136, 973195478, 976562095, 978281030, 978281031, 978281034, 1096815995,
                      1246996010, 1304917769, 1304972257, 1304972258, 1335849267, 1335849268, 1335849272, 1335849274, 1335849275, 1335849276,
                      1335849278, 1335849279, 1335849280, 1335849281, 1336352540, 1336352541, 1336684445, 1336684447, 1336684451, 1374872808,
                      1378431437, 1380440281, 1382646253, 1384709506, 1464462043, 1484014891, 1593164407, 1593164408},      # Alta, which touches Snowbird, the summer coaster, and outlines and links off the map
        "glades": {"Mozzarella Bowl"},
        "fast_lifts": {"Peruvian", "Gadzoom", "Gad 2", "Little Cloud"},
        "trees": (8.5, 1.15), "evergreens": (.9, 1), "forest": (1, 1), "bare": (.15, .85), "front": 8,
        "paints": {                                                        # measured from the resort's painted map: all evergreens, dark green below and strong blue above
            "pine": ((74, 112, 108), (142, 176, 158), (34, 64, 70)), "snowy": ((70, 126, 164), (146, 192, 218), (36, 74, 104)),
            "tan": ((124, 142, 122), (192, 200, 168), (62, 86, 84)), "umber": ((92, 126, 116), (160, 188, 168), (46, 74, 76)),
            "slate": ((84, 132, 160), (152, 192, 212), (44, 78, 102)), "rime": ((112, 160, 190), (182, 212, 230), (64, 104, 134)),
        },
        "stone": ((52, 66, 84), (148, 172, 190)),
        "relief": True, "widths": True, "heights": 2, "layout": True, "margin": 850, "foreground": 1900, "backdrop": 700, "true_lifts": True, "fine": 2,
        "village": [(40.565, -111.690, 40.592, -111.6567), (40.5814, -111.6567, 40.592, -111.6475), (40.565, -111.6567, 40.5808, -111.6475), (40.5595, -111.648, 40.565, -111.642), (40.5615, -111.665, 40.575, -111.650)],       # leaves out the stations over the ridge, and the tram's own building
        "parking": [[(40.57902, -111.66702), (40.57942, -111.66702), (40.57952, -111.66680), (40.57959, -111.66635), (40.57931, -111.66600), (40.57917, -111.66660)],
                    [(40.57857, -111.66740), (40.57884, -111.66722), (40.57891, -111.66680), (40.57900, -111.66550), (40.57885, -111.66555), (40.57859, -111.66595)],
                    [(40.58044, -111.66160), (40.58047, -111.66075), (40.58050, -111.66010), (40.58009, -111.66012), (40.58009, -111.66060), (40.58012, -111.66135)],
                    [(40.58149, -111.65770), (40.58149, -111.65745), (40.57985, -111.65865), (40.57990, -111.65890)],
                    [(40.58375, -111.65373), (40.58417, -111.65320), (40.58479, -111.65270), (40.58479, -111.65252), (40.58463, -111.65254), (40.58411, -111.65290), (40.58369, -111.65360)]],       # traced from USGS aerial photos; OSM has only the roads inside them
        # the far side of the canyon rises toward the viewer and would hide the road and lodges
        "near_side": (.3, [(40.5752, -111.6863), (40.5762, -111.6789), (40.5789, -111.6752), (40.5782, -111.6712), (40.5784, -111.6692), (40.5798, -111.6672),
                           (40.5803, -111.6650), (40.5809, -111.6628), (40.5816, -111.6602), (40.5824, -111.6586), (40.5837, -111.6562), (40.5854, -111.6538),
                           (40.5875, -111.6517), (40.5881, -111.6495), (40.5889, -111.6472), (40.5890, -111.6451), (40.5893, -111.6417), (40.5904, -111.6360)]),
        # the far side of Hidden Peak, which the resort's map also draws on its own, seen from low in the east-southeast, and cut off at the ridge. The rib in front of Ski Patrol Gully is pressed down, or it would hide the run
        "inset": {"name": "mineral-basin", "title": "Mineral Basin", "at": (30, 25), "across": 900, "detail": 2.04, "bearing": 292, "view": (.4, 1.0), "crest": 250,
                  "margin": 120, "foreground": 900, "backdrop": 900, "room": (120, 45), "layout": False, "near_side": (.3, [(40.56511, -111.63004), (40.56439, -111.63004), (40.56415, -111.62999), (40.56404, -111.62988), (40.56398, -111.62968), (40.56392, -111.62958),
                                    (40.56352, -111.6292), (40.56309, -111.62884), (40.56282, -111.62876), (40.56193, -111.62868), (40.56177, -111.62872), (40.56162, -111.6288),
                                    (40.56109, -111.62954), (40.56075, -111.62989), (40.56052, -111.63004), (40.56006, -111.63014), (40.55937, -111.63023), (40.55918, -111.63025),
                                    (40.55907, -111.63021), (40.55833, -111.62938), (40.55826, -111.62933), (40.55817, -111.62932), (40.55758, -111.62948), (40.55736, -111.62958),
                                    (40.55717, -111.62979), (40.55703, -111.63014), (40.55703, -111.63097), (40.55709, -111.63203), (40.55716, -111.63355), (40.55713, -111.63417),
                                    (40.55711, -111.63431), (40.5571, -111.63434)]),
                  "fast_lifts": {"Mineral Basin", "Baldy"},
                  "tops": {"Little Cloud"},              # it drops straight away behind the ridge
                  "ridge": ((40.5669, -111.6325), (40.5610, -111.6452)),       # from Mount Baldy up to the tram
                  "only": {"Mineral Basin", "Baldy", "Path to Paradise", "White Diamonds", "Silver Dipper", "Nash Flora Lode", "Blue By You", "Lone Star",
                           "High Stakes", "Not Quite Corn", "Double Down", "49er Gully", "Chamonix Bowl", "Chamonix Chutes", "Livin' the Dream",
                           "Claim Jumper", "Luckey Boy", "Bird's Nest", "Ski Patrol Gully", "Tail Feathers", "Split Rock Gully", "Bassanova", "Lupine Loop",
                           "Fossil Chutes", "Limber Pines", "Gheen Gully", "Niagara", "Junior's Powder Paradise", "Bookends Traverse", "Bookends Bowl",
                           "Bookmark Gully", "The Endoras", "Richie's Run", "Altar Bowl", "Alimony Chutes",
                           557341970, 557341981, 557341983, 776844963, 776844958, 1317044106}},
        "stops": {"Condo & By-Pass Rd. Parking Access"},             # at the condos on Blackjack Road
    },
    "burke": {
        "name": "Burke Mountain",
        "place": "East Burke, Vermont",
        "bbox": (44.555, -71.940, 44.608, -71.870),
        "bearing": 150,
        "rename": {"Boarder Line": "Boarderline", "Enchanted Forest Glade": "Enchanted Forest", "Learning area": "Learning Area",
                   "DH Trail": "East Bowl", "Camptown": "East Bowl", "CCC Road": "The Jungle",
                   "Toll Road": "Deer Run",                # its name in winter
                   "Camper's Carry": ""},                                    # not on the resort's map
        "ways": {1267453997: "Deer Run", 1267454000: "", 1480330993: "", 1479835624: "", 1480330990: "East Bowl", 235763924: "The Jungle", 235763931: "Ledges", 235763928: "Upper Bear Den", 1267454023: "Deer Run",
                 1479835622: "Midway", 1479733706: "Midway", 1479835625: ""},
        "levels": {"Learning Area": "easy"},
        # not in OSM: Dashney Mile is a clear cut in the tree heights; Jester follows the bike trail of that name, as on the resort's map.
        # Progression Park is left out: the map marks it with only a symbol
        "add": [("Dashney Mile", "freeride", [(44.58119, -71.90485), (44.58152, -71.90509), (44.58193, -71.90521), (44.58246, -71.90525),
                                              (44.58287, -71.90565), (44.58320, -71.90628), (44.58364, -71.90676), (44.58407, -71.90699),
                                              (44.58441, -71.90723), (44.58460, -71.90756), (44.58491, -71.90789), (44.58521, -71.90812),
                                              (44.58545, -71.90841), (44.58578, -71.90883), (44.58619, -71.90916), (44.58649, -71.90944),
                                              (44.58684, -71.90974)]),
                ("Jester", "freeride", [(44.58113, -71.90480), (44.58125, -71.90556), (44.58149, -71.90598), (44.58187, -71.90632),
                                        (44.58222, -71.90672), (44.58242, -71.90694), (44.58245, -71.90783), (44.58236, -71.90834),
                                        (44.58246, -71.90894), (44.58265, -71.90938), (44.58296, -71.90961), (44.58320, -71.90972),
                                        (44.58324, -71.90991), (44.58303, -71.91041), (44.58304, -71.91063), (44.58328, -71.91093),
                                        (44.58362, -71.91113), (44.58403, -71.91129), (44.58405, -71.91141), (44.58370, -71.91151),
                                        (44.58372, -71.91160), (44.58417, -71.91183), (44.58437, -71.91201), (44.58458, -71.91205)])],
        # outlines of glades that also have a line, and the yard by the Sherburne lodge
        "skip_ways": {101671668, 1364288642, 1364288646, 1479419843, 1479419847, 1479419852, 1479673098, 1479865486, 1479865491,
                      1480336668, 1480336671, 1480336674, 1479865482},
        "glades": set(),
        "trees": (9, 1.15), "evergreens": (.62, .8), "forest": (.95, .93), "bare": (.93, 1.25), "front": 9,
        "paints": {                                                        # measured from the resort's painted map
            "pine": ((112, 140, 102), (152, 176, 138), (80, 104, 76)), "snowy": ((132, 152, 124), (206, 218, 200), (92, 112, 90)),
            "tan": ((150, 146, 116), (188, 184, 154), (112, 108, 86)), "umber": ((134, 126, 98), (172, 164, 134), (100, 94, 74)),
            "slate": ((140, 152, 122), (178, 190, 160), (104, 116, 92)), "rime": ((172, 184, 164), (222, 232, 218), (128, 142, 122))},
        "village": True, "true_lifts": True, "widths": True, "heights": 2, "camera": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "fast_lifts": {"Mid-Burke Express", "Sherburne Express"},
    },
    "revelstoke": {
        "name": "Revelstoke Mountain Resort",
        "place": "Revelstoke, British Columbia",
        "bbox": (50.918, -118.195, 50.985, -118.065),
        "bearing": 115,
        # checked against the resort's map, which writes "Devil's Club - Upper"
        "rename": {"Blowdown": "Coursier Way", "Simmer Down": "Gunnarsen Trail", "Greely Trail": "Greely Bowl", "Jalapeno": "Jalapeño",
                   "Kill The Banker": "Kill the Banker", "Separate Reality": "Separate Reality Bowl", "The Ripper Connector": "Ripper Connector",
                   "Snow Rodeo (Lower)": "Lower Snow Rodeo", "The Last Spike (Lower)": "Lower Last Spike",
                   "The Ripper": "Ripper", "The Stoke": "Stoke", "Revelation Gondola - Lower": "Revelation Gondola Lower", "Revelation Gondola - Upper": "Revelation Gondola Upper"},
        "ways": {373396460: "Upper Last Spike", 373396461: "Upper Last Spike", 373396459: "Upper Last Spike", 373396458: "Middle Last Spike", 1284770130: "Lower Last Spike",
                 373396437: "Upper Devil's Club", 373396436: "Middle Devil's Club", 373396438: "Lower Devil's Club",
                 373396457: "Upper Snow Rodeo", 137286058: "Middle Snow Rodeo", 392716053: "3 Bears", 1221046154: "Cupcake"},
        "split": {373396452: (50.9593, -118.1243, "Middle Pitch Black", "Upper Pitch Black"),              # at Last Spike, where the other runs change too
                  373396442: (50.9550, -118.1169, "Fast Fred's"),                                          # at Devil's Club: black above, blue below
                  373396434: [(50.96476, -118.10960, "Critical Path"), (50.96660, -118.12200, "Critical Path")],         # black down to Greenhorn, and again below Last Spike
                  914279230: (50.96628, -118.10818, "Stay Hungry"),                                        # Pyromania ends where it meets Stay Hungry
                  1317062106: (50.97020, -118.09928, "Sweet Spot"),                                        # on to the Ripper from 3 Bears
                  392716048: (50.97615, -118.09765, "Big Woody"),                                          # from the end of Greely Bowl
                  392716049: (50.97615, -118.09765, "")},
        "extend": {914279229: [(50.96628, -118.10818)]},                   # OSM stops 60 m short of the rest of Stay Hungry
        "levels": {"Downtowner": "easy", "Bread & Butter": "hard", "Denver Dollars": "hard", "Feller Buncher": "mid", "Metal Health": "hard",
                   "Brake Check": "hard", "Parachute": "expert", "Drop In": "expert", "3 Bears": "expert"},
        "mixed": {"Critical Path", "Fast Fred's"},
        "way_levels": {373396434: ("hard", "mid", "hard"), 373396443: "hard", 373396442: ("hard", "mid")},
        "add": [                                                           # on the resort's map only as a name: placed by eye
            ("Tasty Glades", "advanced", [(50.96594, -118.1148)]), ("Critical Path Glades", "advanced", [(50.9625, -118.1330)]),
            ("Conifers of Gnarnia Glades", "advanced", [(50.9635, -118.1420)]), ("Aspen Glades", "advanced", [(50.9533, -118.1405)]),
            ("Glades of Glory", "advanced", [(50.98128, -118.1107)]), ("Powder Monkey Glades", "advanced", [(50.98222, -118.10478)]),
            ("Top 40 Glades", "advanced", [(50.97942, -118.09835)]), ("Back 40 Glades", "advanced", [(50.98346, -118.09662)]),
            ("Lower Back Glades", "advanced", [(50.98626, -118.10206)]),
            ("Beauty Glades", "advanced", [(50.9763, -118.0932)]),         # OSM has its outline, but most of that is past the inset's border
            ("Gnome Zone", "freeride", [(50.96482, -118.11955), (50.96532, -118.11855), (50.96594, -118.11846), (50.96635, -118.11927), (50.96629, -118.12014), (50.96629, -118.12105)]),
        ],
        "skip_ways": {1148726652, 1148726653, *range(1317761505, 1317761520), 1317761521, 1317761523},       # backcountry south of the boundary, and an outline that isn't on the resort's map
        "glades": set(), "runs": {"Big Woody", "Jalapeño", "Vertigo Ridge", "Separate Reality Bowl"},
        "fast_lifts": {"Stoke", "Ripper"},
        "trees": (9, 1.15), "evergreens": (.5, 1), "forest": (1, 1), "bare": (.3, .8), "front": 8,
        "paints": {                                                        # measured from the resort's painted map: lavender hardwoods and gray-green evergreens below, strong blue above
            "pine": ((82, 106, 98), (136, 158, 142), (46, 66, 68)), "snowy": ((72, 120, 168), (142, 180, 212), (38, 72, 122)),
            "tan": ((152, 156, 152), (200, 202, 184), (108, 114, 126)), "umber": ((134, 138, 126), (182, 184, 162), (92, 98, 98)),
            "slate": ((146, 158, 186), (196, 205, 222), (106, 116, 148)), "rime": ((112, 152, 194), (178, 204, 228), (68, 102, 152)),
        },
        "stone": ((46, 58, 104), (152, 172, 206)),
        "relief": True, "widths": True, "heights": 2, "camera": True, "margin": 500, "foreground": 1900, "backdrop": 700, "village": True, "true_lifts": True,
        "skyline": [(51.0004, -118.1043), (50.9953, -118.1073), (50.9927, -118.1088), (50.9905, -118.1058), (50.9892, -118.0994), (50.9881, -118.0955), (50.9858, -118.0929),
                    (50.9843, -118.0919), (50.9831, -118.0922), (50.9814, -118.0923), (50.9796, -118.0925), (50.9780, -118.0923), (50.9761, -118.0906), (50.9741, -118.0892),
                    (50.9719, -118.0887), (50.9696, -118.0886), (50.9673, -118.0891), (50.9654, -118.0903), (50.9649, -118.0883), (50.9636, -118.0881), (50.9620, -118.0892),
                    (50.9604, -118.0891), (50.9584, -118.0880), (50.9565, -118.0863), (50.9546, -118.0845), (50.9515, -118.0829), (50.9473, -118.0814)],       # where the ground ends: the resort's map shows no hill behind Big Woody, and nothing higher than Mt. Mackenzie
        "behind": (.4, [(51.0005, -118.1038), (50.9954, -118.1068), (50.9928, -118.1083), (50.9906, -118.1053), (50.9893, -118.0989), (50.9882, -118.0951), (50.9859, -118.0924),
                    (50.9844, -118.0914), (50.9832, -118.0917), (50.9812, -118.0931), (50.9795, -118.0942), (50.9776, -118.0956), (50.9763, -118.0961), (50.9746, -118.0986),
                    (50.9731, -118.1002), (50.9716, -118.1010), (50.9701, -118.1024), (50.9687, -118.1036), (50.9679, -118.1023), (50.9660, -118.1004), (50.9645, -118.0990),
                    (50.9646, -118.0962), (50.9651, -118.0918), (50.9653, -118.0890), (50.9651, -118.0878), (50.9637, -118.0876), (50.9610, -118.0864), (50.9592, -118.0841),
                    (50.9573, -118.0799), (50.9565, -118.0756), (50.9552, -118.0708), (50.9538, -118.0693), (50.9503, -118.0673)]),       # the true ridge, behind Ripper's runs and along the top of North Bowl: the hill across the valley is hazy, so the ridge stands out
        # the far side, which the resort's map also draws on its own, seen from the north
        "inset": {"name": "north-bowl", "title": "North Bowl", "at": (40, 1270), "across": 1000, "low": True, "beam": False, "detail": 2.25, "bearing": 172, "view": (.32, 1.05),
                  "margin": 130, "foreground": 500, "backdrop": 500, "room": (120, 45), "layout": False, "fast_lifts": set(),
                  "only": {"Greely Bowl", "Gracias Ridge", "Powder Assault", "Discipline", "Mania", "Drop In", "Sweet Spot", "3 Bears", "Unlimited Assets",
                           "Meet the Neighbours", "Brake Check", "Parachute", "Monkey Bars", "added Beauty Glades", 1317062106, 392716049},
                  "both": {"Big Woody", "Downtowner", "Sally Alley", "Chopper", "Coursier Way"}, "within": (50.9620, -118.1065, 50.9785, -118.0885), "deep": 60,
                  "also": {"Greely Bowl", "Gracias Ridge", "Powder Assault", "3 Bears", "Monkey Bars", "added Beauty Glades", 392716049}},       # not those right behind Vertigo Ridge
    },
    # DRAFT, paused 2026-12-31: not in index.html, and not to be added until there are accurate heights for the slopes. The national
    # (HRDEM) and provincial (LidarBC) laser surveys only cover the valley floor here. The town's "Contours 2m" cover both mountains, but
    # the export on its portal failed that day: https://portal-rmow.opendata.arcgis.com/datasets/55c9439f414b46edb2323349dbc4da81_2
    # Its server refuses scripts, so download it in a browser, or ask the municipality for the file. The builder can't read contours yet.
    # Done: names and ratings, from the resort's 2026-27 map (drop that season's Whistler Bowl closure). To do: Pumpkin Way, T-Bar Bowl,
    # Snow Cross and Grey Line, which aren't in OSM; the camera; insets for Symphony, 7th Heaven and Blackcomb Glacier (the builder and the
    # game only take one inset so far); trees, rock, widths and village; facts, lifts, photos and acres (8,171); the test in the game.
    "whistler": {
        "draft": True,
        "name": "Whistler Blackcomb",
        "place": "Whistler, British Columbia",
        "bbox": (50.020, -123.015, 50.140, -122.835),
        "bearing": 140,
        # checked against the resort's 2026-27 map, without that season's closures
        "rename": {"Adagio - Lower": "Adagio", "Adagio - Middle": "Adagio", "Adagio - Upper": "Adagio", "Bear Cub - Lower": "Bear Cub", "Bear Cub - Upper": "Bear Cub",
                   "Blue Line": "Blueline", "Camel Hump Center": "Camel Humps", "Camel Hump East": "Camel Humps", "Camel Hump West": "Camel Humps",
                   "Come a Long": "Come-a-Long", "Cougar Chutes": "Cougar Chute", "Crabapple - Lower": "Crabapple", "Crabapple - Middle": "Crabapple",
                   "Crabapple - Upper": "Crabapple", "Dave Murray Downhill - Upper": "Upper Dave Murray Downhill", "Diamond Centre": "Diamond Bowl",
                   "Doom": "Doom & Gloom", "Gloom": "Doom & Gloom", "GS Run": "G.S.", "Garnet Bowl Center": "Garnet Bowl", "Garnet Bowl Left": "Garnet Bowl",
                   "Garnet Bowl Right": "Garnet Bowl", "Gear Jammer - Upper": "Gear Jammer", "Horseshoe 1": "Harmony Horseshoes", "Horseshoe 3": "Harmony Horseshoes",
                   "Horseshoe 4": "Harmony Horseshoes", "Horseshoe 5": "Harmony Horseshoes", "Horseshoe 6": "Harmony Horseshoes", "Horseshoe 7": "Harmony Horseshoes",
                   "Horseshoe 8": "Harmony Horseshoes", "Jeff's Ode To Joy": "Jeff's Ode to Joy", "Jersey Cream wall": "Jersey Cream Wall",
                   "Lower Kadenwood Trail": "Kadenwood Trail", "Krummholtz": "Krummholz", "Lower McConkey's": "McConkey's", "Upper McConkeys": "McConkey's",
                   "Olympic - Lower": "Lower Olympic", "Olympic - Upper": "Upper Olympic", "Upper Straight Shot": "Straight Shot",
                   "Lower Straight Shot": "Straight Shot", "Mainline - Upper": "Mainline", "Mainline - Lower": "Mainline", "Matthew's Traverse": "Mathews Traverse",
                   "Main Flute Bowl": "Flute Bowl", "Pony Trail - Lower": "Pony Trail", "Pony Trail - Middle": "Pony Trail", "Pony Trail - Upper": "Pony Trail",
                   "Rock N'Roll - Lower": "Rock'n'Roll", "Rock N'Roll - Upper": "Rock'n'Roll", "Ross's Gold": "Ross' Gold", "Secret Bowl Run": "Secret Chute",
                   "Seppo's - Upper": "Seppo's", "Seppo's - Lower": "Seppo's", "Stephan's Chute": "Stefan's Chute", "Sylvain / Big Bang": "Sylvain",
                   "Twist and Shout": "Twist & Shout", "West Cirque (CLOSED FOR 2027)": "West Cirque", "Whistler Bowl (CLOSED FOR 2027)": "Whistler Bowl",
                   "Blackcomb Terrain Park Expert Zone": "Highest Level", "Blackcomb Terrain Park Intermediate Zone": "Choker Park",
                   "Chipmunk": "Bobcat and Chipmunk Park", "Harmony 6 Express Chairlift": "Harmony 6 Express", "Fitzsimmons Express": "Fitzsimmons 8 Express",
                   "T-Bar 2": "T-Bar"},
        "ways": {88149190: "Glissando", 88149199: "Glissando", 1173784968: "Glissando", 1173097988: "West Ridge"},
        "levels": {**dict.fromkeys(["Choker Park", "Highest Level", "Bobcat and Chipmunk Park"], "park"), **dict.fromkeys(["Glissando Glades", "Staccato Glades", "Big Easy"], "mid"), **dict.fromkeys(["Stoker Bumps", "Harmony Horseshoes", "Secret Bowl", "Brownlie Basin", "Grey Zone", "Lakeside Bowl", "Boomer Bowl", "Glacier Bowl", "Surprise", "West Bowl", "Bagel Bowl", "Bernie's Bumps"], "hard"), **dict.fromkeys(["Flute Bowl", "North Flute Bowl", "Jersey Cream Bowl"], "expert")},
        "mixed": {"Glacier Road", "Straight Shot", "Seppo's", "Mainline"},
        "skip_ways": {29166974, 33198825, 33198963, 33199482, 33199488, 33199489, 33205312, 33206720, 33211814, 33211821, 33211824, 39993407, 39993424, 45884513, 48083117,
                      48083475, 48109141, 48109143, 48109145, 48109149, 48269890, 48269892, 48269894, 48269903, 48270132, 48427915, 48427920, 88149200, 88149204, 88149205,
                      89546305, 89773878, 89867182, 89867187, 89867191, 119113246, 140799449, 161731776, 255941579, 255941586, 255941587, 256649287, 256649289, 256649290,
                      256649295, 256756536, 256756547, 256756553, 257662664, 257662666, 257662671, 257662673, 257662677, 258340146, 258340150, 258340151, 258340158,
                      258340162, 292816606, 358301720, 358301724, 399343498, 399343702, 399343703, 460133633, 460133634, 461517644, 472098498, 475429936, 541465876,
                      549056436, 549056437, 682523542, 691542074, 867166528, 867166533, 867166535, 870601787, 872802940, 872802942, 872802945, 907544482, 1026133893,
                      1026135203, 1131098056, 1134582535, 1134582536, 1134582537, 1134582540, 1165388780, 1165388781, 1165412130, 1165666439, 1165666440, 1165666441,
                      1165666442, 1165666444, 1165666445, 1165666979, 1165993371, 1165993372, 1166014968, 1166014969, 1166014970, 1166014971, 1166014972, 1166014973,
                      1166014974, 1166014975, 1166014976, 1166014977, 1166014980, 1166123091, 1166123092, 1166123093, 1166123094, 1166216592, 1166216597, 1166216600,
                      1166216601, 1166216602, 1166216603, 1167250470, 1167250473, 1167250474, 1167250476, 1167250482, 1167250483, 1167250484, 1167250485, 1167250486,
                      1167250487, 1167250489, 1167351957, 1167351958, 1167351959, 1167464204, 1167536714, 1167536715, 1167536716, 1167536718, 1167536719, 1167536720,
                      1167540638, 1167540639, 1167540640, 1167540641, 1167569202, 1167569203, 1167569204, 1167611274, 1167611275, 1167611276, 1167625639, 1167657603,
                      1167657604, 1167657605, 1167657606, 1167657608, 1167657609, 1167657610, 1167657611, 1167657612, 1167657613, 1167657614, 1167657615, 1167657616,
                      1167734532, 1167734533, 1167734534, 1167734538, 1167734546, 1167734548, 1167734549, 1167734550, 1167852426, 1167852428, 1167852429, 1167852430,
                      1167852433, 1167852435, 1167852436, 1167979545, 1167979546, 1167979548, 1167979549, 1167979550, 1168161543, 1168161545, 1168288204, 1168288206,
                      1168288207, 1168288208, 1168288211, 1168288212, 1168288213, 1168288214, 1168308419, 1168308420, 1168308423, 1168308424, 1168308425, 1168308427,
                      1168416170, 1168536529, 1168800863, 1168800864, 1168800865, 1168800866, 1168981495, 1168981498, 1169010444, 1169013703, 1169013704, 1169045311,
                      1169045312, 1169045315, 1169100343, 1169134352, 1169134354, 1169134355, 1169134356, 1169134357, 1169196244, 1169196246, 1169196247, 1169324286,
                      1169374206, 1169399411, 1169399412, 1169399415, 1169399416, 1170012743, 1170354180, 1170354183, 1170354184, 1170437171, 1170437172, 1170437174,
                      1170437175, 1170955038, 1170996713, 1170996714, 1170996715, 1171004994, 1171004995, 1171004996, 1171004997, 1171034218, 1171034219, 1171034220,
                      1171034221, 1171042574, 1171231667, 1171231668, 1171275219, 1171275220, 1171275221, 1171275223, 1171275224, 1171275225, 1171275226, 1171275227,
                      1171275230, 1171282952, 1171437760, 1171437762, 1171599256, 1171599257, 1171599258, 1171599259, 1171599260, 1171599263, 1171652506, 1171706120,
                      1171706121, 1171762180, 1171890549, 1171890550, 1171890551, 1171890552, 1171890553, 1171890554, 1171890555, 1171890556, 1171890557, 1171890558,
                      1171890559, 1171896985, 1171902554, 1171902555, 1171902556, 1172204650, 1172283802, 1172437885, 1172437886, 1172466799, 1172466800, 1173053290,
                      1173053291, 1173053293, 1173097989, 1173097990, 1173097991, 1173568020, 1173568026, 1173683951, 1173683952, 1173683953, 1173683955, 1173683956,
                      1173683959, 1173683962, 1173684344, 1173700832, 1173784967, 1173784971, 1173817555, 1173817557, 1173817560, 1173817561, 1173817562, 1173817563,
                      1173817564, 1173817566, 1173967997, 1173968000, 1173968002, 1173968003, 1173968653, 1174175613, 1174175614, 1174175615, 1174175616, 1174175619,
                      1174287409, 1174287410, 1174287411, 1174287414, 1174287415, 1174287416, 1174287420, 1174287424, 1174298885, 1174558467, 1174558468, 1174558469,
                      1174567117, 1174567118, 1174567319, 1174679542, 1174825717, 1174825718, 1174825719, 1174825720, 1174890338, 1174890339, 1174890340, 1174890341,
                      1174906004, 1174906007, 1174906009, 1174906010, 1174906011, 1174906012, 1175040270, 1175040272, 1175320138, 1175509008, 1175782806, 1175905508,
                      1220272181, 1236006087, 1250600112, 1250603183, 1250603184, 1250603185, 1250603186, 1250670053, 1250670054, 1250670056, 1250670057, 1250670058,
                      1250670059, 1251510655, 1251510656, 1267565410, 1283258162, 1283258163, 1283258164, 1283295164, 1283355239, 1283358048, 1283617113, 1284102314,
                      1284102315, 1284115403, 1284115404, 1284115405, 1284115407, 1284115408, 1285937715, 1285937717, 1286255434, 1286626996, 1286626997, 1286626998,
                      1304534124, 1309126743, 1310685815, 1311085658, 1311153318, 1311369659, 1311397768, 1311397770, 1311506223, 1311556788, 1313757401, 1314261352,
                      1314261353, 1314261358, 1314901289, 1314901290, 1314901292, 1314921766, 1314921767, 1314921768, 1314921769, 1314921770, 1314921772, 1314947333,
                      1314954221, 1314954222, 1314954223, 1314954224, 1314954225, 1314954226, 1314954228, 1314954229, 1314954230, 1315104858, 1315204063, 1315204064,
                      1315333668, 1315438781, 1315438782, 1315438783, 1315546516, 1315546518, 1315546519, 1315626393, 1315733311, 1315887725, 1315937945, 1315937947,
                      1316162630, 1316221530, 1316221531, 1317958680, 1319372385, 1319372386, 1319372387, 1320158224, 1320158225, 1323298990, 1323298991, 1326383164,
                      1326383807, 1326383808, 1327736526, 1354986263, 1354986264, 1365978295, 1373017250, 1378911269, 1378911270, 1378911271, 1378912727, 1378912728,
                      1378912729, 1378912730, 1378912919, 1379000414, 1379000415, 1383532838, 1482734758, 1587021124},       # the hundreds of chutes, shortcuts and outlines in OSM that the resort's map doesn't show
        "glades": {"Everglades", "Log Jam", "Arthur's Choice", "Rider's Revenge", "Bark Sandwich", "Gnarly Knots", "Renegade", "Little Cub", "So Sweet",
                   "Yard Sale", "Watch Out", "Where's Joe", "Raptor's Ride", "Outer Limits", "Glissando Glades", "Staccato Glades", "The Glades"},
    },
    "nubsnob": {
        "name": "Nub's Nob",
        "place": "Harbor Springs, Michigan",
        "bbox": (45.455, -84.918, 45.485, -84.880),
        "bearing": 126,                                      # the saved camera was set by hand, not searched: from the resort's own angle, 92, the Red Lift looks flat
        "taller": (1.6, 280),                                # a low hill: at its true height, The Ridge seemed to climb
        # checked against the resort's two maps, of the front and of the south side with Pintail Peak
        "rename": {"Foo-foo Land": "Foo-Foo Land", "Goosebumps": "Goose Bumps", "Jane O. Trail": "One Moore", "Outback Jack Glades": "Outback Jack Glade",
                   "Powerline Glades": "Powerline Glade",
                   "Both views": ("Pleasant View", "Panda Land")},      # one clearing, which the resort's map gives both names: counts as either
        "ways": {778607652: "JB Arena", 778607651: "JB Arena Rope Tow"},
        "split": {778607678: (45.46610, -84.90401, "Both views")},          # at the Orange Lift
        "levels": {"Goose Bumps": "hard"},
        "skip_ways": set(),
        "glades": set(),
        "trees": (7.6, 1.2), "evergreens": (.24, .3), "forest": (1, .9), "bare": (.95, 1.4), "front": 9,
        "paints": {                                                        # measured from the resort's painted map: tan and olive-gray hardwoods, soft green evergreens
            "pine": ((82, 107, 83), (118, 139, 117), (58, 80, 62)), "snowy": ((118, 139, 117), (163, 183, 161), (82, 107, 83)),
            "tan": ((161, 156, 138), (190, 188, 172), (124, 121, 104)), "umber": ((142, 135, 119), (178, 172, 155), (108, 100, 86)),
            "slate": ((146, 151, 130), (188, 192, 171), (105, 112, 92)), "rime": ((188, 192, 175), (217, 222, 212), (150, 156, 140))},
        "clumps": [                                                        # the islands of trees on the front, traced from the tree heights
            [(45.46962, -84.90099), (45.47011, -84.90067), (45.47048, -84.90062), (45.47071, -84.90051), (45.47101, -84.90073), (45.47122, -84.90147), (45.47127, -84.90190), (45.47137, -84.90179), (45.47132, -84.90115), (45.47104, -84.90041), (45.47078, -84.90017), (45.47041, -84.90035), (45.47011, -84.90051), (45.46974, -84.90078)],     # Birch Run and Smooth Sailing
            [(45.47095, -84.90265), (45.47097, -84.90233), (45.47048, -84.90201), (45.47011, -84.90181), (45.46996, -84.90185), (45.47003, -84.90211), (45.47048, -84.90254)],     # Smooth Sailing and Valley
            [(45.46982, -84.90331), (45.46985, -84.90307), (45.46944, -84.90275), (45.46921, -84.90275), (45.46921, -84.90297), (45.46959, -84.90329)],     # the Green Lift
            [(45.46959, -84.90238), (45.46966, -84.90217), (45.46929, -84.90201), (45.46884, -84.90179), (45.46861, -84.90185), (45.46869, -84.90206), (45.46914, -84.90227)],     # Smokey and Valley
            [(45.46884, -84.90297), (45.46887, -84.90281), (45.46854, -84.90259), (45.46843, -84.90270), (45.46854, -84.90291)],     # Scarface
            [(45.46801, -84.90099), (45.46850, -84.90067), (45.46846, -84.90051), (45.46786, -84.90067), (45.46779, -84.90094)],     # the top of the Red Lift
            [(45.46779, -84.90211), (45.46764, -84.90169), (45.46727, -84.90142), (45.46700, -84.90142), (45.46712, -84.90158), (45.46749, -84.90185)],     # Cat Track
        ],
        "parking": [[(45.47300, -84.90560), (45.47183, -84.90570), (45.47180, -84.90430), (45.47247, -84.90420), (45.47240, -84.90310), (45.47272, -84.90305), (45.47283, -84.90410), (45.47305, -84.90525)]],      # around the aisles in OSM
        "skip_roads": {1311861429, 1311861430, 1311861432, 1311867493, 1311867496, 1311867497, 1351020862, 1351020863, 1351020864, 354082290, 354082291},      # snowcat tracks, and the walk by the lodge
        "village": True, "true_lifts": True, "widths": True, "heights": 2, "camera": True, "margin": 500, "foreground": 1900, "backdrop": 700,
        "fast_lifts": set(),
    },
    "solitude": {
        "name": "Solitude Mountain Resort",
        "place": "Solitude, Utah",
        "bbox": (40.590, -111.625, 40.632, -111.575),
        "bearing": 195,
        # checked against the resort's 2026-27 map
        "rename": {
            "Altabird": "Alta Bird", "Boundry Chutes": "Boundary Chutes", "Challanger": "Challenger", "Headwall Forrest": "Headwall Forest", "Home Run": "Homerun",
            "Honeycomb Canyon Trail": "Honeycomb Return Trail", "Memorial chutes": "Memorial Chutes", "Prince Of Wales": "Prince of Wales", "Scree slope": "Scree Slope",
            "Serenity/F.I.S.": "Serenity", "Solbright": "SolBright", "Wood Lawn": "Woodlawn", "Powderhorn 2": "Powderhorn II",
        },
        "mixed": {"Tude-Dudes", "Inspiration", "Rumble", "Grumble", "Stumble", "Serenity"},
        # only a label on the resort's map: an estimate, down the fall line of Evergreen Peak's northwest face
        "add": [("Evergreen Chutes", "expert", [(40.6017, -111.5973), (40.6022, -111.5981), (40.6027, -111.5988), (40.6032, -111.5994), (40.6035, -111.5998)])],
        "levels": {"Black Bess Chutes": "expert", "Honeycomb Chutes": "expert"},
        "runs": {"Gary's Glade"},
        "skip_ways": {                                # Brighton and Alta, which both touch Solitude, and outlines of chutes that OSM also has as lines
            10125436, 44478908, 137706709, 137706711, 137706712, 137706713, 137706718, 159534650, 422522331, 422522332, 422522333,
            422522334, 422522337, 422522339, 422522340, 422663201, 422663203, 422664875, 422672271, 422672279, 422672285,
            422672290, 422672291, 422675138, 422675139, 422675140, 422675142, 422675144, 422675145, 422675147, 422675149,
            422675153, 422675154, 422678579, 422678580, 422678582, 422678584, 422679154, 422679156, 422679158, 422679160,
            911054093, 911054094, 911054095, 911054097, 976859155, 1047704530, 1047704531, 1047704550, 1125771402, 1125771403,
            1304551685, 1304551686, 1304551701, 1304551702, 1304965831, 1304965834, 1304965837, 1305299819, 1305299850,
            1305308266, 1305308268, 1305308275, 1305308276, 1305308277, 1305308278, 1305308310, 1305308311, 1305318972,
            1305318973, 1305318974, 1305318976, 1305318977, 1305318994, 1305318995, 1305318996, 1305323423, 1305362514, 1362476844,
        },
        "fast_lifts": {"Eagle Express", "Summit Express", "Apex Express", "Moonbeam Express"},
        "trees": (8.5, 1.15), "evergreens": (.62, 1), "forest": (1, 1), "bare": (.3, .95), "front": 8,
        "paints": {                                                        # measured from the resort's painted map: dark green evergreens, bluer above, and golden aspens low down
            "pine": ((62, 102, 98), (122, 158, 138), (28, 56, 58)), "snowy": ((74, 116, 134), (142, 180, 194), (36, 68, 86)),
            "tan": ((172, 166, 120), (214, 206, 160), (112, 116, 92)), "umber": ((146, 144, 110), (190, 186, 148), (92, 100, 86)),
            "slate": ((106, 140, 146), (160, 190, 196), (60, 92, 104)), "rime": ((126, 166, 192), (190, 214, 230), (72, 108, 136)),
        },
        "stone": ((42, 54, 72), (150, 176, 196)),
        "relief": True, "widths": True, "heights": 2, "true_lifts": True, "village": (40.6145, -111.6045, 40.630, -111.585),
        "skip_roads": {684299601, 1088874111},          # the work road to the Roundhouse: only loose bits of it would show
        "parking": [[(40.62339, -111.59641), (40.62335, -111.5965), (40.62362, -111.59766), (40.62383, -111.59823), (40.62468, -111.60029), (40.62497, -111.6001),
                     (40.62416, -111.598), (40.62396, -111.59748)]],                   # the Moonbeam lot, around the lanes OSM has inside it
        "stops": {"Evening Star", "Scree Slope", "Evergreen Chutes"},                  # you climb or traverse to their tops
        "camera": True, "margin": 700, "foreground": 1900, "backdrop": 700, "crest": 150,
        "glades": {"Headwall Forest", "Black Forest", "Dead Tree", "Queen Bess"},
    },
}

FINISHED = [mid for mid, cfg in MOUNTAINS.items() if not cfg.get("draft")]     # a draft is only built or checked when named
