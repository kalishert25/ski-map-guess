// The lifts asked for in "Name the lifts", and what the card says about each one after it's found.
// 'Name on the map': [type, year it opened here, maker, length in feet, climb in feet, minutes to ride, fun fact].
// null: no reliable source. A name also covers its pieces on the map, such as Stage 1 and Stage 2, or Upper and Lower.
// Figures: Lift Blog's table for each mountain (liftblog.com/<mountain>), and for Vermont also newenglandskihistory.com.
// Facts come from the same two unless a source is given.
window.LIFTS = {
  gore: {
    'Northwoods Gondola': ['Gondola for 8', 1999, 'Poma', 7208, 1703, 6.6, 'When this opened in 1999, it took skiers to a whole new peak, Bear Mountain, with four new trails. The old red gondola, a four-seat Von Roll from the 1960s, went to the top of Gore instead.'], // skimag.com, Gore's Encore; Wikipedia
    'Adirondack Express': ['High-speed quad', 2014, 'Leitner-Poma', 7079, 1494, 6.4, 'The first lift up here was a double called the East Chair, said to be the longest in the East in 1964. Next came a real oddity from a company called Von Roll: a high-speed triple, the only one in the East.'], // nyskiblog.com timeline; "East Chair": a regular Gore skier
    'North Quad': ['Quad', 1997, 'Garaventa CTEC', 3750, 733, 8.3, 'The old double that it replaced was one of Gore\u2019s first lifts. It ran from 1963 to 1997. The new one has a twin: the Straight Brook Quad, up near the summit, is almost exactly the same.'],
    'Topridge Quad': ['Quad', 2025, 'Skytrac', 4037, 997, 9, 'The chairs and stations were made by Skytrac, but the towers were made by another company, Leitner-Poma. If you ski down to the bottom of this lift, riding it is the only way back out.'],
    'Village Chair': ['Triple', 2007, 'Partek', null, null, null, 'This is the beginner chair at the Ski Bowl, Gore\u2019s second base, down in town. New York\u2019s first ski tow was built there in 1935. It was a rope pulled by an old Buick, and ten rides cost a quarter.'], // stories-from-open-space.org; adirondack.net
    'Hudson Chair': ['High-speed quad', 2024, 'Leitner-Poma', 3550, 891, 3.2, 'It goes up from the Ski Bowl, an old ski area down in town that\u2019s now part of Gore. People used to get there by train. The first snow train brought 378 skiers from Schenectady in March 1934.'], // adirondack.net; stories-from-open-space.org
    'Burnt Ridge Quad': ['High-speed quad', 2008, 'Leitner-Poma', 6096, 1437, 5.5, 'This was Gore\u2019s first high-speed quad. It\u2019s built to go about 12 miles an hour, and it often runs faster than the Adirondack Express because the skiers here are more advanced.'], // running speed: a regular Gore skier
    'Sunway': ['Quad', 2020, 'Skytrac', 3232, 591, 7.2, 'The two-seat chair that used to run here had a stop halfway up, so beginners could get off early. Then a trail higher up was made easier, and nobody needed the stop anymore.'],
    'J-Bar': ['J-bar', 1963, 'Hall', 358, 35, null, 'A T-bar pulls two people at a time, but a J-bar pulls only one, so there aren\u2019t many left. This one is Gore\u2019s oldest lift that still runs. It climbs just 35 feet.'],
    'Bear Cub': ['Quad', 2023, 'Skytrac', 1914, 226, 5.5, 'This is a beginner chair. Beginners also used to have a tiny chair called Gore-E Gully, over by the trail that\u2019s now The Gully. It was from the 1960s and ran until 2008. The ride took under two minutes.'], // Gore-E Gully: Lift Blog (1966 to 2008); the state's 2002 plan says 1964. Where it was: a regular Gore skier
    'High Peaks Quad': ['Quad', 2020, 'Leitner-Poma', 3537, 902, 7.9, 'Only two chairs go up to the top of Gore, this one and Straight Brook. The old two-seater here was shortened in 1995, so it didn\u2019t go as high. The new one goes all the way up again.'],
    'Straight Brook Quad': ['Quad', 1995, 'Garaventa CTEC', 2755, 913, 6.1, 'This is the ride to The Rumor, one of Gore\u2019s steepest trails. It runs right beside the path of the old red gondola, which carried people up here until 1999.'], // Wikipedia
  },
  whiteface: {
    'Freeway': ['Double', 1978, 'Hall', 3935, 1458, 8.5, 'It opened in time for the 1980 Winter Olympics, when the ski races were held here. It\u2019s now Whiteface\u2019s oldest lift.'],
    'Cloudsplitter Gondola': ['Gondola for 8', 1999, 'Doppelmayr', 8487, 2432, 7, 'You go down for a little while in the middle of the ride up. \u201cCloud-splitter\u201d is what people say Tahawus means, an old name for Mount Marcy, New York\u2019s highest peak.'], // Wikipedia, Mount Marcy
    'Warhorse': ['Quad', 2021, 'Skytrac', 1838, 322, 4.1, 'It\u2019s named after Andrew Weibrecht, a local skier who won two Olympic medals. His nickname is Warhorse because of how hard he attacks a race course.'], // lakeplacidlegacysites.com, Jan 2022
    'Little Whiteface': ['Double', 2025, 'Skytrac', 4497, 1555, 8.2, 'There used to be two chairlifts here, side by side on the same towers. Now it\u2019s just this one.'],
    'Falcon Flyer': ['Quad', 2020, 'Skytrac', 1674, 249, 3.7, 'This is a good lift for beginners. It has a moving carpet that carries you along as the chair comes around, which makes it much easier to get on.'], // whiteface.com
    'Face Lift': ['High-speed quad', 2002, 'Doppelmayr CTEC', 6254, 1316, 6.3, 'Look down on the way up. One of the towers stands in a stream.'],
    'Summit Quad': ['Quad', 1997, 'Garaventa CTEC', 4290, 1852, 8.6, 'This one is steep. It climbs 1,852 feet, more than any other chairlift at Whiteface, and only the gondola beats it.'],
    'Lookout Mountain': ['Triple', 2008, 'Doppelmayr CTEC', 4125, 1560, 8.3, 'The hill is so rocky near the top that one tower is anchored right to the bedrock. The lift opened with three new trails of its own.'],
    'The Notch': ['High-speed quad', 2023, 'Doppelmayr', 4382, 719, 4.4, 'It turns a corner. A steep hillside was in the way, so the lift bends partway up, with one loop of cable below the turn and another above it.'],
  },
  madriver: {
    'Practice Slope Chair': ['Double', 1972, 'Mueller', 1319, 288, 2.7, 'This is the short lift for practicing near the bottom. Mad River\u2019s lifts once had a porcupine problem. In 1957, workers had to fight them off because they kept chewing the rubber on the towers.'],
    'Sunnyside Chair': ['Double', 1961, 'Mueller', 4300, 1405, null, 'Is it still the same lift? The bottom station was replaced in the 1980s, the towers and chairs in 1998, and the middle station in 2024.'],
    'Birdland Chair': ['Double', 1966, 'Mueller', 2400, 500, 4.8, 'The easier trails around it are named after birds: Duck, Robin, Wren, Lark, Loon and Partridge.'],
    'Single Chair': ['Single', 1948, 'American Steel & Wire', 5234, 1972, 8.7, 'You ride up alone. It\u2019s one of only two single chairs still running in North America, and the other is in Alaska. When this one needed rebuilding in 2007, a two-seat chair would have cost less. The skiers who own the mountain raised about $1.7 million to rebuild the single instead.'], // madriverglen.com; savingplaces.org
    'Handle Tow': ['Handle tow', null, null, 130, 22, .7, 'This is the whole ride: 130 feet long and about 40 seconds. You hold a handle and it pulls you up Callie\u2019s Corner, the spot for first-timers.'], // 2022 trail map; skiresort.info
  },
  plattekill: {
    'Sunshine Triple Chair': ['Triple', 1974, 'Hall', 2668, 844, 5.6, 'For about 50 years, a big hanging weight kept this lift\u2019s cable tight. In 2026 it was finally swapped for hydraulics.'],
    'Northface Double Chair': ['Double', 2002, 'Hall', null, null, null, 'It used to be at Belleayre, another ski area just down the road. It carried skiers to the top there until 1999.'],
  },
  belleayre: {
    'Hawk Quad': ['Quad', 1999, 'Garaventa CTEC', 3635, 945, 8.1, 'It used to be called the Tomahawk. There\u2019s a stop partway up, so you can get off early.'],
    'Overlook Quad': ['Quad', 2023, 'Doppelmayr', 3412, 896, 7.6, 'Belleayre\u2019s lifts used to have numbers instead of names. The chair here was just called Lift 7.'],
    'Belleayre Express': ['High-speed quad', 2006, 'Doppelmayr CTEC', 5196, 1138, 5.2, 'New York\u2019s first chairlift ran on the upper part of this route. It was a single chair that opened in January 1950. Hundreds of people rode it for free on the first day, even though there wasn\u2019t enough snow to ski.'], // nyskiblog.com, The History of Belleayre Ski Center; route: belleayre.com history, Lift Blog comments
    'Lightning Quad': ['Quad', 2019, 'Doppelmayr', 3512, 447, 7.8, 'Don\u2019t let the name fool you. Lightning takes almost eight minutes to climb 447 feet.'],
    'Catskill Thunder Gondola': ['Gondola for 8', 2017, 'Doppelmayr', 6391, 1339, 6.4, 'The state owns Gore, Whiteface and Belleayre, and the other two already had gondolas. So Belleayre got one too, the first in the Catskills. The bottom half of the ride is almost flat.'],
  },
  hunter: {
    'Kaatskill Flyer': ['High-speed six-seater', 2010, 'Leitner-Poma', 5400, 1477, 5.4, 'It was the first six-seat high-speed chair in New York. Its line goes straight up the steep front of the mountain.'],
    'F Lift': ['Triple', 1984, 'Poma', 2950, 1010, 5.9, 'This is the windy day lift. It can keep running when it\u2019s too windy for the main lift to the top.'],
    'Broadway Express': ['High-speed six-seater', 2024, 'Leitner-Poma', 2979, 534, 3, 'The ride ends by going downhill. The chairs come over the top and drop down into the station, and then you get off to the side.'],
    'H Lift': ['Double', 1972, 'Heron-Poma', 1793, 205, 3.6, 'It\u2019s from 1972, which makes it the oldest chairlift still running at Hunter.'],
    '20th Century Limited': ['Quad', 1996, 'Poma', 1393, 171, 3.1, 'It shares its name with a famous express train that ran between New York and Chicago. At its fastest, the train took 16 hours. This takes three minutes.'], // Wikipedia, 20th Century Limited
    'Northern Express': ['High-speed six-seater', 2018, 'Leitner-Poma', 3245, 1030, 3.3, 'Hunter\u2019s own crew put this one up instead of the company that made it. They had to blast away a lot of rock to fit the top station in.'],
    'Zephyr Express': ['High-speed quad', 2011, 'Poma', 3800, 1295, null, 'It used to be the Snowlite Express, the main lift on the front of Hunter from 1987 to 2010. Now it climbs one of the steepest parts of the mountain.'], // Wikipedia; nyskiblog.com
    'Otis Quad': ['Quad', 2024, 'Poma', 2148, 400, 4.8, 'You may have ridden this one before. It was the Broadway chair until 2024, when Hunter moved it across the mountain.'],
    'Highlands Poma': ['Poma', null, 'Poma', null, null, null, 'It was a tiny one, with only three towers. It had been taken out by 2025.'],
  },
  stowe: {
    'Sensation Quad': ['High-speed quad', 2005, 'Leitner-Poma', 5889, 1454, 5.4, 'Stowe has two mountains, Mount Mansfield and Spruce Peak. This one is on Spruce Peak, which got a big makeover with four new lifts between 2004 and 2006.'],
    'Gondola': ['Gondola for 8', 1991, 'Poma', 7664, 2100, 6.4, 'The cabins have Doppelmayr logos on them, but the lift was made by Poma, a rival company. The logos went on when the cabins were fixed up.'],
    'FourRunner Quad': ['High-speed quad', 2011, 'Doppelmayr', 5882, 2046, 5.9, 'The first chairlift on this side of Stowe opened in 1940 and was called the longest and highest in the world. It broke down on its first day, with dozens of reporters on it.'],
    'Toll House Double': ['Double', 1983, 'Doppelmayr', 6400, 890, 12.8, 'Bring a snack. At almost 13 minutes, it\u2019s the longest ride at Stowe. This is also where Stowe\u2019s first lift started, a rope tow in 1937.'],
    'Sunrise Six': ['High-speed six-seater', 2022, 'Doppelmayr', 4476, 1214, 4.5, 'It\u2019s Stowe\u2019s first chair with six seats. At the end of the day, all the chairs can come off the cable and park at the bottom.'],
    'Lookout Double': ['Double', 1979, 'Riblet', 5341, 1750, 10.7, 'This lift is so big that its top station needed two extra legs. The ride takes almost 11 minutes, while the FourRunner next door goes higher in six.'],
    'Over Easy Gondola': ['Gondola', 2006, 'Leitner-Poma', 1483, 15, 1.9, 'It climbs 15 feet. That\u2019s it. It\u2019s only there to carry people across the road between Mount Mansfield and Spruce Peak.'],
    'Sunny Spruce Quad': ['High-speed quad', 2004, 'Leitner-Poma', 3769, 865, 3.4, 'Stowe has two mountains, Mount Mansfield and Spruce Peak. This was the first high-speed chair on the Spruce Peak side.'],
    'Meadows Quad': ['Quad', 2014, 'Doppelmayr', 1734, 432, 4.3, 'It\u2019s on Spruce Peak, across the road from Stowe\u2019s main mountain. There used to be an alpine slide on that side. In the summer, you rode a sled down a track.'],
    'Adventure Triple': ['Triple', 2004, 'Leitner-Poma', 980, 127, 3.3, 'It\u2019s the slowest lift at Stowe, on purpose. It moves at 300 feet a minute so beginners can get on and off.'],
  },
  killington: {
    'Sunrise Village Triple': ['Triple', 1982, 'Yan', 3088, 434, 5.6, 'It used to be the longest triple chair in the world. It started way down by Route 4 and had almost 40 towers. In the 1990s they took out the bottom two thirds.'],
    'Skyeship Express Gondola': ['Gondola for 8', 1994, 'Poma', 12953, 2522, 10.8, 'It\u2019s really two gondolas that meet in the middle, and they can run together or apart. They have 50 towers between them, and the whole trip is almost two and a half miles.'],
    'K-1 Express Gondola': ['Gondola for 8', 1997, 'Poma', 6453, 1642, 6.5, 'Killington Peak\u2019s first lift was a chairlift from 1960. That summer they hung two gondola cabins on it for sightseers, and stopped the whole lift every time one got to the end.'],
    'Ramshead Express Quad': ['High-speed quad', 1996, 'Poma', 5499, 1073, 5, 'The first Ramshead chair broke down in its first winter. Workers called three cities to find parts, then drove through a snowstorm to meet the planes. The parts got here before sunrise.'],
    'North Ridge Quad': ['Quad', 2019, 'Leitner-Poma', 2295, 587, 5.1, 'Killington tries to open early every year, and it starts up high. The lift on this spot is usually one of the first to run in the whole country each winter.'],
    'Skye Peak Express Quad': ['High-speed quad', 2008, 'Leitner-Poma', 4926, 1525, 4.9, 'It starts at the bottom of Bear Mountain, off to one side of Killington. It\u2019s the best way to get back to the rest of the ski area, so the line can get long.'],
    'Snowshed Express Quad': ['High-speed quad', 1987, 'Yan', 3532, 549, 3.9, 'This is the fast lift on Snowshed, the big beginner slope. It\u2019s Killington\u2019s oldest high-speed chair. A company called Yan built it, and in 1994 another one, Poma, replaced the parts that grip the cable.'],
    'Snowdon Six Express': ['High-speed six-seater', 2018, 'Leitner-Poma', 4428, 1114, 4.4, 'Each chair has a bubble you can pull down to stay out of the wind.'],
    'Needle\u2019s Eye Express Quad': ['High-speed quad', 1996, 'Poma', 3590, 990, 4, 'It\u2019s one of three lifts that go up almost side by side. They all start by the middle station of the Skyeship, Killington\u2019s longest gondola.'],
    'Canyon Quad': ['Quad', 'Early 1990s', 'Yan', 3638, 1193, null, 'This one is a mix. The stations were made by a company called Yan and came from Steamboat, a ski area in Colorado. The towers and chairs were made by another company, Poma.'],
    'Bear Mountain Quad': ['Quad', 1979, 'Yan', 2858, 1184, 5.2, 'This is the lift to Outer Limits, Killington\u2019s famous bump run. It was born a triple. In 1984 they rebuilt it with four seats to a chair.'],
    'Snowshed Double': ['Double', 1987, 'Yan', 3280, 529, 7.3, 'Snowshed is Killington\u2019s big beginner slope. It has had several two-seat chairs over the years, and this is the only one left. Some of its towers are even left over from an older lift.'],
    'Superstar Express Six': ['High-speed six-seater', 2025, 'Doppelmayr', 3459, 1201, 3.5, 'It cost about $12 million. While it was being built, the World Cup ski races that Killington usually hosts went to Colorado for a year.'], // vermontbiz.com
    'Snowdon Quad': ['Quad', 2026, 'Doppelmayr', 4335, 1055, 9.6, 'This is Killington\u2019s newest lift, and a helicopter set its last 10 towers. The triple chair that ran here before it lasted 53 winters. Three of its old towers were saved to use in the terrain park.'], // mynbc5.com, 2026; unofficialnetworks.com, Nov 2026
    'Northbrook Quad': ['Quad', 1996, 'Poma', 2279, 401, 5.1, 'It\u2019s a short connector between two parts of the ski area. It gets you from Skye Peak back over to Snowshed, the beginner slope.'],
    'South Ridge Quad': ['Quad', 2018, 'Poma', 3979, 863, null, 'The old lift here was shaped like a triangle. The chairs turned a corner halfway up, then came down a different way. This one is a plain straight line, and it used to run on another part of Killington.'],
    'Alpine Training Venue Poma': ['Poma', 2018, 'Poma', 2000, 462, null, 'It\u2019s on the hill where ski racers train, and it\u2019s older than it looks. It was one of the two lifts running on Killington\u2019s first day in 1958, when the whole ski area took in $25.50.'],
  },
  snowridge: {
    'Snow Pocket T-Bar': ['T-bar', 1958, 'Hall', null, null, null, 'Before the T-bar there was a Poma here, a lift that pulls you up by a disk between your legs. It was put up in 1954, and it\u2019s said to be the first one sold in the United States.'], // tughill.org history of Snow Ridge
    'North Chair': ['Double', 1960, 'Hall', null, null, null, 'Lift fans call it a Frankenlift, because it\u2019s put together with parts from several companies. After a tornado hit in 2023, it was the last lift to get running again.'],
    'Little Mountain Chair': ['Double', 1964, 'Hall', 1198, 218, null, 'A tornado with 140 mph winds hit Snow Ridge in August 2023, and this lift was one of the worst damaged. Volunteers and other ski areas helped put the mountain back together that fall.'],
    'Ridge Runner Chair': ['Double', 1996, 'Hall', null, null, null, 'For a while you could pick how to get up. The chair went in right next to a T-bar that went the same way.'],
  },
  hickory: {
    'T-Bar': ['T-bar', 1964, 'Hall', 1734, 325, null, 'Hickory has never had a chairlift, so every lift here pulls you up on your skis. It was started in 1946 by skiers from the 10th Mountain Division, the Army\u2019s ski troops.'], // adirondackexplorer.org; nyskiblog.com
    'Poma 1': ['Poma', null, 'Poma', 2200, null, 4.7, 'You can get off in the middle or ride to the end. Above the middle there are only three more towers. The lodge has a long front porch where you can sit and watch it.'], // nyskiblog.com; adirondackexplorer.org
    'Poma 2': ['Poma', null, 'Poma', 2400, null, null, 'This is the one that takes you to the top. The lifts sat still for about eight years, until fans helped get them running again in January 2024.'], // adktaste.com; snowbrains.com
    'Pony Lift': ['Rope tow', null, null, null, 45, 1.8, 'It\u2019s the beginner lift. It climbs about 45 feet, on a mountain known for being steep.'], // skiresort.info
  },
  jaypeak: {
    'Aerial Tram': ['Tram for 60', 1966, 'Von Roll', 7779, 1952, 4, 'It\u2019s the only aerial tram in Vermont, and the station at the top looks like a castle. There are just two cabins. When one goes up, the other comes down.'], // remontees-mecaniques.net
    'Flyer Express Quad': ['High-speed quad', 1999, 'Leitner', 7350, 1620, 6.7, 'Skiers call it the Freezer. The last few minutes run along an open ridge, right in the wind.'],
    'Bonaventure Quad': ['Quad', 1987, 'Doppelmayr', 4650, 1370, 9.5, 'Look up when you get off. The tram\u2019s cables go right over the top of this lift.'],
    'Taxi Quad': ['Quad', 2012, 'Doppelmayr', 1778, 312, null, 'A short taxi ride can still be pricey. It\u2019s about a third of a mile long and cost a little over a million dollars.'],
    'Jet Triple Chair': ['Triple', 1985, 'Doppelmayr', 3500, 1160, 7.3, 'Before the chair there was the Jet T-bar. One skier remembers that it would launch you right off the ground at the start.'],
    'Metro Quad': ['Quad', 2002, 'Doppelmayr', 2835, null, null, 'It\u2019s spent its whole life in Vermont. Before Jay Peak, it ran at Sugarbush, another ski area.'],
    'Village Double Chair': ['Double', 1995, 'Hall and Borvig', 2396, null, null, 'It came from Camelback, in Pennsylvania. It\u2019s a mix of two companies: the stations at each end are Borvig, and the towers and chairs are Hall.'],
  },
  smuggs: {
    'Madonna 1 Lift': ['Double', 1963, 'Hall', 6719, 2150, null, 'It was put up by helicopter, and it climbs more than 2,000 feet. It\u2019s still just two seats wide, so it can only carry about 800 people an hour.'],
    'Sterling Lift': ['Double', 1964, 'Hall', 5700, 1500, null, 'The Long Trail, which hikers follow all the way across Vermont, goes right through the top station. Another big ski area, Stowe, is just over the ridge, but in winter it\u2019s about an hour\u2019s drive.'],
    'Madonna 2 Lift': ['Double', 1979, 'Hall', 4567, 1159, 9.1, 'In the 1960s the whole ski area was renamed Madonna Mountain, after a ski town in Italy called Madonna di Campiglio. The lifts kept the name.'],
    'Village Lift': ['Double', 1967, 'Hall', 5155, 1065, null, 'Beginners can hop off partway, right before it gets steep. The top station is anchored to solid rock.'],
    'Mogul Mouse\u2019s Magic Lift': ['Double', 1993, 'Hall', 4595, null, null, 'It came from Timber Ridge, a Vermont ski area that had closed.'],
    'Morse Highlands Lift': ['Double', 1999, 'Hall', 1405, null, null, 'It\u2019s two lifts in one. They built it from the parts of two old chairlifts from Loon, in New Hampshire.'],
    'Sterling T-Bar': ['T-bar', 1994, 'Hall', 1298, null, null, 'It\u2019s secondhand, and it may have gone to college first. Lift historians think it came from Colgate University in New York.'],
  },
  jackson: {
    'Apres Vous High Speed Quad': ['High-speed quad', 1999, 'Poma', 5097, 1748, 5.1, 'Apr\u00e8s vous is French for \u201cafter you\u201d. There\u2019s been a chair on this mountain since the resort opened in 1965.'],
    'Aerial Tram': ['Tram for 100', 2008, 'Garaventa', 12463, 4084, 6.2, 'The first tram, nicknamed Big Red, opened in 1966 and held about 60 people. This one cost about $31 million. There\u2019s a cabin at the top that\u2019s famous for its waffles.'], // Wikipedia; enr.com
    'Bridger Gondola': ['Gondola for 8', 1997, 'Poma', 8730, 2730, 7.3, 'In 2006, the year the old tram shut down, it got 18 more cabins to help carry everyone.'],
    'Thunder Quad Chair': ['High-speed quad', 2022, 'Leitner-Poma', 3645, 1454, 3.6, 'It goes up right beside one of the tram\u2019s towers, so you might see the tram fly over. It was the first lift at Jackson with chairs made in Europe.'],
    'Teewinot High Speed Quad': ['High-speed quad', 1996, 'Poma', 2679, 405, 2.7, 'It was Jackson Hole\u2019s first high-speed chair. It\u2019s on the beginner slopes, not the steep stuff.'],
    'Casper Bowl High Speed Quad': ['High-speed quad', 2012, 'Leitner-Poma', 3389, 1041, 3.4, 'Jackson Hole is famous for steep, scary runs. This lift is where you go for the medium ones.'],
    'Sublette Quad Chair': ['High-speed quad', 2024, 'Leitner-Poma', 4005, 1600, 4, 'The tram is the quick way to the top of Jackson Hole. When the old one closed in 2006, you had to ride the Bridger Gondola, then Thunder, then Sublette, and then one more chair.'],
    'Marmot Double': ['Double', 2011, 'Doppelmayr CTEC', 3281, 1208, 6.9, 'It started out as a stand-in for the tram. When the old tram closed, this chair was built near the summit so people could still ski up there. Then the new tram opened, and it was moved down here.'], // Wikipedia
    'Union Pass Quad': ['Quad', 2000, 'Garaventa CTEC', 1814, 255, 4, 'It took over from a Poma, a lift that pulls you uphill by a disk between your legs. That one ran through the 1990s.'],
    'Moose Creek Quad': ['Quad', 2000, 'Garaventa CTEC', 1208, 187, 2.7, 'It\u2019s Jackson\u2019s shortest chairlift, with only 20 chairs.'],
    'Teton Lift': ['High-speed quad', 2015, 'Doppelmayr', 4069, 1722, 4.1, 'It opened for the resort\u2019s 50th birthday. Before that, you had to hike to ski here.'], // jacksonhole.com
    'Eagle\u2019s Rest': ['Quad', 2019, 'Skytrac', 1584, 281, 4, 'It was the first lift in Wyoming made by a company called Skytrac. It\u2019s squeezed in between two gondolas, the Bridger and the Sweetwater.'],
    'Sweetwater Gondola': ['Gondola for 8', 2016, 'Doppelmayr', 4339, 1275, 7.5, 'It stops partway at Solitude Station, which has its own beginner area up on the mountain. So first-timers can ride a gondola to their lesson.'],
  },
  silverton: {
    'The Chairlift': ['Double', 2001, 'Yan', null, 1900, null, 'It\u2019s the only lift on the whole mountain, and it\u2019s secondhand. The owner got it from Mammoth Mountain in California, which was getting rid of it. It has no safety bar.'], // climb: silvertonmountain.com; coloradosun.com, Feb 2023
  },
  magic: {
    'Red Chair': ['Double', 1971, 'Heron-Poma', 5350, 1500, null, 'Magic shut down in 1991 and most of its lifts were sold off. This one stayed, and it was still there when the mountain opened again in 1997.'], // en.wikipedia.org/wiki/Magic_Mountain_Ski_Area
    'Black Line Quad': ['Quad', 2024, 'Poma', 5202, 1456, null, 'It was built in 1986 for Stratton, a bigger ski area nearby. Magic bought it in 2018, but getting it running took almost six years.'], // chestertelegraph.org, May 2018; newenglandskihistory.com/Vermont/magicmtn.php; length: magicmtn.com/snow-report; climb: Wikipedia
    'Green Chair': ['Double', 2019, 'Borvig', 3378, null, null, 'Work on it started in 2003, then stopped. It sat unfinished for about 15 years until new owners got it done.'], // newenglandskihistory.com/Vermont/magicmtn.php; chestertelegraph.org, May 2018; length: magicmtn.com/snow-report
    'Handle Tow': ['Handle tow', null, null, 600, null, null, 'It pulls you up through the terrain park. There are lights here, so on Fridays and Saturdays you can ski at night.'], // magicmtn.com/snow-report and mountain facts
  },
  creek: {
    'Cabriolet': ['Open gondola for 8', 1998, 'Doppelmayr', 3639, 850, null, 'You stand up in open cabins, like riding in a bucket. Most lifts like this just link a parking lot to a village, but this one goes to the top of a mountain.'], // en.wikipedia.org/wiki/Mountain_Creek; liftblog.com/cabriolet-mountain-creek-nj
    'South Peak Express': ['High-speed quad', 1998, 'Doppelmayr', 5546, 995, null, 'It has the biggest climb of any lift here, and almost everything you can ski from it is terrain park.'], // en.wikipedia.org/wiki/Mountain_Creek; year and maker: skiresort.com; the resort's map
    'Bear Peak Express': ['High-speed quad', 1998, 'Doppelmayr', 3200, 675, null, 'Doppelmayr built three high-speed lifts here in 1998. This is the shortest.'], // liftblog.com/bear-peak-express-mountain-creek-nj; size: en.wikipedia.org/wiki/Mountain_Creek
    'Granite Peak Quad': ['Quad', 1998, 'Doppelmayr', 3616, 859, null, 'When it opened, it took over from all the other lifts on Granite Peak.'], // liftblog.com/granite-peak-mountain-creek-nj; size: en.wikipedia.org/wiki/Mountain_Creek
    'Sojourn Double': ['Double', 2012, 'Partek', 4800, null, null, 'It connects two parts of the resort. The old one was taken out in 2010, and until this one was built, people had to take a shuttle bus.'], // firsttracksonline.com, July 2012; length: en.wikipedia.org/wiki/Mountain_Creek
    'Vernon Triple': ['Triple', 1981, 'Borvig', 4253, 942, null, 'It\u2019s the only lift left from before 1998, when new owners tore out almost all the others and renamed the place Mountain Creek.'], // liftblog.com/vernon-mountain-creek-nj; en.wikipedia.org/wiki/Mountain_Creek
    'Sugar Quad': ['Quad', 1998, 'Partek', 1087, 196, null, 'Five lifts were built here in 1998. The other four came from Doppelmayr, but this little one didn\u2019t.'], // skiresort.com; liftblog.com/sugar-mountain-creek-nj, which says Borvig; size: en.wikipedia.org/wiki/Mountain_Creek
  },
  loveland: {
    'Chet\u2019s Dream': ['High-speed quad', 2018, 'Leitner-Poma', 2595, 991, 2.6, 'It\u2019s the only high-speed lift here. It cut a 9 minute ride to under 3. The name honors Chet Upham, the longtime owner, and was picked from almost 3,000 ideas people sent in.'], // skiloveland.com/history; cbsnews.com, New Loveland Ski Lift Given Name
    'Lift 2': ['Triple', 1985, 'Yan', null, 348, null, 'It used to be twice as long. In 2015 the top half was taken down and the Ptarmigan Lift was built to do that part.'], // climb: skiloveland.com mountain stats
    'Lift 3': ['Quad', 1996, 'Poma', 3363, 819, 7.5, 'Loveland Valley opened in 1961 to give beginners new slopes. They were losing their old ones to the highway and the Eisenhower Tunnel.'], // skiloveland.com/history
    'Lift 4': ['Triple', 2011, 'Leitner-Poma', 3554, 1079, 7.1, 'The Eisenhower Tunnel takes Interstate 70 under the mountains right below the bottom of this lift.'], // summitdaily.com, A look back at Loveland Ski Area, 2012-10-27
    'Lift 6': ['Triple', 2022, 'Leitner-Poma', 3255, 664, 6.9, 'Lift 2 crosses right over the top of it. The old Lift 6 even shared one of its towers.'], // liftblog.com/6-loveland-co
    'Lift 7': ['Quad', 2025, 'Leitner-Poma', 954, 135, 3.2, 'It was built with four seats on each chair, but they run it as a three-seater to make it easier for ski school.'], // en.wikipedia.org/wiki/Loveland_Ski_Area
    'Lift 8': ['Quad', 1990, 'Yan', 3837, 894, 8.5, 'It was the first lift on the north side of the highway. Before that, people hiked up to ski here, starting with a club called the Zipfelbergers in the 1930s.'], // skiloveland.com/history
    'Lift 9': ['Quad', 1998, 'Poma', 4742, 1255, 10.5, 'It climbs to 12,700 feet, right on the Continental Divide. Loveland says it was the highest chairlift in the world when it opened.'], // skiloveland.com/history
    'Ptarmigan Lift': ['Triple', 2015, 'Leitner-Poma', 3085, 764, 6.2, 'A ptarmigan is a bird that turns white in winter. In 1991 a couple got married at the cabin at the top on Valentine\u2019s Day, and that grew into a huge group wedding every year.'], // en.wikipedia.org/wiki/Ptarmigan; coloradosun.com, 2025-02-14
  },
  alta: {
    'Collins': ['High-speed quad', 2004, 'Doppelmayr CTEC', 6296, 1840, 6.3, 'It\u2019s really two lifts joined in the middle, where it turns a corner and your chair just keeps going. The first Collins, from 1939, was the first chairlift in Utah.'], // both stages added up; liftblog.com, Lift Profile: Collins; alta.com/about/timeline
    'Sugarloaf': ['High-speed quad', 2001, 'Garaventa CTEC', 5042, 1371, 5, 'This is the fourth Sugarloaf lift since 1967. When it opened, the old three-seat chairs were moved over to Supreme.'], // liftblog.com/alta-ski-area-ut; alta.com/about/timeline
    'Supreme': ['High-speed quad', 2017, 'Leitner-Poma', 5094, 1224, 5.1, 'It was built with a bend in the middle, which made the ride bumpy and wore out the metal. In 2025 they moved the towers and made it straight.'], // alta.com/stories/supreme-realignment
    'Sunnyside': ['High-speed six-seater', 2022, 'Leitner-Poma', 4719, 799, 4.7, 'It was meant to be ready for the start of the 2022-23 season, but it didn\u2019t open until January 21. That winter turned out to be the snowiest Alta ever measured, with 903 inches.'], // alta.com/about/timeline; alta.com/stories/903-inches
    'Wildcat': ['Double', 1980, 'Yan', 4268, 1226, 8.5, 'It\u2019s the only two-seat chairlift left at Alta. The first Wildcat opened in 1959, and you could get off halfway up until 1991.'], // alta.com/about/timeline; the resort's map
    'Transfer Tow': ['Surface tow', 1992, 'Yan', 2482, 108, 3, 'It pulls you along the bottom of the valley, almost flat, so you can ski from one base area to the other. It goes past an old jump hill where people had contests on regular downhill skis.'], // alta.com/about/timeline; skiutah.com, Alan Engen interview
    'Lodge Tow': ['Rope tow', null, null, null, null, null, 'It pulls people back up to Alta Lodge, the first hotel for skiers here. A railroad gave $25,000 to help build the lodge, and it opened in 1940.'], // alta.com/about/timeline; altalodge.com/alta-lodge-history
    'Rustler Lift': ['Triple', 1999, 'Garaventa CTEC', 475, 85, 1.6, 'It takes people up from the slopes to their lodge. Nobody works at the top. They watch it on a camera instead.'], // liftblog.com/alta-ski-area-ut
    'Snowpine Lift': ['Quad', 2018, 'Skytrac', 487, 85, 1.6, 'It goes up to the Snowpine Lodge, which started in 1938 as a stone shelter where skiers could warm up. It was later rebuilt with pieces of a general store from the mining days.'], // engenmuseum.org, Utah Ski History FAQs; alta.com/about/timeline
  },
  // figures: newenglandskihistory.com; not on Lift Blog, apart from Jane's
  butternut: {
    'Top Flight Quad': ['Quad', 1993, 'Garaventa CTEC', 4025, 940, null, 'A tornado wrecked it in May 1995, when it was less than two years old. It was fixed in time for the next winter.'], // newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/summit.php
    'Highline Quad': ['Quad', 2004, 'Doppelmayr CTEC', 3000, 620, null, 'It took the place of a two-seat chair from 1968, also called the Highline, which had lasted 36 winters.'], // newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/highline.php
    'Jane\u2019s Quad': ['Quad', 2025, 'Skytrac', 3711, 756, null, 'It\u2019s named after Jane Murdock, who opened Butternut with her husband Channing in 1963. The lift it replaced had been flown in by helicopter in 1975.'], // skibutternut.com, New Lift; newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/overbrook.php
    'Cruiser Quad': ['Quad', 2005, 'Doppelmayr CTEC', 2078, 416, null, 'It\u2019s the third lift on this spot. First came a T-bar, and then a two-seat chair called Granny\u2019s Double.'], // newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/eastarea.php
    'Paddy\u2019s': ['Quad', 2021, 'Skytrac', 425, 51, null, 'It\u2019s for beginners, and it only climbs 51 feet. The old one here, the Paddy Wagon, was the last two-seat chair at Butternut.'], // newenglandskihistory.com/Massachusetts/butternut.php
  },
  okemo: {
    'Sunburst Six': ['High-speed six-seater', 2014, 'Leitner-Poma', 6617, 1670, null, 'It has bubbles to pull down over you, and heated seats. The lift it replaced opened in 1992 and was advertised as the fastest high-speed quad in the world.'], // newenglandskihistory.com/lifts/viewlift.php?id=953; newenglandskihistory.com/Vermont/okemo.php; en.wikipedia.org/wiki/Okemo_Mountain
    'Quantum Six': ['High-speed six-seater', 2021, 'Leitner-Poma', 4938, 1261, 4.9, 'It opened on December 11, 2021. The bubble quad that used to be here wasn\u2019t thrown away. It moved across the mountain and became the Evergreen Summit Express.'], // newenglandskihistory.com/lifts/viewlift.php?id=1003 and 1004
    'Evergreen Summit Express': ['High-speed quad', 2021, 'Leitner-Poma', null, null, null, 'It\u2019s a hand-me-down. It used to be the Quantum Four over at Jackson Gore, and it moved here when that side got a new six-seater.'], // newenglandskihistory.com/lifts/viewlift.php?id=1004
    'Solitude Express Quad': ['High-speed quad', 1994, 'Poma', 4744, 1115, null, 'The slower quad that was here first has been around. It opened in 1987, moved to South Face in 1994, and later went to another ski area, Mount Sunapee in New Hampshire.'], // newenglandskihistory.com/lifts/viewlift.php?id=693; newenglandskihistory.com/skiareaexpansions/Vermont/okemo/solitude.php and southface.php
    'South Face Express Quad': ['High-speed quad', 1997, 'Poma', 4662, 1070, null, 'Two new trails were cut to go with it. The quad it replaced had only been here for three years, and it had already worked at Solitude before that.'], // newenglandskihistory.com/lifts/viewlift.php?id=730; newenglandskihistory.com/skiareaexpansions/Vermont/okemo/southface.php
    'Coleman Brook Express Quad': ['High-speed quad', 2003, 'Leitner-Poma', 2530, 390, null, 'It opened along with the Jackson Gore base. The first plans for that side of the mountain had a gondola in them.'], // newenglandskihistory.com/lifts/viewlift.php?id=783; newenglandskihistory.com/skiareaexpansions/Vermont/okemo/jacksongore.php
    'Glades Peak Quad': ['Quad', 1991, 'Poma', 3926, 1023, null, 'People used to call this area the Snow Bowl. Its first chairlift went up in 1969, and a helicopter was used to put in the towers.'], // newenglandskihistory.com/lifts/viewlift.php?id=670; newenglandskihistory.com/skiareaexpansions/Vermont/okemo/gladespeak.php; newenglandskihistory.com/Vermont/okemo.php
    'Sachem Quad': ['Quad', 1989, 'Poma', 4535, 967, null, 'Okemo\u2019s very first chairlift was a two-seater, also called Sachem. It opened on November 30, 1965. Until then, all the lifts here were the kind that pull you along on your skis.'], // newenglandskihistory.com/lifts/viewlift.php?id=660; newenglandskihistory.com/Vermont/okemo.php
    'A Quad': ['Quad', 1990, 'Poma', 2673, 416, null, 'Its full name is South Ridge Quad A. The first chairlift on South Ridge was a two-seater from 1971, and it ran until this one came along.'], // newenglandskihistory.com/lifts/viewlift.php?id=665; newenglandskihistory.com/Vermont/okemo.php
    'B Quad': ['Quad', 1985, 'Poma', 2743, 414, null, 'It was fitted with moving carpets to help beginners get on and off. The one at the top was said to be the first unloading carpet in the United States.'], // newenglandskihistory.com/lifts/viewlift.php?id=589; en.wikipedia.org/wiki/Okemo_Mountain, citing Okemo's own blog
    'Black Ridge Triple': ['Triple', 1984, 'Poma', 2779, 718, null, null], // newenglandskihistory.com/lifts/viewlift.php?id=574
    'Morning Star Triple': ['Triple', 1995, 'Poma', 2692, 519, null, 'Parts of it come from an older Okemo chairlift, the Northeast Triple. They sat in storage for three years before they were used again here.'], // newenglandskihistory.com/lifts/viewlift.php?id=702; newenglandskihistory.com/skiareaexpansions/Vermont/okemo/morningstar.php
    'Sunshine Quad': ['Quad', 2015, 'Leitner-Poma', 2774, 454, 6.2, null], // newenglandskihistory.com/lifts/viewlift.php?id=960
    'The Pull': ['T-bar', 1996, 'Poma', 1053, 250, null, 'It came second-hand from Hunter Mountain in New York, and it might date from 1966. It was put in to take snowboarders back up the park.'], // newenglandskihistory.com/lifts/viewlift.php?id=896; newenglandskihistory.com/Vermont/okemo.php
  },
  sugarloaf: {
    'Sugarloaf SuperQuad': ['High-speed quad', 1994, 'Garaventa CTEC', 6655, 1783, null, 'When it was built, it was said to be the longest lift of its kind in the East. It was part of a $4.5 million lift project.'], // newenglandskihistory.com/lifts/viewlift.php?id=687
    'Whiffletree': ['High-speed quad', 1997, 'Garaventa CTEC', 4750, 1047, null, 'The slower quad that was here before didn’t go far. It was moved to the summit and became Timberline.'], // newenglandskihistory.com/lifts/viewlift.php?id=721 and 641
    'Bucksaw Express': ['High-speed quad', 2024, 'Doppelmayr', 6574, 1433, null, 'It used to be at Big Sky in Montana, where it was called Swift Current. It opened here on February 16, 2024.'], // newenglandskihistory.com/lifts/viewlift.php?id=1028
    'Skyline': ['Quad', 2011, 'Doppelmayr CTEC', 3747, 1457, null, 'It opened on December 17, 2011. It replaced two old chairlifts called Spillway, after the cable came off one of them the winter before.'], // newenglandskihistory.com/lifts/viewlift.php?id=823; newenglandskihistory.com/Maine/sugarloaf.php
    'King Pine': ['Quad', 1988, 'Borvig', 3174, 1074, null, 'In March 2015 it rolled backward and seven people were hurt. It got a new drive after that.'], // newenglandskihistory.com/lifts/viewlift.php?id=642
    'Timberline': ['Quad', 1997, 'Borvig', null, 980, null, 'It used to be the Whiffletree quad, down at the base. It moved up here when Whiffletree got a faster one.'], // newenglandskihistory.com/lifts/viewlift.php?id=720
    'Snubber': ['Triple', 1985, 'Borvig', 5460, 428, null, 'This was Sugarloaf’s first triple. It replaced a double chair that only lasted a few years.'], // newenglandskihistory.com/lifts/viewlift.php?id=578 and 534
    'Bateau T-Bar': ['T-bar', 1956, 'Constam', 2600, 960, null, 'It’s the oldest lift here by far. It cost $57,000 to build.'], // newenglandskihistory.com/lifts/viewlift.php?id=46
    'Sawduster': ['Double', 1970, 'Stadeli', 1005, 96, null, 'It was built to bring guests from the Sugarloaf Inn up to the base lodge. The resort had just bought the inn that year.'], // newenglandskihistory.com/lifts/viewlift.php?id=403
    'Skidway': ['Double', 1988, 'Borvig', null, 143, null, null], // newenglandskihistory.com/lifts/viewlift.php?id=643
    'Double Runner West': ['Double', 1973, 'Borvig', 4403, 1014, null, 'Its towers were built with room for a second lift beside it. Double Runner East filled that space.'], // alpinezone.com, Crash course on Sugarloaf's ski lifts; newenglandskihistory.com/lifts/viewlift.php?id=454
    'Double Runner East': ['Double', 1974, 'Borvig', 3080, 617, null, 'It runs right beside Double Runner West but gets off much lower down.'], // newenglandskihistory.com/lifts/viewlift.php?id=468
    'West Mountain': ['Double', 1984, 'Borvig', null, null, null, 'It was more than a mile long until the top was cut off for the new Bucksaw Express. Its top station moved down in 2024.'], // newenglandskihistory.com/lifts/viewlift.php?id=560
  },
  steamboat: {
    'Wild Blue Gondola': ['10-person gondola', 2022, 'Doppelmayr', 16510, 3372, null, 'When it was finished in December 2023, it was the longest and fastest 10-person gondola in North America. It turns a corner at Greenhorn Ranch.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; summitdaily.com, Colorado resort celebrates full launch
    'Steamboat Gondola': ['8-person gondola', 2019, 'Doppelmayr', 8849, 2176, null, 'This is the third gondola here. The first one opened in 1970 and had cabins for six.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; coloradoskihistory.com/areahistory/steamboat.html
    'Christie Peak Express': ['High-speed six-pack', 2007, 'Leitner-Poma', 4636, 1102, null, 'Its bottom half was moved in 2022. A chairlift called Christie was the resort’s first, and it opened in January 1963.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; coloradoskihistory.com/areahistory/steamboat.html
    'Storm Peak Express': ['High-speed quad', 1992, 'Doppelmayr', 6885, 2159, null, 'It used to have bubbles over the chairs. The whole mountain was called Storm Mountain until 1965.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Sundown Express': ['High-speed quad', 1992, 'Doppelmayr', 5418, 1936, null, 'Wes Richey, who was on the ski patrol and the trail crew, came up with the name Sundown. He helped cut the line too.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Thunderhead Express': ['High-speed quad', 1997, 'Doppelmayr', 5530, 1641, null, 'It replaced two lifts at once. One was a double chair from 1965 and the other was called Arrowhead.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; coloradoskihistory.com/areahistory/steamboat.html
    'Pony Express': ['High-speed quad', 1998, 'Garaventa CTEC', 5003, 1653, null, 'It was built to open up a new area called Pioneer Ridge.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; coloradoskihistory.com/areahistory/steamboat.html
    'Sunshine Express': ['High-speed quad', 2006, 'Poma', 5647, 1280, null, 'It’s second-hand. From 1997 to 2006 it was the Tombstone Express at the Canyons in Utah.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort
    'Elkhead Express': ['High-speed quad', 2016, 'Doppelmayr', 2411, 726, null, 'The name comes from an elk’s head that was found in the snow when people were exploring this area.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources; steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
    'Mahogany Ridge Express': ['High-speed quad', 2023, 'Leitner-Poma', 6329, 1868, null, 'It opened about 650 acres in January 2024. Before that, people had to leave the ski area to ski it.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; sothebysrealty.com/steamboatsir, Mahogany Ridge: Steamboat's new steep and deep
    'Greenhorn Ranch Express': ['High-speed quad', 2022, 'Doppelmayr', 1206, 230, null, 'This one is for beginners. The safety bars lock by themselves.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort
    'South Peak': ['Triple', 1984, 'Yan', 1700, 305, null, 'Its chairs are from the old Sunshine triple.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort
    'Four Points': ['Triple', 1992, 'Yan', 3986, 1365, null, 'It’s named after a buck with four-point antlers, seen by the people looking for a spot for the lift. This lift used to be the longer Storm Peak triple, until it was cut short in 1992.'], // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources; coloradoskihistory.com/areahistory/steamboat.html
    'Morningside': ['Triple', 1996, 'Garaventa CTEC', 2685, 545, null, 'It’s the only lift on the back side, so it’s how you get back out.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; the resort's trail map
    'Burgess Creek': ['Triple', 2004, 'Leitner-Poma', 3490, 939, null, 'The creek is named after Perry Burgess, who settled here in 1875. A lift has run here since 1969.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources; coloradoskihistory.com/areahistory/steamboat.html
    'Bashor': ['Double', 1974, 'Yan', 1505, 305, null, 'It’s the oldest lift here. Shorty Bashor’s family owned this land, and the resort bought it for $7,000 in 1964.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Bar-UE': ['Double', 1977, 'Yan', 4820, 1352, null, 'This was the name of a ranch owned by Pop Werner. Three of his kids, Buddy, Loris and Skeeter, were famous ski racers.'], // en.wikipedia.org/wiki/Steamboat_Ski_Resort; steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
  },
  bigsky: { // sizes and ride times: bigskyresort.com/mountain-info; years and makers: lift-world.info
    'Lone Peak Tram': ['Aerial tram', 2023, 'Garaventa', 4612, 2142, 4, 'Each of the two cabins holds 75 people and has glass in the floor. The old tram from 1995 had cabins for 15.'], // en.wikipedia.org/wiki/Big_Sky_Resort
    'Explorer Gondola': ['10-person gondola', 2025, 'Doppelmayr', 8236, 1499, 9, 'It replaced a two-seat chair that was there when the resort opened in 1973. It goes right to the bottom of the tram.'], // bigskyresort.com/2025/historic-timeline
    'Ramcharger 8': ['High-speed eight-pack', 2018, 'Doppelmayr', 4578, 1160, 4.5, 'It was the first eight-person chairlift in North America.'], // en.wikipedia.org/wiki/Big_Sky_Resort
    'Swift Current 6': ['High-speed six-pack', 2021, 'Doppelmayr', 8555, 1647, 7, 'The chairs have blue bubbles. It replaced a high-speed quad from the 1990s.'], // en.wikipedia.org/wiki/Big_Sky_Resort
    'Madison 8': ['High-speed eight-pack', 2024, 'Doppelmayr', 8631, 1846, 8, 'The resort says it’s the longest eight-person chairlift in the world. It replaced one called Six Shooter.'],
    'Powder Seeker 6': ['High-speed six-pack', 2016, 'Doppelmayr', 2920, 833, 3, 'It has bubbles over the chairs. The ride up the bowl only takes about three minutes.'],
    'Thunder Wolf 4': ['High-speed quad', null, 'Doppelmayr', 5966, 1728, 6, 'It replaced a double chair called Mad Wolf, which was from 1978.'], // en.wikipedia.org/wiki/Big_Sky_Resort; bigskyresort.com/2025/historic-timeline; the year is 1993 or 1994, sources differ
    'Southern Comfort 4': ['High-speed quad', 2004, 'Doppelmayr CTEC', 6055, 1250, 6, 'The lift here before this one was a triple that came from Copper Mountain in Colorado. It moved again in 2007 and became Dakota.'], // en.wikipedia.org/wiki/Big_Sky_Resort
    'Dakota 3': ['Triple', 2007, 'Heron-Poma', 3100, 1210, null, 'It’s on its third spot. It started at Copper Mountain in Colorado, then it was the Southern Comfort lift here.'], // en.wikipedia.org/wiki/Big_Sky_Resort
    'Shedhorn 4': ['High-speed quad', 2018, 'Doppelmayr', 4623, 1484, 4, 'The first lift on the south side of Lone Peak was a double here. It opened in 1995.'], // bigskyresort.com/2025/historic-timeline
    'Challenger 3': ['Triple', 2016, 'Doppelmayr', 4756, 1672, 9.5, 'It replaced a double chair from 1988.'], // bigskyresort.com/2025/historic-timeline
    'Headwaters 2': ['Double', 2005, 'Yan', 1500, 686, 3, null],
    'Iron Horse 4': ['Quad', 1994, 'Garaventa CTEC', 3370, 874, 7.5, 'It was built before Moonlight Basin opened as its own ski area. Big Sky runs that side now.'], // liftblog.com/big-sky
    'Lone Tree 4': ['Quad', 2004, 'Doppelmayr CTEC', 1540, 650, 3.5, null],
    'Pony Express 3': ['Triple', 1995, 'Garaventa CTEC', 3100, 560, 6, null],
    'Derringer 4': ['Quad', 2003, 'Doppelmayr CTEC', 2481, 429, 5.5, null],
    'Lone Moose 3': ['Triple', 1999, 'Yan', 4131, 1292, 8.5, null],
    'Lewis and Clark 4': ['High-speed quad', null, 'Doppelmayr CTEC', 4182, 715, 4, null],
    'Sacajawea 3': ['Triple', 2005, 'Doppelmayr', 2562, 544, 5, null],
    'Stagecoach 2': ['Double', 2017, 'Skytrac', 2170, 191, 4.5, null],
    'White Otter 2': ['Double', 1996, 'Doppelmayr', 2200, 210, 4.5, null],
    'Cascade 3': ['Triple', 1999, 'CTEC', 3295, 448, 6.5, null],
    'Little Thunder 2': ['Double', 2005, 'Riblet', 922, 71, 2, 'It climbs only 71 feet, the least of any chairlift here.'],
    'Cabin 3': ['Triple', 2006, 'Doppelmayr CTEC', 1614, 136, 3, null],
    'Highlands 3': ['Triple', null, null, 3845, 951, 8, null],
    'Jayhawk 3': ['Triple', 2019, 'Doppelmayr', 2552, 207, 5, null],
    'Bear Back': ['Surface lift', null, null, 889, null, null, null], // lift-world.info lists one from 1993 and one from 2025
    'Homer Poma': ['Platter lift', 2005, null, 1404, null, null, null],
    'Tweener Poma': ['Platter lift', 2005, null, 748, null, null, null],
    'Pull-Up Tow': ['Surface lift', null, null, null, null, null, null],
  },
  bachelor: { // lengths, climbs and ride times: the resort's trail map of 2014, or worked out from USGS ground heights for lifts built or shortened since; makers and years: skiresort.com, mtbachelor.com/culture/history
    'Summit Express': ['High-speed quad', 1997, 'Doppelmayr', 4783, 1725, 5, 'The first lift to the summit was a high-speed triple from the early 1980s. This quad replaced it.'], // en.wikipedia.org/wiki/Mount_Bachelor_ski_area
    'Pine Marten Express': ['High-speed quad', 1986, 'Doppelmayr', 4779, 1360, 5, 'It replaced the mountain’s first chairlift, called Black. The early lifts were named for colors, until the resort ran out of them.'], // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Skyliner Express': ['High-speed six-pack', 2023, 'Doppelmayr', 5768, 1296, null, 'This was the mountain’s first six-seat chair. It replaced a quad from 1989.'], // mtbachelor.com/culture/history
    'Sunrise Express': ['High-speed quad', 1993, 'Doppelmayr', 3732, 808, 4, 'There has been a Sunrise chair here since 1982. It became a high-speed lift in 1993.'], // snowbrains.com/history-mt-bachelor
    'Outback Express': ['High-speed quad', 1987, 'Doppelmayr', 6991, 1780, 7, 'It replaced a double chair from the 1970s. The runs around it got Australian names, like Boomerang and Kangaroo.'], // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Northwest Express': ['High-speed quad', 1996, 'Doppelmayr', 8377, 2365, 8, 'It’s the longest lift on the mountain, and it opened together with 10 new runs.'], // mtbachelor.com/culture/history
    'Cloudchaser': ['High-speed quad', 2016, 'Doppelmayr', 6885, 1449, null, 'It opened up 635 more acres. A plan from 1981 already had a lift near here, called Shangrila.'], // mtbachelor.com/culture/history; the plan: a comment on liftblog.com/mt-bachelor-or
    'Red Chair': ['Triple', 1983, 'Yan', 4020, 1158, 9, 'The first Red chair opened in 1964, when the lifts here were named for colors.'], // snowbrains.com/history-mt-bachelor
    'Rainbow Chair': ['Triple', 1981, 'Yan', 3310, 592, null, 'It was first called Flycreek. It was made shorter after Cloudchaser opened in 2016.'], // snowbrains.com/history-mt-bachelor; liftblog.com/2016/12
    'Little Pine': ['High-speed quad', 1993, 'Doppelmayr', 1888, 257, 3, 'It used to be called the Sunshine Accelerator.'], // the resort's trail map of 2014
    'Alpenglow': ['Triple', 1993, 'Yan', 1194, 171, 5, 'It used to be called Carrousel.'], // the resort's trail map of 2014
    'Early Riser': ['Quad', 2019, 'Doppelmayr', 662, 65, null, null],
  },
  targhee: { // lengths: skiresort.com; climbs: worked out from USGS ground heights, and Blackfoot's from Lift Blog; years: grandtarghee.com/the-history-of-grand-targhee
    'Dreamcatcher': ['High-speed quad', 1997, 'Garaventa CTEC', 6280, 1868, null, 'It replaced a lift called Bannock, one of the two that were here when the resort opened on December 26, 1969.'], // maker: skiresort.com; liftblog.com/2016/08/16
    'Shoshone': ['Quad', 1997, 'Garaventa CTEC', 1880, 407, null, 'There’s been a Shoshone lift here since the resort’s first day in 1969. A ticket cost $3.75 that season. This one replaced the original double.'], // snowbrains.com/history-of-grand-targhee-through-the-years; maker as above
    'Blackfoot': ['Quad', 2016, 'Doppelmayr', 3120, 1200, 7, 'It replaced a double chair from the 1970s. The resort sold the old chairs for $500 each.'], // liftblog.com/2016/08/16/grand-targhee-begins-construction-of-blackfoot-quad
    'Sacajawea': ['High-speed quad', 2001, 'Garaventa CTEC', 3891, 1276, null, 'This was the first lift on Peaked Mountain. It opened up 500 more acres, but the top of the mountain was still only for snowcat trips.'], // liftblog.com/2021/04/20/grand-targhee-selects-doppelmayr-d-line-for-peaked-mountain
    'Colter': ['High-speed six-pack', 2022, 'Doppelmayr', 4774, 1815, null, 'It opened on November 25, 2022, earlier than planned, because so much snow had already fallen. Before that, you needed a snowcat to ski up here.'], // grandtarghee.com/the-history-of-grand-targhee
  },
  snowbird: { // liftblog.com/snowbird; facts from snowbird.com/history and skiutah.com, Ski Utah Resort Histories: Snowbird, unless a source is given
    'Aerial Tram': ['Aerial tram', 1971, 'Garaventa', 8395, 2900, 4.3, 'It opened on December 23, 1971. In 2023 it got balconies on the roof, so you can ride up standing outside.'],
    'Peruvian': ['High-speed quad', 2006, 'Doppelmayr CTEC', 8031, 2421, 8, 'At the top there’s a 600-foot tunnel through the mountain. A moving carpet carries you through it to Mineral Basin.'],
    'Gadzoom': ['High-speed quad', 1997, 'Garaventa CTEC', 6457, 1823, 6.5, 'This was Snowbird’s first high-speed quad. It took the place of a double called Gad 1, which needed over 13 minutes for the ride.'],
    'Gad 2': ['High-speed quad', 2013, 'Doppelmayr', 4017, 1242, 4, 'The first Gad 2 opened with the resort in 1971 and ran for 42 years. This one takes about half as long to get to the top.'],
    'Little Cloud': ['High-speed quad', 2012, 'Doppelmayr', 3204, 1302, 3.3, 'It’s steep. It climbs about 1,300 feet in just over 3 minutes.'],
    'Mid-Gad': ['Double', 1980, 'Doppelmayr', 4287, 1315, 8.6, 'You can get off partway up, on the easier slopes. That’s why there’s a station in the middle.'], // the stop: also on the resort's trail map
    'Mineral Basin': ['High-speed quad', 1999, 'Garaventa CTEC', 3515, 1435, 3.5, 'It’s on the back of the mountain, so getting the parts there was hard. Snowcats hauled some of them, and the tram was turned into a crane for the top station.'],
    'Baldy': ['High-speed quad', 2001, 'Garaventa CTEC', 3482, 1019, 4.4, 'This lift connected Snowbird to Alta. It was ready just before the 2002 Winter Olympics in Salt Lake City.'],
    'Wilbere': ['Quad', 2024, 'Doppelmayr', 2517, 755, 5.6, 'The old Wilbere had two seats and ran from 1971 to 2024. This one is longer, because the bottom was moved down to Creekside.'],
    'Baby Thunder': ['Double', 1995, 'Doppelmayr', 1966, 638, 4.6, 'It’s one of the last two double chairs at Snowbird. The other is Mid-Gad.'],
    'Chickadee': ['Quad', 2026, 'Skytrac', 739, 128, 2, 'It was built in just 76 days. The old Chickadee had two seats and ran for 54 years.'], // snowbrains.com, Skytrac Inc. finishes new Chickadee lift
  },
  burke: { // newenglandskihistory.com, unless a source is given
    'Mid-Burke Express': ['High-speed quad', 2011, 'Leitner-Poma', 5889, null, 8, 'Burke first planned to buy a used lift from Ascutney, another ski area in Vermont. It got this new one instead, which opened on Christmas Eve in 2011.'], // length: skiresort.com; time: nyskiblog.com
    'Sherburne Express': ['High-speed quad', 2005, 'Leitner-Poma', 3807, 563, null, 'Some of its towers are older than the lift. They were left over from the double chair that used to be here.'],
    'T-Bar': ['T-bar', 2017, 'Leitner-Poma', 3273, 1096, 6.5, 'It took the place of a Poma, a lift that pulls you up on a little disk. Burke’s first Poma opened in January 1956, one day after its first rope tow.'], // time: from its length and speed
    'J-Bar': ['J-bar', 1980, 'Hall', null, null, null, 'It was probably rebuilt from an old T-bar. A T-bar pulls two people at a time, and a J-bar pulls one.'],
  },
  revelstoke: {
    'Revelation Gondola': ['Gondola for 8', 2007, 'Leitner-Poma', 11207, 3871, 9.3, 'It was built from the top down. The upper half opened with the resort in 2007, and the lower half, from the village, a year later. You get out in the middle and change cabins.'], // both halves added up, without the change
    'Stoke': ['High-speed quad', 2007, 'Leitner-Poma', 6240, 2077, 6.2, 'This was the resort’s first chairlift. It opened with the resort on December 21, 2007.'], // Wikipedia
    'Ripper': ['High-speed quad', 2008, 'Leitner-Poma', 6168, 1732, 6.2, 'It opened up the north side of the mountain in the resort’s second season. It got 20 more chairs in 2019.'],
    'Stellar': ['Quad', 2019, 'Leitner-Poma', 1463, 427, 3.3, 'It’s the only chairlift here that isn’t high-speed. It came with six new runs, three green and three blue.'], // runs: kelownacapnews.com, Sept 2019
  },
  nubsnob: { // years: nubsnob.com/history. Lengths and climbs: lift-world.info for Red, Brown, Black and Gray, skiresort.com for the rest
    'Red Lift': ['Quad', 1993, 'Riblet', 1621, 276, 3.8, 'It took the place of a blue double chair called Dories. That lift is thought to live on as the Purple Lift, at the bottom of the hill.'], // Purple: comments on liftblog.com/purple-nubs-nob-mi
    'Green Lift': ['Quad', 2023, 'Skytrac', 1732, null, null, 'A helicopter set two of its towers in place. The resort chose not to buy a high-speed lift, because it would have saved only two minutes a ride.'], // liftblog.com, green-nubs-nob-mi-2 and Sept 2022
    'Yellow Lift': ['Triple', 1989, 'Riblet', 1280, null, null, 'The double chair it replaced is said to be still running at Mt. Holiday, a small ski area in Traverse City.'], // liftblog.com/yellow-nubs-nob-mi, a comment
    'Purple Lift': ['Double', 1994, 'Poma', 984, null, null, 'It’s free to ride. It serves the beginner area, and Riblet, another lift company, rebuilt parts of it.'], // liftblog.com/purple-nubs-nob-mi
    'Orange Lift': ['Quad', 2026, 'Skytrac', 2165, null, null, 'The first Orange Lift, a triple, opened this side of the mountain in 1979, with five runs. This new one replaced it in 2026.'], // nubsnob.com, home page and history; maker and triple: liftblog.com/orange-nubs-nob-mi
    'Brown Lift': ['Triple', 1991, 'Riblet', 1744, 295, 4.1, 'It was added to help out the Orange Lift next to it, and it runs only at busy times.'], // liftblog.com/brown-nubs-nob-mi
    'Black Lift': ['Quad', 1997, 'Riblet', 1460, 282, 3.7, 'This was the first lift on Pintail Peak. The peak opened in 1997 with 12 runs.'],
    'Gray Lift': ['Triple', 2008, null, 1542, 279, null, 'It looks like a Riblet, but it was built after that company had closed.'], // liftblog.com/gray-nubs-nob-mi
    'JB Arena Rope Tow': ['Rope tow', null, null, 722, null, null, 'The race arena took the place of a Super Pipe, a giant halfpipe made of snow. The pipe was retired in 2010.'], // nubsnob.com/history
  },
  solitude: { // years, makers and lengths: skiresort.com and lift-world.info, where they agree; climbs: worked out from USGS ground heights
    'Eagle Express': ['High-speed six-pack', 2023, 'Doppelmayr', 4734, 1326, null, 'The lift it replaced opened in 1989 and was the first high-speed chairlift in Utah. The resort auctioned the old chairs and put about $150,000 into a fund for its workers.'], // skiutah.com, Solitude Mountain Completes Two Major Projects
    'Summit Express': ['High-speed quad', 2015, 'Doppelmayr', 5098, 1333, null, 'The first Summit lift, a double from 1982, was what opened Honeycomb Canyon to people riding a lift.'], // skiutah.com, Ski Utah Resort Histories: Solitude; lifestyleprops.com/solitude-history; lift-world.info
    'Apex Express': ['High-speed quad', 2008, 'Doppelmayr', null, 842, null, 'When the Summit Express was new, the resort built a run from the top of this lift to the bottom of that one, so you can go from one to the other.'], // ksl.com, Dine inside a yurt, enjoy new ski run
    'Moonbeam Express': ['High-speed quad', 2008, 'Doppelmayr', null, 654, null, 'It took the place of a regular quad that ran for only four years. The resort put 29 of the old chairs up for auction in 2024.'], // liftblog.com, Sept 2024
    'Powderhorn II': ['Quad', 2009, 'Doppelmayr', null, 1112, null, 'In 2023 the resort named the three lifts it wants to replace next. This was one of them, with Link and Sunrise.'], // liftblog.com, June 2023; year: skiresort.com and lift-world.info
    'Honeycomb Return': ['Quad', 2002, 'Doppelmayr', 1299, 646, null, 'It carries you back out of Honeycomb Canyon. It opened only after a long study of what it would do to the environment.'], // lifestyleprops.com/solitude-history
    'Sunrise': ['Triple', 1977, 'Thiokol', null, 809, null, 'In 2018 the plan was to replace it with a high-speed quad the next summer. That didn’t happen, and it’s the oldest chairlift here.'], // liftblog.com, June 2018; year and maker: skiresort.com
    'Link': ['Double', 1988, 'CTEC', 1247, 146, null, 'It links the Moonbeam base with the slopes above the village. The company that planned it says it was also meant to give beginners a place of their own.'], // liftblog.com/link-solitude-ut, a comment by the planner
  },
};
