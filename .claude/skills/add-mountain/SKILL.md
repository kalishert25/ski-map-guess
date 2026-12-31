---
name: add-mountain
description: Add a new ski mountain to the Name That Trail game, or check and correct an existing one against the resort's trail map. Use this whenever the user names a ski area to add ("add Hunter", "can you do Killington next?"), pastes or attaches a resort trail map, says a trail is missing, misnamed, misrated or in the wrong place, says a trail is too wide or too narrow, or wants a mountain's forest, snow or viewing angle changed, or its Street View photos found or fixed. Covers the map builder, its settings, the cross-check, the photos for Ski-o-Guessr and Mystery mountain, and the in-game test.
---

# Add or correct a mountain

`tools/build_map.py` turns OpenStreetMap (OSM) trails and real ground heights into `maps/<id>.js` and
`maps/<id>.webp`. A new mountain is one entry in `MOUNTAINS`, in `tools/mountains.py`, plus one `<script>` tag. The other
files in `tools` are the builder: change them only when no setting does the job. The build is
the easy part. Most of the work is finding where OSM disagrees with the resort's map, because a wrong name or
rating makes the game unfair and players who know the mountain notice at once.

The build also ranks the trails (all but the glades) for the Steepest trails game, by the steepest 50 m of each one, from USGS laser heights. The
service is often busy, so a first build can take several minutes, or ten with `relief`. If it gives up, run it again: it keeps
what it has. The OSM server is busy too: after a 429 or 502, wait a little and try again.
Compare the top ten with what the resort's map and reviews call steep, and look into anything surprising.

It also writes `heights/<id>.js`, the heights along every named trail, for the Trail profiles game. `python tools/profiles.py <id>`
does only that part.

Read `references/settings.md` before editing an entry: it lists every setting and when to use it.

The helper is `python .claude/skills/add-mountain/scripts/maptool.py <command>`, run from the project folder
and called `maptool` below. Put its output images and your working files in a scratch folder, not the repo.

## 1. First build

1. Check `git status`, so you know which changes are yours.
2. In `tools/mountains.py`, add an entry with `name`, `place`, `bbox`, `bearing`, `rename: {}`, `skip_ways: set()`, `glades: set()`.
   Find the resort's coordinates and pad the box by about 1 km. `bearing` is the compass direction you look
   from base to summit; start with a guess.
3. `maptool survey <id>` downloads the data and lists every trail and lift with its OSM id, rating and ends. It
   also suggests a bearing, the average direction the lifts climb. Use that, unless the resort's map is drawn from
   another side. If the lifts climb in very different directions, the average can squeeze the trails on both flanks
   together: build with a few bearings, compare them with `maptool label`, and keep the one where trails are easiest
   to tell apart and click.
4. `python tools/build_map.py <id>` takes about 10 seconds.

Look through the survey for things that don't belong: a neighboring or abandoned ski area, removed lifts, or
links leading off to them. List those ids in `skip_ways`; left in, they also stretch the frame.

The survey leaves out ways tagged `piste:type=yes`, and the build gives no rating to ways rated `extreme`. If a well-known run is
missing or unrated, look at its tags in OSM, then use `add` or `levels`.

If OSM has few or no named trails, stop and tell the user. The game can't be built well from guesses.

## 2. Cross-check against the resort's map

Ask for the resort's trail map if the user hasn't supplied one; without it you can only tidy obvious typos, so
say the mountain is unchecked. If a resort site refuses automated requests, don't work around it. Ask the user
for the image. Use it only for comparison: it's the resort's artwork, so never copy it into the repo.

1. `maptool crop <image> <out> x0,y0,x1,y1 ...` enlarges parts of it. Zoom until you can read every name *and*
   symbol. At normal size, single and double diamonds and shared label colors are easy to misread.
2. Write what the map shows into a text file, one line per rating, listing trails that change rating from
   top to bottom under both:
   ```
   easy: Overlook, Powder Puff
   mid: Sundown, Switchback
   hard/mid: Belleayre Run
   expert: Northface
   ```
   Make this list from the picture, not from our data, or the check only confirms itself.
3. `maptool check <id> <list.txt>` reports missing names, extra names and rating differences.
4. `maptool label <id> <out> x0,y0,x1,y1 ...` draws our version with every piece named, orange dots at the ends
   and `??` for unnamed pieces. Compare it with the resort's map area by area. The list can't catch a right
   name on the wrong line, a trail stopping short, or two trails joined under one name.

Common causes, roughly by frequency:

| What you see | Fix |
|---|---|
| Spelling, abbreviation or singular/plural differs | `rename` |
| Rating differs | `levels` |
| Trail is black on top, blue below | `mixed` and `way_levels`, with `split` if one way covers both |
| Missing name, but a line runs there under a neighbor's name | `split` at the junction, or `ways` |
| Name on our map but not on theirs | `rename` to `""`: still drawn, never asked |
| Trail stops short of a junction | `extend` |
| Trail isn't in OSM at all | `add`, as an estimate: a line, or a point where the map shows only a number |

`maptool near <id> <way> <way>` gives the coordinates where two ways meet, for `split`, `extend` and `add`.

Look for a real line before adding an estimate, since a "missing" trail is often part of a longer way. For a
real gap, put both ends on existing trails and keep the middle clear of its neighbors. `add` marks the trail
"estimated position" in the game. Tell the user which trails are estimates.

Resort maps are paintings: distances and angles are distorted. Trust them for names, ratings, order and what
connects to what; trust OSM for the shape of each trail. Step 3 then matches the overall arrangement. When the two
can't be reconciled, or the picture is unreadable, leave it and tell the user rather than guessing quietly.

## 3. Find the camera

Do this for every new mountain. The picture is a true view of the ground from one spot, with only a hint of perspective, so slopes keep their
real shape. `tools/camera.py` searches for that spot: where the camera stands, which way it's turned, and its lens, seven numbers in all. It weighs how much
of the trails is in sight, how far apart they are, whether lifts that really climb look like it, and, as a nudge, how close landmarks are to where the resort's map has them, since players know the
mountain from that map. Only positions are taken from the map, never artwork. Finish step 2 first: a trail with the wrong name gives wrong landmarks.

Landmarks are optional. If the user wants the map only for names, or as inspiration, use `resort=0`. Without a resort map, or when the resort has no single picture (separate photos of each face, as at Silverton), skip 1 and 2: the search then goes by the trails alone.

1. `maptool landmarks <id> <points.txt>` lists lift ends, the outermost points and trail junctions with their
   coordinates.
2. Fill in x and y, in pixels of the *whole* resort image. Read them from enlarged crops; `crop` prints how to convert
   back. Aim for 40 or more, spread over the whole mountain. Always do the lift ends and every outermost point that is
   on the map, since those hold the edges in place. Leave blank what you can't place for certain: resort maps often
   simplify junctions, and one wrong point drags everything near it. Many points share almost the same latitude, so
   match the name too. If a lift turns partway on their map, delete its `| first end` and `| last end` text, or the
   next command assumes it is straight.
3. `maptool layout <id> <points.txt>` writes `tools/layouts/<id>.json`. In the entry, set `"camera": True` and start with
   `"margin": 500, "foreground": 1900, "backdrop": 700`. If a hill on the viewer's side of the valley would hide the base, add `near_side`; if a far peak shows up, `crest`.
4. `python tools/camera.py <id> <out.png> --save` takes about a minute. It searches from four directions, prints the best views that really differ with
   how each part of the score came out, draws them, and saves the first (`--save 2` for the second). Look at the drawing, and check:
   - *seen* should be 1, or nearly. Below .95, some run is behind a ridge.
   - *lifts* is how much the lifts seem to climb: 1 is all of them. Flat transfer lifts, tiny beginner lifts and lifts up the far side don't count. Well below .8, look for one that seems flat.
   - *off* is how far landmarks are from the resort's map, as a share of its width. .03 is close; above .08, look for misread landmarks first. If they're right, a larger number only means the view differs from the resort's, which is fine when it looks better.
   - *clear space*: change `size` in the layout file, and search again, until there are about 130 px over the ridge and under the trails.
   - Not happy with the view? Say what counts more: `seen=8 resort=2.5` on the command line tries it, and `"camera": {"seen": 8, "resort": 2.5}` in the entry keeps it.
     `Search.TASTE` in `camera.py` lists every part, with the limits on perspective and slope. Keep perspective slight: the user wants a view that's nearly flat.
5. Build, and compare with `maptool compare <id> <image> <out.png>`: the trails should be arranged alike, with clear space on every side.

**Small nudges.** If a few runs still lie on top of each other, or a landmark everyone knows is clearly off, add `"nudge": [.5, 25]` to the layout file: it moves
landmarks half the way to the resort's places, and none by more than 25 px. It needs landmarks. Leave it out when the view is good without, as at Alta, and don't go past 40 px.

**One crowded spot.** Runs that fan out from one lift on a gentle slope can pile up whatever the camera does. Add `"widen": [[[lat, lon], [lat, lon], 300, 1.8]]` to the
layout file: along the line between those two spots, usually the lift's ends, it draws the ground 1.8 times wider, easing off to nothing 300 px to each side. Give the end
where the runs meet first, usually the lift's top: the widening grows from there. The ridge keeps its true height. The lift stays
straight and the rest of the picture doesn't move. Keep it under 2.2, or the picture folds, and use it on one or two spots at most.

**Runs drawn on top of each other.** Runs that follow a ridge, seen edge-on, can share one line, and widening can't part them. Add `"aside": {"No Names": 20}` to the layout file to draw
a run that many pixels lower between its ends, with its clearing. Its real place still counts for steepness and height profiles. Up to about 20 px, and only for runs that overlap.

### The old way: bending the picture

Most mountains made before this bend the ground to the resort map's arrangement, with `"layout": True`. That stretches slopes, so use it for a new mountain only if the
user asks, or if the artist moved whole areas and no camera shows the runs apart. For a mountain already in the game, ask before moving it to a camera:
players have learned the old picture. After steps 1 and 2 above:

1. `maptool layout <id> <points.txt>` writes `tools/layouts/<id>.json`. In the entry, set `"layout": True` and
   start with `"margin": 500, "foreground": 1900, "backdrop": 700`, because the bend needs spare terrain on all sides.
   Then run `maptool angle <id>`: it finds the `bearing` from which the real ground looks most like the resort's map. Unless yours is
   within a point or so of the best, change it before going on. The bend can hide a bad angle: at 38° off, Sugarloaf's landmarks still
   fitted, but only by dragging the whole mountain sideways. A new angle can bring a far-off peak into view, so check the skyline.
2. Build, then read what it prints:
   - *landmarks off*: about 20 px on average is normal. Recheck the worst ones on the resort's map and fix or blank
     the misread ones, then repeat from 1. A correct point can still be off where the artist squeezed an area.
   - *folded over*: must be 0.0%. If it isn't, two landmarks near each other are probably swapped or misread.
     If they're all read correctly, the artist really did swap two areas (Gore's Burnt Ridge): shift the landmarks
     there a little at a time, sharing the change between them, until the fold is gone.
   - *runs under a lift: moved up to N px*: lifts are drawn straight, so runs that follow one on the ground are moved
     back under it. Above about 80 px the runs beside it get squeezed. Check the landmarks along that lift, and if the
     resort's map draws it with a bend, list its name in `"turns": [...]` in the layout file.
   - *trails that run off the picture*: add a landmark at their far end, or give more room (below).
3. `maptool compare <id> <image> <out.png>` puts the resort's map above ours. Check that the trails sit alike, the
   ridge runs a little above the lift tops, there is clear space on every side, and no ground looks smeared.

Tune in the JSON file; `layout` keeps these when you run it again. `size` is the picture, `shift` moves everything
(more room at the left or top), `scale` stretches it, and `ridge` lists x, the height of the ridge line, and where the
trails begin below it. `keep` is how much of the resort map's arrangement to follow, from 1 (all, unless you set it) to 0 (the ground's
true shape). When open slopes look stretched into streaks, lower it (`.5` for Loveland) and set `ridge` close to where the ridge then
falls by itself, or to `[]` to leave the ridge alone. A height of `null` leaves it alone on that stretch only: Big Sky's
ridge is lowered on the left, where flat land behind it stood up like a wall. `keep` can also change from left to right, as `[[x on the resort's map, how much], ...]`: Gore
is bent fully around its summit and hardly at Burnt Ridge. The trails move, so check that they still sit much as on the resort's map.

A lift that no run follows, such as a gondola passing over many of them, can pull runs it only crosses into a tangle. If `maptool label`
shows one, list the lift in `"over": [...]` in the layout file.

If the resort's map has an inset for a side that faces away, give ours one too, with `inset`. Leave room for it: move the mountain down with
`shift`, raise `size` to match, and check that the inset covers no trail. Then check `lifts in both views` in the build's output: at least two
lift tops should link the views. Open the inset in the game and check that it's sharp and its runs can be clicked.

After every build, read the lines that start with `check:`. Each names a trail end that looks wrong: it stops in the woods, or leads only to
trails that do. Every trail should lead to the border, the skyline, the top or bottom of a lift, open snow, a glade, or another trail that
does. Look each one up in OSM and on the resort's map, then `extend` it, clear the trees between, or, in an inset, add the trail it goes on as to
`both` (the line names the ones it joins). Never invent a connection: list a run that really ends there in `stops`.

## 4. Match the look

The user wants every new mountain painted like its resort's own map, trees and rock both, without having to ask. Mountains already
in the game keep their look unless the user says otherwise.

- **Trees:** use the brush-stroke woods, `bare` (or `painted` with `strokes` for autumn colors), never the plain olive and brown ones.
  Crop a few patches of forest from the resort's map, from the base, halfway up and the top, and group each patch's pixels into about
  five colors. Enter them as `paints`, and set `evergreens`, `pines` and the range of `bare` to where its artist painted evergreens,
  hardwoods and frost. Don't take the lightest group for a tree: that's snow showing between them.
- **Rock:** measure it the same way and set `stone`, when the mountain needs `relief`. If the map shows almost none, use the photos.
- Put a crop of the resort's map beside the same place on ours to compare, and show the user both. Easy-to-see trails come first: where
  the artwork's colors would hide the lines, soften them and say so. Without a resort map, go by photos.

The defaults give a sparse forest and pale snow that no finished mountain uses as is, so expect to set at least
`trees`. Look at the finished image and at the existing mountains. Aim for continuous woods with the runs reading as
lighter strips, and a tree mix like the resort's map. The user has cared most about one thing here: trails must
stay easy to see. Bright specks of snow between trees and pale trees both compete with the lines, while a forest
that is too dark swallows the black runs. Spacing depends on scale and angle, so numbers don't carry over from
another mountain. To tune, build two or three variants in scratch copies and compare them with trails drawn on.

Then check for cliffs, on every mountain. `maptool cliffs <id>` lists how much ground is steeper than 45°, from laser heights, and
the trails beside it. Compare with the resort's map and photos of the faces.

- **Rock walls, couloirs or chutes:** set `"relief": True`. It carves the ground from laser heights, so chutes are really cut
  in, with rock where it's steep and snow in the hollows. Never paint rock on by hand: it looks like a texture lying on the snow.
- **Too little or too much rock** next to the photos: adjust `rocky`.
- **Streaked or squashed cliffs under the ridge:** the layout is pressing too much ground into the space above the trails. When
  it's bad, the build leaves that ground out and says so. If it still shows, give the ridge more room in the layout file's `ridge`.
- **None:** leave `relief` off, and say in the report that you checked.

The black runs must still be easy to follow where they cross dark rock. Moving a finished mountain to `relief` shifts its trails by a
few pixels and changes its look, so show the user before and after.

Set `"widths": True` for every new mountain, once the trails themselves are settled in step 2. Without it every run is
cleared 46 m wide; with it, the build measures each trail's real width every 10 m from public tree-height data and saves
it in `tools/widths/<id>.json`. After building, check:

- **Hidden trails.** The build prints the ones that trees hide in the data. They get 20 m, a guess, so tell the user.
- **Large open patches.** Usually a real clearing where several runs meet. Compare with the resort's map before
  changing one.
- **Wrong widths.** Edit the numbers in the file, metres to the left and right of each point. Rebuilding keeps them.
- **Later changes to a trail.** The file is only measured once. If you change a trail's `split`, `extend` or `add`
  afterwards, delete its piece from the file so it's measured again, but not pieces someone edited by hand without asking.

Then add the base area: set `"village": True`, which draws the resort's real buildings, roads, parking, ponds and lift
towers from OSM. Do this for every new mountain, since it makes the picture look like a place people know. They're part
of the picture and can't block clicks, but they can hide a trail from view. Search the web
for which chairs are high-speed (detachable) and list them in `fast_lifts`, so their terminals look right. After building, check:

- **Coverage.** The build prints how many buildings it drew and their names. Compare with the lodges on the resort's
  map. If a main lodge is missing, OSM doesn't have it: tell the user rather than inventing one. With almost no
  buildings, keep the setting anyway, as the lift towers and stations still help.
- **Trails.** Zoom in on the base. Every run should still be easy to follow to its end, and no road should pass for one.
- **Open base.** The builder only clears trees around trails, lifts, roads and buildings, so it can fill open snow at the
  bottom with woods and cut one side of the mountain off from the other. Follow the base from end to end on the resort's
  map: wherever you can ski across there, you should be able to in ours. Open the gaps with `clear`, but don't empty the
  area: put back the tree clumps their map shows with `clumps`. The tree heights in `tools/cache/<id>.trees.png` (read them
  with `widths.Trees`) show where trees really stand. Where the two disagree about a way through, follow the resort's map.
- **Surroundings.** A town beside the resort is fine at the edge of the picture. If it draws attention away from the
  trails, give `village` a box around the resort instead of `True`.

Mountains already in the game without buildings stay that way unless the user asks.

## 5. Add it to the game and test

1. Add `<script src="maps/<id>.js"></script>` beside the others in `index.html`. Its `place` must end with the state, like
   "Stowe, Vermont": the menus group mountains by region, and the two daily games give the region, then the state, as hints. If the
   state isn't in `REGIONS` in `game.js`, add it to a region, or it gets a group of its own.
2. Add the mountain to `famous.js`, which gives it a Famous round. Each trail comes with a fun fact, shown once it's
   placed: how it got its name, how it was cut, a race or something that happened there. Look for up to 10 of the runs
   people know it for, or 15 on a really big mountain, and search the web for their stories. Leave out any trail
   without a story you can source; a fact about how steep or popular it is doesn't count. Write one to three short
   sentences in your own words, with the source in the comment after it, and skip details sources disagree on. A name
   covers its Upper and Lower pieces, so write "Goat", not "Upper Goat". Tell the user which well-known runs you left out
   and which facts rest on one weak source. If the mountain already has a list, the user may have edited it: ask before
   changing it. With no facts at all, leave the mountain out of the file; it just won't have a Famous round.
   Do the same for its lifts in `lifts.js`, which **Name the lifts** uses: type, opening year, maker, size and a sourced fun
   fact for each. Lift Blog has a table of current and removed lifts for most mountains. Leave out what you can't source.
3. Find Street View photos with `python tools/find_views.py <id>`, which takes about two minutes, then build again. It also
   saves the share of the runs with a photo in `coverage.js`, which sorts Ski-o-Guessr's mountains and gives each its tier there; for a mountain
   without photos too, run it with `--coverage`. Do this once the
   trails and layout are settled. It needs the user's private key in `lookup-key.txt`: if that's missing, skip this step and say so.
   Never print the key or commit it. With 5 photos the mountain joins **Ski-o-Guessr**, and with 5 whose labels can't name the place
   it joins **Mystery mountain**; both happen by themselves. With fewer it stays out of them, which is normal: most small mountains
   have none. See "Street View photos" in `references/settings.md` for how to check them.
   For **Head to head**, add the mountain's published skiable acres and average yearly snowfall, with the sources, to `ACRES` and `SNOW` in
   `tools/stats.py` and run it. For snowfall, use the resort's own figure, not a total of its snow reports, which is much lower. Use `None` when sources disagree by much. Its other figures come from the maps and heights.
4. If you changed the builder itself, and not only `mountains.py`, run `maptool against HEAD`. It builds each mountain with the
   committed builder and with yours, from the same downloads, and confirms the pictures and trails are identical, which matters
   because they're already checked. `maptool regress <id>` compares with the maps in the game instead, so it also reports a
   mountain as changed when OSM or an image library has changed since.
   Both list each mountain's `check:` lines under its result, and `against` marks those your builder adds as new. Look into the new ones.
5. Serve the folder (the `trail-game` entry in `.claude/launch.json`, or `python -m http.server 8137`), reload
   without cache, and run `scripts/round-test.js` in the page. It plays every trail on every mountain (or every lift, if you open `#lifts` first) by clicking
   its middle; each `missed` list should be empty, and so should `unknown`, which lists famous
   names that aren't on the map. It doesn't save scores. Never clear localStorage: the leaderboard there belongs to the user.
6. Take screenshots of a round and of **Show all names**, and check the console for errors.
7. Check that the mountain is under the right region in the menus. If it has photos, open `#guessr`, pick it and play a photo: it
   should load, and the pin should land on the run it names. Before playing anything in the page yourself, run
   `Storage.prototype.setItem = () => {}` there, so you don't save scores or use up the user's daily guesses. Don't tell the user
   today's answer to `#daily` or `#mystery`. Adding a mountain changes the order of both, so today's puzzle may change too.

## 6. Report

Say how many trails there are, what you corrected, which positions are estimates, which trails you picked as famous, and
what you couldn't settle. Say how many photos it has and which photo games it's in. Say which steps you skipped, and why.
Don't commit unless asked; when you do, include `tools/mountains.py`, both map files (and an inset's picture), `heights/<id>.js`, its files in `tools/layouts`,
`tools/widths` and `tools/views`, `famous.js`, `lifts.js`, `coverage.js`, `stats.js`, `tools/stats.py` and `index.html`.
