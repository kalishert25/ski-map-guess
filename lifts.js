// The lifts asked for in "Name the lifts", and what the card says about each one after it's found.
// 'Name on the map': [type, year it opened here, maker, length in feet, climb in feet, minutes to ride, fun fact].
// null: no reliable source. A name also covers its pieces on the map, such as Stage 1 and Stage 2, or Upper and Lower.
// Figures: Lift Blog's table for each mountain (liftblog.com/<mountain>), and for Vermont also newenglandskihistory.com.
// Facts come from the same two unless a source is given.
window.LIFTS = {
  gore: {
    'Northwoods Gondola': ['Gondola for 8', 1999, 'Poma', 7208, 1703, 6.6, 'It replaced Gore\u2019s old red gondola, a four-seat Von Roll from the late 1960s. That one was two miles long, went all the way to the top of Gore, and took about 16 minutes. This one goes to Bear Mountain instead.'],
    'Adirondack Express': ['High-speed quad', 2014, 'Leitner-Poma', 7079, 1494, 6.4, 'It replaced a real oddity: a high-speed triple from 1984, built with Von Roll and Hall parts. It was the only high-speed triple in the East, and it got too hard to find parts for.'], // glensfalls.com business journal, May 2014; Wikipedia; remontees-mecaniques.net
    'North Quad': ['Quad', 1997, 'Garaventa CTEC', 3750, 733, 8.3, 'It took over from a two-seat chair that opened in 1963. The new one carries more than twice as many people an hour.'],
    'Topridge Quad': ['Quad', 2025, 'Skytrac', 4037, 997, 9, 'The triple chair here before it was secondhand. It ran at Whiteface first, then moved to Gore in 2002.'],
    'Village Chair': ['Triple', 2007, 'Partek', null, null, null, 'People have skied the North Creek Ski Bowl with a lift since 1946, but this was its first chairlift. When it opened, the Ski Bowl had been closed for almost 30 years.'], // Gore's timeline
    'Hudson Chair': ['High-speed quad', 2024, 'Leitner-Poma', 3550, 891, 3.2, 'The first Hudson Chair, a triple from 2010, is what joined the old Ski Bowl to the rest of Gore. It lasted only 14 years before this faster one took its place.'],
    'Burnt Ridge Quad': ['High-speed quad', 2008, 'Leitner-Poma', 6096, 1437, 5.5, 'It opened along with a whole new mountain to ski, Burnt Ridge. That stretched Gore\u2019s vertical drop to 2,300 feet.'], // Gore's timeline
    'Sunway': ['Quad', 2020, 'Skytrac', 3232, 591, 7.2, 'It\u2019s slower than the two-seat chair it replaced, but it moves twice as many people an hour.'],
    'J-Bar': ['J-bar', 1963, 'Hall', 358, 35, null, 'This is Gore\u2019s oldest lift that still runs, and its smallest. It climbs just 35 feet.'],
    'Bear Cub': ['Quad', 2023, 'Skytrac', 1914, 226, 5.5, 'It creeps along at 250 feet a minute, less than a quarter of the gondola\u2019s speed, and a moving carpet helps beginners get on. It replaced a Poma that pulled you up by a disk between your legs.'],
    'High Peaks Quad': ['Quad', 2020, 'Leitner-Poma', 3537, 902, 7.9, 'The two-seat chair before it ran for 54 years, from 1966 to 2020.'],
    'Straight Brook Quad': ['Quad', 1995, 'Garaventa CTEC', 2755, 913, 6.1, 'This is the ride to The Rumor. It runs right beside the path of the old red gondola, which carried people up here until 1999.'], // Wikipedia
  },
  whiteface: {
    'Freeway': ['Double', 1978, 'Hall', 3935, 1458, 8.5, 'It opened in time for the 1980 Winter Olympics, when the ski races were held here. It\u2019s now Whiteface\u2019s oldest lift.'],
    'Cloudsplitter Gondola': ['Gondola for 8', 1999, 'Doppelmayr', 8487, 2432, 7, 'It was the first lift to go from the base to the top of Little Whiteface in one ride. \u201cCloud-splitter\u201d is also what people say Tahawus means, an old name for Mount Marcy, New York\u2019s highest peak.'], // Wikipedia, Mount Marcy
    'Warhorse': ['Quad', 2021, 'Skytrac', 1838, 322, 4.1, 'It\u2019s named after Andrew Weibrecht, a local skier who won two Olympic medals. His nickname is Warhorse because of how hard he attacks a race course.'], // lakeplacidlegacysites.com, Jan 2022
    'Little Whiteface': ['Double', 2025, 'Skytrac', 4497, 1555, 8.2, 'It replaced two chairlifts at once. They ran side by side and shared the same towers.'],
    'Falcon Flyer': ['Quad', 2020, 'Skytrac', 1674, 249, 3.7, 'It has a moving carpet that carries you along as the chair comes around, which makes it much easier for beginners to get on.'], // whiteface.com
    'Face Lift': ['High-speed quad', 2002, 'Doppelmayr CTEC', 6254, 1316, 6.3, 'It cut the ride in half. The triple chair before it took 12 and a half minutes, and then it got shipped off to Gore.'],
    'Summit Quad': ['Quad', 1997, 'Garaventa CTEC', 4290, 1852, 8.6, 'This one is steep. It climbs 1,852 feet, more than any other chairlift at Whiteface, and only the gondola beats it.'],
    'Lookout Mountain': ['Triple', 2008, 'Doppelmayr CTEC', 4125, 1560, 8.3, 'It opened a whole new part of the mountain, with three new trails to go with it.'],
    'The Notch': ['High-speed quad', 2023, 'Doppelmayr', 4382, 719, 4.4, 'It starts by the Bear Den Lodge, where beginners ski, and goes to the middle of Whiteface. There\u2019s a stop partway if you don\u2019t want to go the whole way.'], // unofficialnetworks.com, July 2023
  },
  madriver: {
    'Practice Slope Chair': ['Double', 1972, 'Mueller', 1319, 288, 2.7, 'It replaced a T-bar in 1972. Mad River hasn\u2019t added another chairlift since.'],
    'Sunnyside Chair': ['Double', 1961, 'Mueller', 4300, 1405, null, 'Is it still the same lift? The bottom station was replaced in the 1980s, the towers and chairs in 1998, and the middle station in 2024.'],
    'Birdland Chair': ['Double', 1966, 'Mueller', 2400, 500, 4.8, 'The easier trails around it are named after birds: Duck, Robin, Wren, Lark, Loon and Partridge.'],
    'Single Chair': ['Single', 1948, 'American Steel & Wire', 5234, 1972, 8.7, 'You ride up alone, one person to a chair. When it needed rebuilding in 2007, a two-seat chair would have cost less. The skiers who own the mountain raised about $1.7 million to rebuild the single instead.'], // madriverglen.com; savingplaces.org
    'Handle Tow': ['Handle tow', null, null, 130, 22, .7, 'This is the whole ride: 130 feet long and about 40 seconds. You hold a handle and it pulls you up Callie\u2019s Corner, the spot for first-timers.'], // 2022 trail map; skiresort.info
  },
  plattekill: {
    'Sunshine Triple Chair': ['Triple', 1974, 'Hall', 2668, 844, 5.6, 'For about 50 years, a big hanging weight kept this lift\u2019s cable tight. In 2026 it was finally swapped for hydraulics.'],
    'Northface Double Chair': ['Double', 2002, 'Hall', null, null, null, 'It came secondhand from Belleayre, just down the road, where it carried skiers to the summit until 1999. Here it replaced a T-bar.'],
  },
  belleayre: {
    'Hawk Quad': ['Quad', 1999, 'Garaventa CTEC', 3635, 945, 8.1, 'It used to be called the Tomahawk. There\u2019s a stop partway up, so you can get off early.'],
    'Overlook Quad': ['Quad', 2023, 'Doppelmayr', 3412, 896, 7.6, 'It replaced a triple chair from 1986 with a much plainer name: Lift 7. The new one starts farther down the hill.'],
    'Belleayre Express': ['High-speed quad', 2006, 'Doppelmayr CTEC', 5196, 1138, 5.2, 'Its great-great-grandparent was New York\u2019s first chairlift. That one started in January 1950, when the lieutenant governor pushed a button. Hundreds of people rode it that day, but there wasn\u2019t enough snow to ski.'], // nyskiblog.com, The History of Belleayre Ski Center
    'Lightning Quad': ['Quad', 2019, 'Doppelmayr', 3512, 447, 7.8, 'It took the place of two chairlifts that ran side by side since 1982. Their names were Lift 1 and Lift 2.'],
    'Catskill Thunder Gondola': ['Gondola for 8', 2017, 'Doppelmayr', 6391, 1339, 6.4, 'It was the first gondola in the Catskills. Before it, you couldn\u2019t get from the bottom of Belleayre to the top in one ride.'], // belleayre.com; nyskiblog.com
  },
  hunter: {
    'Kaatskill Flyer': ['High-speed six-seater', 2010, 'Leitner-Poma', 5400, 1477, 5.4, 'It was the first six-seat high-speed chair in New York. The lift it replaced didn\u2019t go far: it\u2019s still here at Hunter, under a new name.'], // nyskiblog.com; Wikipedia
    'F Lift': ['Triple', 1984, 'Poma', 2950, 1010, 5.9, 'There was an F Lift before this one, with two seats. In 1984 it was moved to Hunter West and became the Y Lift.'],
    'Broadway Express': ['High-speed six-seater', 2024, 'Leitner-Poma', 2979, 534, 3, 'It cut the ride from about six minutes to three. The old Broadway chair got a second life across the mountain.'],
    'H Lift': ['Double', 1972, 'Heron-Poma', 1793, 205, 3.6, 'It\u2019s from 1972, which makes it the oldest chairlift still running at Hunter.'],
    '20th Century Limited': ['Quad', 1996, 'Poma', 1393, 171, 3.1, 'It shares its name with a famous express train that ran between New York and Chicago. At its fastest, the train took 16 hours. This takes three minutes.'], // Wikipedia, 20th Century Limited
    'Northern Express': ['High-speed six-seater', 2018, 'Leitner-Poma', 3245, 1030, 3.3, 'It opened the day after Christmas in 2018, along with all of Hunter North. The new area made Hunter a third bigger.'], // nyskiblog.com
    'Zephyr Express': ['High-speed quad', 2011, 'Poma', 3800, 1295, null, 'It used to be the Snowlite Express, Hunter\u2019s main lift from 1987 to 2010. When the Kaatskill Flyer took its place, it was fixed up and moved over here.'], // Wikipedia; nyskiblog.com
    'Otis Quad': ['Quad', 2024, 'Poma', 2148, 400, 4.8, 'This is the old Broadway chair. When Broadway got a faster lift in 2024, Hunter moved the old one here instead of scrapping it.'], // iskiny.com
    'Highlands Poma': ['Poma', null, 'Poma', null, null, null, 'It was a tiny one, with only three towers. It had been taken out by 2025.'],
  },
  stowe: {
    'Sensation Quad': ['High-speed quad', 2005, 'Leitner-Poma', 5889, 1454, 5.4, 'It replaced the Big Spruce chair, a two-seater that carried people up Spruce Peak for about 50 years.'],
    'Gondola': ['Gondola for 8', 1991, 'Poma', 7664, 2100, 6.4, 'Stowe\u2019s first gondola opened in 1968, with four seats in each cabin. They picked a gondola because it was about 50% faster than a chairlift and kept people out of the wind.'],
    'FourRunner Quad': ['High-speed quad', 2011, 'Doppelmayr', 5882, 2046, 5.9, 'The first chairlift on this side of Stowe opened in 1940 and was called the longest and highest in the world. It broke down on its first day, with dozens of reporters on it.'],
    'Toll House Double': ['Double', 1983, 'Doppelmayr', 6400, 890, 12.8, 'Bring a snack. At almost 13 minutes, it\u2019s the longest ride at Stowe. This is also where Stowe\u2019s first lift started, a rope tow in 1937.'],
    'Sunrise Six': ['High-speed six-seater', 2022, 'Doppelmayr', 4476, 1214, 4.5, 'It cut the ride in half. The triple chair before it took more than nine minutes.'],
    'Lookout Double': ['Double', 1979, 'Riblet', 5341, 1750, 10.7, 'It\u2019s Stowe\u2019s oldest lift. The ride takes almost 11 minutes, while the FourRunner next door goes higher in six.'],
    'Over Easy Gondola': ['Gondola', 2006, 'Leitner-Poma', 1483, 15, 1.9, 'It climbs 15 feet. That\u2019s it. It\u2019s only there to carry people across the road between Mount Mansfield and Spruce Peak.'],
    'Sunny Spruce Quad': ['High-speed quad', 2004, 'Leitner-Poma', 3769, 865, 3.4, 'It was the first high-speed chair on the Spruce Peak side. The two-seater it replaced dated back to 1963.'],
    'Meadows Quad': ['Quad', 2014, 'Doppelmayr', 1734, 432, 4.3, 'It replaced two chairlifts that ran side by side. Stowe also used to have an alpine slide on this side, where you rode a sled down a track in the summer.'],
    'Adventure Triple': ['Triple', 2004, 'Leitner-Poma', 980, 127, 3.3, 'It\u2019s the slowest lift at Stowe, on purpose. It moves at 300 feet a minute so beginners can get on and off.'],
  },
  killington: {
    'Sunrise Village Triple': ['Triple', 1982, 'Yan', 3088, 434, 5.6, 'It used to be the longest triple chair in the world, at 9,243 feet. In the 1990s they took out the bottom two thirds.'],
    'Skyeship Express Gondola': ['Gondola for 8', 1994, 'Poma', 12953, 2522, 10.8, 'It runs in two stages and is almost two and a half miles long. When it opened, it was called the first gondola in the world with heated cabins, and artists designed the outsides.'], // mountaintimes.info, Jan 2025; Killington
    'K-1 Express Gondola': ['Gondola for 8', 1997, 'Poma', 6453, 1642, 6.5, 'Killington Peak\u2019s first lift was a chairlift from 1960. That summer they hung two gondola cabins on it for sightseers, and stopped the whole lift every time one got to the end.'],
    'Ramshead Express Quad': ['High-speed quad', 1996, 'Poma', 5499, 1073, 5, 'The first Ramshead chair broke down in its first winter. Workers called three cities to find parts, then drove through a snowstorm to meet the planes. The parts got here before sunrise.'],
    'North Ridge Quad': ['Quad', 2019, 'Leitner-Poma', 2295, 587, 5.1, 'It replaced a chair from 1972, first called the Glades Triple. That was only the second triple chair in Vermont.'],
    'Skye Peak Express Quad': ['High-speed quad', 2008, 'Leitner-Poma', 4926, 1525, 4.9, 'The older, slower quad on this route took almost 11 minutes. This one takes about five.'],
    'Snowshed Express Quad': ['High-speed quad', 1987, 'Yan', 3532, 549, 3.9, 'It\u2019s Killington\u2019s oldest high-speed chair. The company that built it was Yan, but in 1994 Poma came in and replaced the parts that grip the cable.'],
    'Snowdon Six Express': ['High-speed six-seater', 2018, 'Leitner-Poma', 4428, 1114, 4.4, 'Each chair has a bubble you can pull down to stay out of the wind. The quad it replaced was moved over to South Ridge.'],
    'Needle\u2019s Eye Express Quad': ['High-speed quad', 1996, 'Poma', 3590, 990, 4, 'The chair before it was a hand-me-down. It was the first lift on Killington Peak, moved here in the 1970s.'],
    'Canyon Quad': ['Quad', 'Early 1990s', 'Yan', 3638, 1193, null, 'It came secondhand from Steamboat, in Colorado. It got new towers and chairs when it moved.'],
    'Bear Mountain Quad': ['Quad', 1979, 'Yan', 2858, 1184, 5.2, 'It was born a triple. In 1984 they rebuilt it with four seats to a chair.'],
    'Snowshed Double': ['Double', 1987, 'Yan', 3280, 529, 7.3, 'In the 1960s, Snowshed had three two-seat chairlifts for beginners. This is the last double left.'],
    'Superstar Express Six': ['High-speed six-seater', 2025, 'Doppelmayr', 3459, 1201, 3.5, 'It cost about $12 million. While it was being built, the World Cup ski races that Killington usually hosts went to Colorado for a year.'], // vermontbiz.com
    'Snowdon Triple': ['Triple', 1973, 'Heron-Poma', 4435, 1070, 9.9, 'It ran for 53 winters and took its last ride in March 2026. A new quad opened in its place that November.'], // unofficialnetworks.com, Nov 2026
    'Northbrook Quad': ['Quad', 1996, 'Poma', 2279, 401, 5.1, 'It climbs 401 feet, the least of any chairlift at Killington.'],
    'South Ridge Quad': ['Quad', 2018, 'Poma', 3979, 863, null, 'The old lift here was shaped like a triangle. The chairs turned a corner halfway up, then came down a different way. This one is a plain straight line, built from the old Snowdon Quad.'],
    'Alpine Training Venue Poma': ['Poma', 2018, 'Poma', 2000, 462, null, 'It\u2019s older than it looks. It was the Upper Snowdon Poma, one of the two lifts running on Killington\u2019s first day in 1958.'],
  },
  snowridge: {
    'Snow Pocket T-Bar': ['T-bar', 1958, 'Hall', null, null, null, 'Before the T-bar there was a Poma here, put up in 1954. It\u2019s said to be the first one sold in the United States.'], // tughill.org history of Snow Ridge
    'North Chair': ['Double', 1960, 'Hall', null, null, null, 'Lift fans call it a Frankenlift, because it\u2019s put together with parts from several companies. After a tornado hit in 2023, it was the last lift to get running again.'],
    'Little Mountain Chair': ['Double', 1964, 'Hall', 1198, 218, null, 'A tornado with 140 mph winds hit Snow Ridge in August 2023, and this lift was one of the worst damaged. Volunteers and other ski areas helped put the mountain back together that fall.'],
    'Ridge Runner Chair': ['Double', 1996, 'Hall', null, null, null, 'It came secondhand from another mountain. They put it right next to a T-bar that went the same way.'],
  },
  hickory: {
    'T-Bar': ['T-bar', 1964, 'Hall', 1734, 325, null, 'Skiers from the 10th Mountain Division, the Army\u2019s ski troops, started Hickory in 1946. It has never had a chairlift.'], // adirondackexplorer.org; nyskiblog.com
    'Poma 1': ['Poma', null, 'Poma', 2200, null, 4.7, 'It goes right up the main slope, the Hunny Run. The lodge has a long front porch where you can sit and watch it. Hickory got its first Poma in 1955.'], // nyskiblog.com; adirondackexplorer.org
    'Poma 2': ['Poma', null, 'Poma', 2400, null, null, 'This is the one that takes you to the top. The lifts sat still for about eight years, until fans helped get them running again in January 2024.'], // adktaste.com; snowbrains.com
    'Pony Lift': ['Rope tow', null, null, null, 45, 1.8, 'It\u2019s the beginner lift. It climbs about 45 feet, on a mountain known for being steep.'], // skiresort.info
  },
  jaypeak: {
    'Aerial Tram': ['Tram for 60', 1966, 'Von Roll', 7779, 1952, 4, 'It\u2019s the only aerial tram in Vermont, and it has just two cabins. When one goes up, the other comes down.'], // remontees-mecaniques.net
    'Flyer Express Quad': ['High-speed quad', 1999, 'Leitner', 7350, 1620, 6.7, 'It was Jay Peak\u2019s first high-speed chairlift. The two-seater before it was shorter but still took 10 minutes.'],
    'Bonaventure Quad': ['Quad', 1987, 'Doppelmayr', 4650, 1370, 9.5, 'It replaced Jay Peak\u2019s very first chairlift, a two-seater from 1960.'],
    'Taxi Quad': ['Quad', 2012, 'Doppelmayr', 1778, 312, null, 'A short taxi ride can still be pricey. It\u2019s about a third of a mile long and cost a little over a million dollars.'],
    'Jet Triple Chair': ['Triple', 1985, 'Doppelmayr', 3500, 1160, 7.3, 'Before the chair there was the Jet T-bar. One skier remembers that it would launch you right off the ground at the start.'],
    'Metro Quad': ['Quad', 2002, 'Doppelmayr', 2835, null, null, 'It came secondhand from Sugarbush, another ski area in Vermont.'],
    'Village Double Chair': ['Double', 1995, 'Hall and Borvig', 2396, null, null, 'It came from Camelback, in Pennsylvania. It\u2019s a mix of two companies: the stations at each end are Borvig, and the towers and chairs are Hall.'],
  },
  smuggs: {
    'Madonna 1 Lift': ['Double', 1963, 'Hall', 6719, 2150, null, 'It was put up by helicopter, and it was one of the biggest chairlifts in the East. It\u2019s still just two seats wide.'],
    'Sterling Lift': ['Double', 1964, 'Hall', 5700, 1500, null, 'Before this, you had to ride two Pomas in a row to get up Sterling Mountain.'],
    'Madonna 2 Lift': ['Double', 1979, 'Hall', 4567, 1159, 9.1, 'In the 1960s the whole ski area was renamed Madonna Mountain, after a ski town in Italy called Madonna di Campiglio. The lifts kept the name.'],
    'Village Lift': ['Double', 1967, 'Hall', 5155, 1065, null, 'It opened Morse Mountain in 1967, along with four trails. The village at the bottom got started at the same time.'],
    'Mogul Mouse\u2019s Magic Lift': ['Double', 1993, 'Hall', 4595, null, null, 'It came from Timber Ridge, a Vermont ski area that had closed.'],
    'Morse Highlands Lift': ['Double', 1999, 'Hall', 1405, null, null, 'It\u2019s two lifts in one. They built it from the parts of two old chairlifts from Loon, in New Hampshire.'],
    'Sterling T-Bar': ['T-bar', 1994, 'Hall', 1298, null, null, 'It\u2019s secondhand, and it may have gone to college first. Lift historians think it came from Colgate University in New York.'],
  },
  jackson: {
    'Apres Vous High Speed Quad': ['High-speed quad', 1999, 'Poma', 5097, 1748, 5.1, 'Apr\u00e8s vous is French for \u201cafter you\u201d. The first chair here opened with the resort in 1965 and took more than twice as long.'],
    'Aerial Tram': ['Tram for 100', 2008, 'Garaventa', 12463, 4084, 6.2, 'The first tram, nicknamed Big Red, opened in 1966 and held about 60 people. This one cost about $31 million. There\u2019s a cabin at the top that\u2019s famous for its waffles.'], // Wikipedia; enr.com
    'Bridger Gondola': ['Gondola for 8', 1997, 'Poma', 8730, 2730, 7.3, 'In 2006, the year the old tram shut down, it got 18 more cabins to help carry everyone.'],
    'Thunder Quad Chair': ['High-speed quad', 2022, 'Leitner-Poma', 3645, 1454, 3.6, 'It cut the ride exactly in half. The old Thunder chair took 7.2 minutes, and this one takes 3.6.'],
    'Teewinot High Speed Quad': ['High-speed quad', 1996, 'Poma', 2679, 405, 2.7, 'It was Jackson Hole\u2019s first high-speed chair. It\u2019s on the beginner slopes, not the steep stuff.'],
    'Casper Bowl High Speed Quad': ['High-speed quad', 2012, 'Leitner-Poma', 3389, 1041, 3.4, 'It replaced a triple chair from 1974 and cut the ride from seven and a half minutes to about three and a half.'],
    'Sublette Quad Chair': ['High-speed quad', 2024, 'Leitner-Poma', 4005, 1600, 4, 'The chair before it climbed the same steep slope for 37 winters. This one does it in half the time.'],
    'Marmot Double': ['Double', 2011, 'Doppelmayr CTEC', 3281, 1208, 6.9, 'It started out as a stand-in for the tram. When the old tram closed, this chair was built near the summit so people could still ski up there. Then the new tram opened, and it was moved down here.'], // Wikipedia
    'Union Pass Quad': ['Quad', 2000, 'Garaventa CTEC', 1814, 255, 4, 'It took over from a Poma that pulled people up here through the 1990s.'],
    'Moose Creek Quad': ['Quad', 2000, 'Garaventa CTEC', 1208, 187, 2.7, 'It\u2019s Jackson\u2019s shortest chairlift, with only 20 chairs.'],
    'Teton Lift': ['High-speed quad', 2015, 'Doppelmayr', 4069, 1722, 4.1, 'It opened for the resort\u2019s 50th birthday. Before that, you had to hike to ski here.'], // jacksonhole.com
    'Eagle\u2019s Rest': ['Quad', 2019, 'Skytrac', 1584, 281, 4, 'The first Eagle\u2019s Rest chair was one of three that opened the resort in 1965. It ran for about 50 years.'], // Wikipedia
    'Sweetwater Gondola': ['Gondola for 8', 2016, 'Doppelmayr', 4339, 1275, 7.5, 'The lift it replaced was a triple chair bought secondhand from Winter Park, in Colorado.'],
  },
};
