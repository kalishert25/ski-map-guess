# Mountain settings

Each entry in `MOUNTAINS` (`tools/mountains.py`). Coordinates are `(lat, lon)`. Trail names in every setting except
`rename`'s keys are the final, corrected ones. Read existing entries for working examples.

## Required

| Setting | Meaning |
|---|---|
| `name`, `place` | Shown in the menu, e.g. "Belleayre Mountain", "Highmount, New York". `place` must end with the state, which sets the region and the daily hints |
| `bbox` | `(south, west, north, east)` |
| `bearing` | Compass direction you look, base to summit |
| `rename` | `{OSM name: correct name}`, for trails and lifts. `""` keeps it drawn but unnamed. Never use `""` as the OSM name: it matches everything without a name. To name one unnamed lift or trail, use `ways` |
| `skip_ways` | OSM ids to leave out entirely, trails or lifts |
| `glades` | Names to treat as glades when neither the name nor OSM says so |
| `draft` | Optional. `True` for a mountain that isn't in the game yet: checks and tools that go through every mountain skip it, and it stays out of `stats.js`. Naming it still works. Delete the line when it's finished |

The download is cached as `tools/cache/<id>.osm.json`. After changing `bbox`, delete that one file, or the old
area is used again.

## Trails

| Setting | Meaning |
|---|---|
| `ways` | `{id: name}` renames one piece. A tuple of names means trails share that stretch |
| `split` | `{id: (lat, lon, second name)}` or `(lat, lon, second name, first name)`. "Second" is the part after the cut, in the way's own direction (see `survey`). A list of these, in order, cuts it into more parts |
| `extend` | `{id: [(lat, lon), ...]}` adds points after the way's last point |
| `begin` | `{id: [(lat, lon), ...]}` replaces the way's start: these points, then the way from where the last of them meets it. For a trail that begins somewhere else on the resort's map |
| `add` | `[(name, difficulty, [(lat, lon), ...])]` for trails missing from OSM. With a single `(lat, lon)` it's drawn as a point, for a glade the resort's map marks with only a number; give those with no "Glade" in the name in `glades`. Difficulty is OSM's word: `easy`, `intermediate`, `advanced`, `expert`, `freeride` (park) |
| `add_lifts` | `[(name, kind, [(lat, lon), ...])]` for lifts missing from OSM, from the bottom up, with a point for each tower. Kind is OSM's word: `chair_lift`, `gondola`, `platter`, `t-bar`, `rope_tow`. Look first for a way tagged `abandoned:aerialway` or `disused:aerialway`, which the download leaves out. Ask before adding a lift that no longer runs |
| `levels` | `{name: level}` sets a whole trail: `easy`, `mid`, `mid2` (double blue), `hard`, `expert` (double black), `triple` (triple black), `park` |
| `mixed` | `True` draws each piece in its own rating, and the hint gives both. A set of names does so for just those trails |
| `way_levels` | `{id: level}`, or `{id: (first, second, ...)}` for a split way |
| `parks` | `True` also downloads terrain parks that OSM tags `piste:type=snow_park`, which are left out otherwise. They keep their OSM rating, so set `park` in `way_levels` or `levels`. Delete `<id>.osm.json` after changing it. Used by Mountain Creek |
| `runs` | Names that contain "Glade" but are ordinary runs |
| `slides` | Off-piste names, always expert, played with the glades |
| `extras` | Wording of the glades checkbox, e.g. "glades and slides" |

Things that catch people out:

- Pieces that end up with one name become one trail, and any piece counts as correct in the game. The trail's
  rating is that of most of its length, unless `levels` sets it.
- Don't use `ways` and `split` on the same id: `ways` is applied afterwards and would rename both halves.
- With `mixed`, a piece's own rating beats `levels` (for the trails it names, if it's a set). Correct pieces through `way_levels`.
- OSM `advanced` is a single black diamond (`hard`), `expert` a double. `extreme` comes out unrated: set it in `levels`.
- `add` marks a trail "estimated position", even when its points are OSM's own.

## Look

| Setting | Meaning | Default |
|---|---|---|
| `trees` | `(spacing, size)`; lower spacing is denser | `(19, 1)` |
| `evergreens` | Share of evergreens at the `(base, top)` | `(.25, .75)` |
| `forest` | Brightness of `(trees, snow under them)` | `(1, 1)` |
| `painted` | `(rust to mauve, mauve to frost)`, shares of the height where the hardwoods change color, like a resort map painted with autumn woods below and frosted ones above. `(.34, .58)` for Butternut. The colors are `PAINTED` in `art.py` | off: olive and brown |
| `strokes` | `True` draws the `painted` woods in the upright brush strokes of `bare`, in the same colors. Strokes cover less than the plain shapes, so make the trees about a fifth larger in `trees`. On for Butternut | off |
| `bare` | `(from, to)`, shares of the height where frost begins and where it covers everything. Winter woods in upright brush strokes, like a hand-painted trail map: tan and slate hardwoods without leaves, soft green evergreens, blue shadows. `(.6, .95)` for Okemo. The colors are `BARE` in `art.py` | off: olive and brown |
| `pines` | `[[(lat, lon), ...], ...]` outlines of stands with almost only evergreens, such as solid green blocks on the resort's map | none |
| `snow` | 0 to 1, how much to brighten shaded snow. Not used with `relief` | `0` |
| `view` | `(ground depth, height)`. Raise the second, lower the first, for a steeper, more head-on mountain | `(.56, 1.10)` |
| `margin` | Metres around the trails | `330` |
| `foreground`, `backdrop` | Metres of terrain in front of the base and behind the top | from `margin` |
| `taller` | `(times, metres)`: draws the ground that many times taller, measured from that height, about the lowest trail. For a low hill, where a flat run heading away from the viewer seems to climb and lifts look flat. Look from lower down too, about 26°, then check that no run is hidden by a bulge. Steepness, profiles and distances still use the real ground. `(1.6, 280)` for Nub's Nob | off |
| `near_side` | `(share, [(lat, lon), ...])` for a base in a narrow valley, whose hill on the viewer's side would hide the road and lodges. The line follows the valley road; ground nearer the viewer keeps only that share of its height above it. `.3` for Alta. It also stops roads from being drawn where a nearer hill hides them | off |
| `village` | `True` draws the real buildings, roads, parking, ponds and lift towers from OSM. Public roads are drawn whole, even across open snow; trees keep their trunks off them, though treetops may overlap; a highway that goes into a tunnel gets a concrete entrance where it does; paths, tracks and driveways are left out, unless a track or driveway joins two roads with no other connection. Service roads stop where they follow a run, but not where they only cross it. `(south, west, north, east)` draws buildings, roads, parking and ponds only in that box, or in any of a list of boxes; lifts are always drawn. A lodge in the way of a lift terminal is moved to the nearest spot clear of trails, roads and other buildings, a shed is left out, and a lift ending inside a very large lodge loses its terminal instead; the build prints what it moved and left out. Buildings are drawn 10% larger than life (`LARGER` in `build_map.py`) and roads wider than they are. Where they would overlap, the building goes back towards its real size and moves up to 24 px, away from the road and its neighbors, and a crowded street is drawn as narrow as a lane. Buildings that share a wall stay joined. The build prints how many it moved, and any spots `still tight`, which are worth a look. Cached as `<id>.scene.json`: delete it after changing `bbox`. Standard for new mountains | off |
| `skip_roads` | `{way id, ...}` roads to leave out, such as work roads whose loose ends show between the runs high on the mountain | none |
| `parking` | `[[(lat, lon), ...], ...]` outlines of parking lots missing from OSM, or that it has only as a point. Trace them from an aerial photo. To join a lot to a road, put that edge on the middle of the road. Needs `village` |
| `whole_roads` | `{way id, ...}` service roads to draw even where they follow a run, such as the only road to a lodge. Check that it can't be taken for a trail |
| `clear` | `[[(lat, lon), ...], ...]` outlines of open snow to keep free of trees where no trail runs, such as a base area that joins two sides | none |
| `clumps` | Outlines like `clear`, applied after it: trees that stand in open snow or inside a trail's width, where the tree heights have them | none |
| `cuts` | `[(metres wide, [(lat, lon), ...]), ...]` strips cut through the woods that have no name on the resort's map, such as links between trails: seen in the picture, never drawn as a line or asked | none |
| `relief` | `True` carves the ground from laser heights, about every 2 m, instead of a smoothed grid: chutes and ribs are really there, lit from one side, with rock where it's steep and snow in the hollows. For mountains with cliffs, such as Silverton and Jackson Hole. Sharpening, and ending the ground behind the resort when there's a `layout`, are worked out by the build. `snow` has no effect with it. Needs laser coverage: the United States, and much of Canada north of 49° (Natural Resources Canada's HRDEM, which the builder uses there by itself) | off |
| `crest` | With `layout`: metres behind the highest trails (falling away on both sides) past which no ridge counts as the resort's. Use it when a peak beyond the resort shows up. `350` for Jackson Hole, `120` for Gore. `[((lat, lon), metres), ...]` changes it from left to right between those spots, as at Big Sky. An `inset` can have one of its own, without a `layout`: its ground then ends at the ridge, and nothing past it shows, as at Snowbird | no limit |
| `fine` | With `layout`: paints the ground this many times larger, then averages it down, so rock stays crisp when players zoom in. The picture's size stays the same. `2` for Big Sky, where one pixel covers almost 4 m; use it on a large mountain with cliffs | `1` |
| `rocky` | With `relief`: how many degrees less steep ground can be and still show rock. Higher shows more, below 0 less. `5` for Jackson Hole | `0` |
| `dusted` | With `relief`: 0 to 1, how much snow lies over the rock, leaving lighter, broken bits, for faces that are mostly snow. `.85` for Jay Peak | `0` |
| `stone` | With `relief`: the rock's color `((r, g, b) in the shade, (r, g, b) in the sun)`, matched to photos. `((46, 38, 36), (172, 146, 120))`, brown, for Alta | blue-gray |
| `woods` | Trees grow only where they really stand, on every mountain, by version 2 of the public tree heights, about 3 m a square; the runs are then cleared to their widths. The number is the share of ground under trees that counts as thick forest: lower draws more trees. Ground steeper than about 45° stays bare. Compare with an aerial photo first: shaded slopes and blocky patches in the data can pass for forest. Cached as `<id>.cover.png`: delete it after changing `bbox`, `margin`, `foreground` or `backdrop` | `.5` |
| `woods_fix` | `[(thickness, [(lat, lon), ...]), ...]` corrects `woods` inside an outline: 0 bare, about .3 scattered, 1 thick. | none |
| `alpine` | `[(lat, lon), ...]` an outline near a summit where trees are short, squat and white with frost, in clumps, growing into normal forest at the edge. Needs `layout`; the tree heights miss trees this short, so set how thick they are with `woods_fix`, about .6 | none |
| `buried` | With `alpine`: 0 to 1, how deep snow buries the short trees where they are sparse, up to only the tips. `1` or so for Jay Peak | `0` |
| `firs` | How far up the mountain, 0 to 1, only evergreens grow | never |
| `lift_turns` | `{lift name: [(lat, lon), ...]}` draws the lift's red line straight between its ends and these places, in order from its first end, instead of following every bump of the ground. The chairs, towers and cut in the picture stay as they are. Not used with a `layout`, which already draws lifts straight | follows the ground |
| `fast_lifts` | Names of the high-speed (detachable) chairs, drawn with a long enclosed terminal like the gondolas; the rest get an open bullwheel. Look each one up, as OSM doesn't say and names mislead: Whiteface's Falcon Flyer is fixed-grip. Trams need no setting: OSM marks them `cable_car`, and they get their own docks, tall towers and two large cabins | none |
| `true_lifts` | `True` draws terminals, trams and their towers close to their real size beside the houses and trees, with more detail; without it they're three or four times too long. Use it for every new mountain. Mountains finished without it keep the large ones unless the user asks | off |
| `widths` | `True` clears each trail to its real width instead of 46 m everywhere, left and right separately. The first build measures it every 10 m from a public map of tree heights and saves it in `tools/widths/<id>.json`; edit the numbers there to change a trail at any point. Only pieces missing from the file are measured, so delete one (or the file) to measure it again. The build prints trails that are hidden by trees and get 20 m. Trails are never drawn thinner than 17 px, about 35 m on a map as zoomed out as Killington, so narrow ones stay in sight; the file keeps the real width. Glades keep their own look. Tree heights are cached as `<id>.trees.png`: delete it after changing `bbox` | off |
| `heights` | `2` measures `widths` from version 2 of the tree heights, which is sharper and shows narrow or partly hidden trails better. Cached as `<id>.trees2.png`. Delete `tools/widths/<id>.json` after changing this, unless someone edited it by hand | 1 |
| `green` | `True` colors the `bare` woods in soft greens with cool frost, for a mountain with mostly evergreens. A narrow `bare` range keeps frosted and green trees from mixing into speckles. On for Gore. The colors are `GREEN` in `art.py` | off |
| `paints` | `{tree: (middle, lit side, shaded side)}`, RGB colors measured from the resort's artwork, in place of some of those of `bare`, `green` or `painted`. The trees are the keys of `BARE` and `PAINTED` in `art.py`: with `bare`, `pine` and `snowy` are evergreens low and high, `tan`, `umber` and `slate` hardwoods and `rime` frost. Standard for new mountains | the set's own |
| `glade` | Share of trees left standing in glades. When set, the snow under them is also nearly as bright as on a run. `.16` for Gore, whose close trees would otherwise hide its glades | `.45`, with shaded snow |
| `frost_ridge` | `(how much, metres)`: with `bare`, frost comes lower down near the ridge line, by this share of the height at the ridge and fading out over that distance. For a ridge that drops below where frost begins. `(.25, 600)` for Gore | off |
| `mend` | `True` grows trees over the clearings lifts really have, as thick as the woods beside them. Lifts are drawn straight, so in bent ground the real clearing curves away and the lift seems to show twice. On for Gore | off |
| `shift_woods` | With `layout`: `True` moves the real tree cover along with the runs that are moved to stay under a lift. Without it, a run moved far (the build prints how far) leaves its real clearing behind as an empty strip beside it, as Mad River's Chute did | off |
| `front` | Pixels in front of each run kept free of trees, which would stand up and hide its near side, so the line looks off center. Needs `layout`. About half a tree's height: `9` for Okemo | `0` |
| `tree_shift` | `(east, north)`, metres the tree heights lie off the map, for when cuts sit to one side of their trails all over the mountain. Check that lifts, roads and buildings agree before setting it. `(0, 12.5)` for Okemo. Delete `tools/widths/<id>.json` after changing this, unless someone edited it by hand | `(0, 0)` |
| `camera` | `True` draws the mountain as seen from the camera saved in `tools/layouts/<id>.json`, which `tools/camera.py` finds (step 3 of the skill). Its own bearing and slope replace `bearing` and `view`; the search starts from `bearing`. Lifts are drawn straight. A dictionary changes how the search weighs a view, such as `{"seen": 8, "resort": 0, "perspective": 1.05, "angle": (25, 38)}`. Standard for new mountains; use it instead of `layout`, and wherever a setting says it needs a `layout`, this will do. Not for an inset | off |
| `layout` | `True` bends the picture to the resort map's arrangement, using `tools/layouts/<id>.json` (the old way, in step 3 of the skill). Lifts are drawn straight. On most mountains from before `camera`; needs a larger `margin`, `foreground` and `backdrop` | off |
| `room` | Without a `layout`: `(metres of sky above the ground, metres of ground below the lowest trail)` | `(170, 150)` |
| `haze` | Blue air over ground that rises from behind a nearer ridge, from 0 to 1, for when the two run together in open snow. `.65` in Mt. Bachelor's inset | none |
| `behind` | `(share, [(lat, lon), ...])`: the same haze, on the main view, over everything past a ridge you trace from left to right, for a hill beyond the resort that blends into the ridge in front. `.4` for the far side of North Bowl at Revelstoke | none |
| `skyline` | `[(lat, lon), ...]`, from left to right: with `camera`, where the main view's ground ends, traced by hand, when the builder picks a ridge the resort's map doesn't. Trace real ridges, behind every run. If the shape is still off, `"pull": [[x, y, new x, new y], ...]` in the layout file bends the ground above the runs, in pixels of our picture; the runs and lifts stay where they are. Both are used at Revelstoke | none |
| `stops` | Names of trails that really do end in the woods, such as a hike out to a road, or the OSM ids of unnamed ones, so the build doesn't list them under `check:` | none |
| `inset` | A second view set into the sky, for a side of the mountain that faces away, as resorts draw it. The game shows it as a small preview that opens when clicked. A dictionary with `name` (used in file names), `title` (shown on it, but not in the daily games), `at` (pixels from the left and top), `across` (its width in pixels) and `only`, the ids or names of the trails and lifts that belong there instead of on the main view; a trail from `add` is `"added <its name>"`. It's painted `detail` times larger (2.5) into its own `maps/<id>-<name>.webp`, for when it's open. Any other setting in it replaces the mountain's own for that view: give it its own `bearing`, `margin`, `foreground` and `backdrop`, `"layout": False` and `"fast_lifts": set()`. Trails and lifts in `both` are drawn whole in the two views, and either copy counts in the games. The inset is framed around the part of those trails inside the box `within` (south, west, north, east), but they are drawn on past it: to the inset's border if they really go that far, or else to their true end or the ridge that hides them. If such a trail goes on under another name, list that one in `both` too. On the main view they stop where they enter the box `beyond`, behind its ridge. `"low": True` lets the camera search put the main view's hills behind it, for an inset over empty woods instead of the sky, as at Revelstoke. `ridge` is two (lat, lon) spots on the main view that the beam points to, for when the lifts they share don't mark the ridge. `"beam": False` leaves the beam out, as at Revelstoke. `also` names runs from `only` to draw on the main view too, where it can see the ground they're on. `"deep": 60` closes gaps in very steep faces, which show as bright curved lines: it's how many pixels are painted for each row of ground (20 with `relief`), and works outside an inset too. `tops` names lifts to show only by their top station there: one that drops straight away behind the ridge would seem to run into the snow in front, as Little Cloud did at Snowbird. Used for Morningside Park at Steamboat, and for the bowl and south face at Big Sky | none |

With an `inset`, the builder checks every lift against both views by itself. One whose end can also be seen in the other view is drawn there too, as far as
it's in sight, and fades out where it goes over the ridge. Its towers, terminals and the strip cut for it are painted there too. Those shared lift tops, and the beam from the inset to the ridge between them, show players how the
two views fit together. In **Name the lifts** either one counts. The build prints them as `lifts in both views`.

A gentle side can look flat next to the resort's inset, which often exaggerates it. Raise the second number of the inset's `view` to draw it taller:
Morningside is 1.5 times its real height. Distances and steepness in the games still come from the real ground.

Values in use: Gore `(14, 1.1)`, Whiteface `(10.5, 1.1)`, Mad River Glen `(9, 1.35)`, Plattekill `(10, 1.5)`,
Belleayre `(10.5, 1.2)` for `trees`; `forest` runs from `(.82, .87)` for dense dark woods to `(1, 1)` at Plattekill.

## Street View photos

`tools/views/<id>.json` lists the photos for **Ski-o-Guessr**, where you mark the spot on the map, and **Mystery mountain**, a daily
photo where you name the mountain. Each game needs at least 5 it can use. A photo has:

| Field | What it is |
|---|---|
| `pano` | Google's id for the photo |
| `lat`, `lon` | The nearest point on the run, from our own OSM data. Never store Google's coordinates or dates: its terms don't allow it |
| `heading` | The compass direction to face, usually downhill |
| `named` | `true` if the photo's label may say where it is, so Mystery mountain leaves it out |
| `moved` | `true` if the spot was corrected by hand, so the script keeps the row as it is |

**Finding them.** `python tools/find_views.py <id>` makes the list, then build the mountain again. It looks along every run for
Google's own photos and keeps one about every 50 m, using summer ones only where there's none in winter. Other people's are used only on
a mountain without enough of Google's, since they can be taken down. It needs a private key in `lookup-key.txt`, which only the user
can create, limited to the Street View Static API. The key in `streetview-key.js` is a different, public one, limited to the Maps
Embed API and this site.

**Building.** The build places the photos on the map and adds a grid of real ground positions, so guesses are scored by true distance.
It prints how many it placed, and leaves out any hidden behind a ridge on our map, where the right spot would score badly.

**Checking.** Look at every photo on a mountain with only a few, and a sample of about six on the others: a winter date doesn't promise
snow, and one turned out to be a hotel room. Open them with the same address as `loadPhoto` in `game.js`, from a page on the game's own
site. Show at most six at once and wait about 15 seconds, because with more the browser shows black or white squares. Add a bad photo's id
to `SKIP` in `find_views.py`, take it out of the list and build again.

**Late positions.** Photos cut from someone's helmet video can carry the position from half a minute earlier. At Alta that put one
skier's photos up to 400 m uphill of the real spot. Suspect it when many photos share one name in the corner, and check a few against
something you can place: a lift passing overhead, a station, a sharp turn. If they're late, the gap is steady in time, not distance, so
it grows with speed: measure it at two or more landmarks on each run and move the spots along the route they took. Keep `heading`, since
the photo's compass is late too. Mark the rows `moved`, leave out any you can't place, and add the name to `LATE` in `find_views.py`.

**Labels.** The script marks everything `named` except Google's own from winter, whose labels just say "Untitled". If you've seen that a
label gives nothing away, such as a photographer's name, take the mark off by hand. Running the script again keeps your edits.

**Google's rules.** Never show Street View on the same screen as our map, which is why the photo and the map take turns, and don't
cover Google's logo or the links along the bottom. The one exception, which the user chose knowing the risk to the key: `style.css` cuts off
the top 100 px of the photo, as OpenGuessr does, because the label and the "View on Google Maps" link there give the place away.
