---
name: add-mountain
description: Add a new ski mountain to the Name That Trail game, or check and correct an existing one against the resort's trail map. Use this whenever the user names a ski area to add ("add Hunter", "can you do Killington next?"), pastes or attaches a resort trail map, says a trail is missing, misnamed, misrated or in the wrong place, or wants a mountain's forest, snow or viewing angle changed. Covers the map builder, its settings, the cross-check and the in-game test.
---

# Add or correct a mountain

`tools/build_map.py` turns OpenStreetMap (OSM) trails and elevation tiles into `maps/<id>.js` and
`maps/<id>.webp`. A new mountain is one entry in its `MOUNTAINS` dict plus one `<script>` tag. The build is
the easy part. Most of the work is finding where OSM disagrees with the resort's map, because a wrong name or
rating makes the game unfair and players who know the mountain notice at once.

Read `references/settings.md` before editing an entry: it lists every setting and when to use it.

The helper is `python .claude/skills/add-mountain/scripts/maptool.py <command>`, run from the project folder
and called `maptool` below. Put its output images and your working files in a scratch folder, not the repo.

## 1. First build

1. Check `git status`, so you know which changes are yours.
2. Add an entry with `name`, `place`, `bbox`, `bearing`, `rename: {}`, `skip_ways: set()`, `glades: set()`.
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
| Trail isn't in OSM at all | `add`, as an estimate |

`maptool near <id> <way> <way>` gives the coordinates where two ways meet, for `split`, `extend` and `add`.

Look for a real line before adding an estimate, since a "missing" trail is often part of a longer way. For a
real gap, put both ends on existing trails and keep the middle clear of its neighbors. `add` marks the trail
"estimated position" in the game. Tell the user which trails are estimates.

Resort maps are paintings: distances and angles are distorted. Trust them for names, ratings, order and what
connects to what; trust OSM for shape. When the two can't be reconciled, or the picture is unreadable, leave it
and tell the user rather than guessing quietly.

## 3. Match the look

The defaults give a sparse forest and pale snow that no finished mountain uses as is, so expect to set at least
`trees`. Look at the finished image and at the existing mountains. Aim for continuous woods with the runs reading as
lighter strips, and a tree mix like the resort's map. The user has cared most about one thing here: trails must
stay easy to see. Bright specks of snow between trees and pale trees both compete with the lines, while a forest
that is too dark swallows the black runs. Spacing depends on scale and angle, so numbers don't carry over from
another mountain. To tune, build two or three variants in scratch copies and compare them with trails drawn on.

## 4. Add it to the game and test

1. Add `<script src="maps/<id>.js"></script>` beside the others in `index.html`.
2. If you changed `build_map.py` beyond the new entry, run `maptool regress <id>`. It rebuilds the other
   mountains in a temporary folder and confirms they're identical, which matters because they're already checked.
3. Serve the folder (the `trail-game` entry in `.claude/launch.json`, or `python -m http.server 8137`), reload
   without cache, and run `scripts/round-test.js` in the page. It plays every trail on every mountain by clicking
   its middle; each `missed` list should be empty. It doesn't save scores. Never clear localStorage: the
   leaderboard there belongs to the user.
4. Take screenshots of a round and of **Show all names**, and check the console for errors.

## 5. Report

Say how many trails there are, what you corrected, which positions are estimates, and what you couldn't settle.
Don't commit unless asked; when you do, include the entry, both map files and `index.html`.
