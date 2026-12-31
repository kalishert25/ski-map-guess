// The best-known trails on each mountain, for the Famous round, each with the fun fact shown once it's placed. A name covers
// its Upper and Lower pieces too: "Goat" is Upper Goat, Goat and Lower Goat. A trail needs a story with a source to be here,
// so well-known runs without one are left out, and a mountain with none has no Famous round. The source follows each fact.
window.FAMOUS_TRAILS = {
  gore: {
    'The Rumor': 'While it was being cut, locals kept asking “Have you heard the rumor?”, and the name stuck. The top was first meant to take another line, but that was so steep the crew stopped early and changed direction.', // name: skimag.com/ski-resort-life/gores-encore; route: told by the game's owner
    'Twister': 'Gore’s longest run, and the one that hosts the most races.', // en.wikipedia.org/wiki/Gore_Mountain_(ski_resort); length checked against our map
    'Topridge': 'Named for Camp Topridge, the Adirondack estate of cereal heiress Marjorie Merriweather Post. Her guests came by floatplane or boat, then rode a funicular up to the lodge.', // en.wikipedia.org/wiki/Camp_Topridge
    'Showcase': 'Named in a contest. The winner’s prize was a lifetime pass.', // told by the game's owner
    'Sagamore': 'Named for Great Camp Sagamore, once the retreat of Alfred Gwynne Vanderbilt, who died in the sinking of the Lusitania in 1915.', // en.wikipedia.org/wiki/Great_Camp_Sagamore
    'Uncas': 'Named for Camp Uncas, an Adirondack Great Camp that the banker J. P. Morgan bought in 1896.', // en.wikipedia.org/wiki/Camp_Uncas
    'Tahawus': 'Named for a ghost town nearby. Theodore Roosevelt was hiking close to it in 1901 when word came that President McKinley was dying. He learned he was president at the North Creek train station, just below Gore.', // en.wikipedia.org/wiki/Tahawus,_New_York
    '46er': 'Named for the 46 High Peaks of the Adirondacks. Hikers who climb them all are called 46ers.', // en.wikipedia.org/wiki/Gore_Mountain_(ski_resort)
    'Backwoods': 'Gore asked the public to name this one in 2022, and “Backwoods” won.', // unofficialnetworks.com/2022/09/12/gore-mountain-new-ski-run
    'Pine Knot': 'Named for Camp Pine Knot, the first of the Adirondack Great Camps. A college bought it in 1947 for one dollar.', // en.wikipedia.org/wiki/Camp_Pine_Knot; en.wikipedia.org/wiki/Gore_Mountain_(ski_resort)
    'Pete Gay': 'Named for Pete Gay Mountain, close by. Who was Pete Gay? Even a local guide couldn’t say.', // kids.kiddle.co/Gore_Mountain_(ski_resort); adirondackexplorer.org, Gore-to-Garnet traverse
  },
  whiteface: {
    'Skyward': 'The women’s downhill at the 1980 Olympics started here. Austria’s Annemarie Moser-Pröll won it.', // lakeplacidnews.com 2018-02-02 Olympic Mountain; en.wikipedia.org/wiki/Alpine_skiing_at_the_1980_Winter_Olympics
    'Cloudspin': 'The men’s downhill at the 1980 Olympics started here. Austria’s Leonhard Stock won it.', // the same two
    'The Slides': 'These are the tracks of real landslides, and they open only when ski patrol says they’re safe. Some skiers call one of them Irene, after the 2011 hurricane, though it slid the spring before.', // whiteface.com/?p=2817; lakeplacid.com/story/2013/03/ski-or-ride-slides-whiteface-mountain
    'The Wilmington Trail': 'Whiteface’s longest run. It shares its name with a trail from the 1940s at Marble Mountain, the ski center that came before this one.', // nyskiblog.com/?p=32639
    "Rand's Last Stand": 'Named for Jay Rand, who jumped on skis at the Winter Olympics and later ran Whiteface.', // lakeplacid.com/story/2013/12/whiteface-mountain-insider
    "Hoyt's High": 'Named for Jim Hoyt Sr., a ski patroller who worked at Whiteface for more than 50 years. The name was announced at the mountain’s Ski Sweater Ball.', // nj.com/skiing/2008/12/lookout_below_new_mountain_to.html
    'Wilderness': 'It follows the route of a 1938 racing trail, cut 20 years before this ski area opened. It was New York’s first certified Class A race course.', // adirondacklife.com/2019/06/18/the-whiteface-chronicles; nyskiblog.com/?p=32639
    'Riva Ridge': 'It shares its name with a ridge in Italy. American ski troops climbed it in the dark one night in 1945 and surprised the Germans, who thought it couldn’t be done.', // army.mil/article/283277; npr.org/2007/09/21/14594652; the tie to this trail is by name
  },
  madriver: {
    'Paradise': 'Near the top you have to drop over a frozen waterfall about four feet high. The entrance isn’t marked, and the trail wasn’t on the official map until 2004.', // en.wikipedia.org/wiki/Mad_River_Glen
    'Chute': 'In 1956, crews used 2,500 pounds of dynamite to reshape the Chute and the Glade.', // newenglandskihistory.com/Vermont/madriverglen.php
    'Fall Line': 'One of the original trails. They were being cut in 1947, but November snow stopped the work and pushed the mountain’s opening back a year.', // madriverglen.com/history
    'Catamount': 'The 1954 college championship downhill started here. Chiharu Igaya of Japan, a Dartmouth student, won it.', // newenglandskihistory.com/Vermont/madriverglen.php
    'Antelope': 'Skiing all the way down Lower Antelope used to mean hiking back to the base. A new trail called Marten fixed that in 2015.', // madriverglen.com/history
    'Grand Canyon': 'In the winter of 1952-53, a new trail was cut to join it to Fall Line in time for a women’s championship race.', // newenglandskihistory.com/Vermont/madriverglen.php
    'Quacky': 'Named for Ken Quackenbush, who ran the mountain for years. He took the last ride on the original Single Chair in 2007.', // madriverglen.com/trail-names; madriverglen.com/history
    'Porcupine': 'Employees skied it on October 8, 1953, after an early snowfall.', // newenglandskihistory.com/Vermont/madriverglen.php
  },
  plattekill: {
    'Blockbuster': 'The lodge’s bar, the Blockbuster Lounge, is named after it. In the snowless winter of 1995, a newspaper found the owner walking the trail in the mud.', // stormskiing.com/p/podcast-140-plattekill-owners-danielle
    'Northface': 'The lift that replaced its old T-bar was secondhand: a chairlift from Belleayre, just down the road.', // nelsap.org/articles/plattekill.html; en.wikipedia.org/wiki/Plattekill_Mountain
    'Overlook': 'It’s an easy trail with a steep surprise at the end, which the owners have talked about smoothing out.', // stormskiing.com/p/podcast-140-plattekill-owners-danielle
    'Shredded Mozzarella': 'The lodge has a wooden moose on skis. Fans named it in a Facebook contest, and the winner was “Shredded Moosearella”, after this trail.', // firsttracksonline.com/2016/01/12/plattekill-moose-gets-fat-boy-skis
  },
  belleayre: {
    'Dot Nebel': 'Named for Dorothy “Dot” Nebel, an Olympian who helped lay out Belleayre’s first trails and ran its ski school for 17 years.', // trailforks.com/trails/dot-nebel-b; dailygazette.com 2019-03-21 Ski Lines
    'Onteora': 'Onteora is an old name for the Catskills, said to mean “land in the sky”. It may have been made up in the 1800s to attract tourists.', // en.wikipedia.org/wiki/Catskill_Mountains
    'Deer Run': 'It was made longer, and got its own skier bridge, when the gondola went in.', // en.wikipedia.org/wiki/Belleayre_Mountain
    'Winnisook': 'In Catskill legend, Winnisook was a Munsee man seven feet tall, known as “the big Indian”. The nearby hamlet is still called Big Indian.', // en.wikipedia.org/wiki/Big_Indian,_New_York
    'Pepacton': 'It shares its name with a village that’s now underwater. New York City flooded it and three others in the 1950s to make a reservoir.', // en.wikipedia.org/wiki/Pepacton_Reservoir
    'Belleayre Run': 'The first run by this name was cut in the 1930s, before there were any lifts. It went from the summit fire tower down to the village of Pine Hill.', // nyskiblog.com/directory/ski-area-history/belleayre-ski-center
  },
  hunter: {
    "Racer's Edge": 'In 1989 it got the first automated snowmaking system in the United States.', // en.wikipedia.org/wiki/Hunter_Mountain_(ski_area)
    'Belt Parkway': 'Hunter named many of its trails after New York City roads. This one is a highway famous for its traffic jams.', // web search 2026-12: articles on Hunter's trail names
    'Broadway': 'Another of Hunter’s New York City street names. The lift with the same name was replaced by a six-seater in 2024.', // en.wikipedia.org/wiki/Hunter_Mountain_(ski_area)
    'Jimmy Huega': 'Jimmie Heuga and Billy Kidd were the first American men to win Olympic medals in alpine skiing, in 1964. Heuga later had multiple sclerosis, and raised money for it with ski events called the Heuga Express.', // cubuffs.com and skiinghistory.org on Jimmie Heuga; OpenStreetMap calls this trail Heuga Express, and the spelling here is the resort map's
  },
  stowe: {
    'Starr': 'It has two Rs because it’s named for C. V. Starr, the insurance magnate who paid for much of early Stowe. It was first called International.', // Brian Lindner on The Octagon podcast, episode 11; newenglandskihistory.com/Vermont/stowe.php
    'Goat': 'When it was cut in 1960 it was called Chamois, or “Shammy”. It was renamed later, and nobody seems to know where the first name came from.', // The Octagon podcast, episode 11; newenglandskihistory.com/Vermont/stowe.php
    'National': 'It was cut in 1951 to get ready for the National Championships, which Stowe hosted the next March.', // Stowe Guide & Magazine 2013-14
    'Nosedive': 'It starts at the Nose of Mount Mansfield, whose ridge looks like a face lying on its back. It was once known for its Seven Deadly Turns, which were graded away in 1965.', // stowehistoricalsociety.org; The Octagon podcast, episode 11
    'Toll Road': 'The first recorded ski descent of Mount Mansfield was made here in 1914, by a Dartmouth librarian named Nathaniel Goodrich.', // archives.vtssm.com, Stowe: a community for skiing
    'Perry Merrill': 'Trail builder Charlie Lord didn’t want a trail named after himself, but his boss, state forester Perry Merrill, insisted. So Lord named the next one after Merrill.', // The Octagon podcast, episode 11
    'Hayride': 'Nobody knows where the name comes from. Stowe’s own ski historian has looked and found nothing.', // The Octagon podcast, episode 11
    'Chin Clip': 'Seen from far away, the first Chin Clip looked like a boxer’s scar on the mountain’s Chin. That trail has grown back into forest, and this one is newer.', // The Octagon podcast, episode 11
    'Whirlaway': 'Named for a racehorse that won the Triple Crown in 1941. The trail was cut in 1954, the year after he died.', // The Octagon podcast, episode 11
    'Tres Amigos Glades': 'Three friends cleared these glades without permission. So many people skied them that the resort made them official and named them after the three.', // The Octagon podcast, episode 11
    "Jake's Ride": 'Named for Jake Burton Carpenter, who founded Burton Snowboards. It used to be called Lullaby Lane.', // The Octagon podcast, episode 11
    "Houghton's": 'Mrs. Houghton ran a bar at the bottom of the hill. Early skiers would head down to her place for a beer, which may have been Stowe’s first après-ski.', // The Octagon podcast, episode 11
    "Ryan's Folly": 'Patrollers searched all over for an injured skier. Then one of them, Jimmy Ryan, went off by himself and found the skier here.', // The Octagon podcast, episode 11
  },
  killington: {
    'Outer Limits': 'Sue Smith, the wife of Killington’s founder, came up with the name. The trail had to wait until there was enough snowmaking to cover it.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Superstar': 'Founder Pres Smith looked down it from the top in 1971 and thought “Jesus Christ!” The musical Jesus Christ Superstar was new that year, and that gave him the name.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Ovation': 'Outer Limits is more famous, but parts of Ovation are steeper.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name; our own steepness figures agree
    'Cascade': 'In a 1962 race here, a skier named Rebel Ryan beat Billy Kidd, who won an Olympic silver medal two years later.', // newenglandskihistory.com/Vermont/killington.php
    "Devil's Fiddle": 'One year the crew made so much snow on it that it avalanched.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Great Northern': 'It’s several old trails joined together. In 2008 it swallowed two called Goat Path and Vail.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Great Eastern': 'At about three and a half miles, it’s one of the longest ski runs in New England.', // onthesnow.com/news/the-longest-ski-runs-in-new-england; length checked against our map
    'Downdraft': 'Founder Pres Smith laid it out in 1965 and named it for how steep it is.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Royal Flush': 'A state inspector called this slope a toilet bowl, so founder Pres Smith named it Royal Flush.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Wildfire': 'It was built in 1979 to copy the Olympic giant slalom course at Whiteface, so racers could practice. The name came from a hit song.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
    'Snowshed Slope': 'Named for sheds built over a steep logging route around 1910 to keep the snow off. They didn’t work.', // mountaintimes.info/2022/02/16/whats-in-a-trail-name
  },
  snowridge: {
    'Kuersteiner': 'Rudi Kuersteiner ran the ski school here for years. He was well enough known to be on a Snow Ridge postcard.', // cardcow.com/121103; nyskiblog.com/snow-ridge-back-at-full-strength
    'Johannsen': 'Herman “Jackrabbit” Johannsen, the Norwegian ski pioneer, was hired to help lay out the first trails here. He lived to 111.', // NYS Tug Hill Commission, Snow Ridge Through the Years; en.wikipedia.org/wiki/Herman_Smith-Johannsen
  },
  jaypeak: {
    'Face Chutes': 'They’re right under the tram, so everyone riding up can watch you ski them.', // snowbrains.com, Jay Peak Face Chute report
    'Jet': 'The old Jet T-bar beside it ran from 1959 to 1985. One skier remembers it launching you right off the ground at the start.', // newenglandskihistory.com/Vermont/jaypeak.php, with a visitor's comment
    "Ullr's Dream": 'Ullr is the Norse god of skiing, and this is Jay’s longest trail.', // jaypeakresort.com trail map; length checked against our map
    "St. George's Prayer": 'A priest, Father George St. Onge, helped raise about $15,000 for the young ski area. This name was part of the deal.', // jaypeakhistory.com, Who is Walter Foeger; amount from a search summary of it
    'Sweetheart': 'Volunteers cut it in January 1957, in subzero cold, because the only slope was too steep for beginners.', // vtcng.com, Austrian keyed Jay Peak growth; newenglandskihistory.com/Vermont/jaypeak.php
    'Haynes': 'Named for Harold Haynes, a high school teacher who was also Jay Peak’s president. He helped lead the crew that cut Sweetheart.', // jaypeakhistory.com, Who is Walter Foeger
  },
  smuggs: {
    'The Black Hole': 'It’s called the only triple black diamond in the East. It started out as an unmarked glade that locals went to for powder.', // travel.yahoo.com, four resorts with triple black diamonds
    'Liftline': 'It runs under a lift that IBM’s Thomas Watson Jr. had put in with a helicopter in 1963. He started it below the lodge so it would be the longest of its kind in the world.', // firsttracksonline.com 2000-03-04; newenglandskihistory.com/Vermont/smugglersnotch.php
    "Doc Dempsey's Glades": 'Named for one of the founders of the ski area.', // firsttracksonline.com 2000-03-04
    'Rumrunner': 'The name recalls the smugglers who used this mountain pass to sneak goods past the border during the War of 1812.', // newenglandskihistory.com/Vermont/smugglersnotch.php
    "Smugglers' Alley": 'When it opened for the winter of 1958-59, it was only the ski area’s sixth trail.', // newenglandskihistory.com/Vermont/smugglersnotch.php
    'Black Snake': 'The Black Snake was a smugglers’ boat on Lake Champlain. In 1808 its crew killed three men in a fight with the officers who came to seize it.', // vermonthistory.org/black-snake-affair; newenglandskihistory.com/Vermont/smugglersnotch.php
    'Full Nelson': 'Named for Nelson Cushing, who had worked on the mountain so long that the resort said honoring him was easy to decide.', // smuggs.com/facility-location/madonna-mountain or sterling-mountain
    "Dan's Ford": 'The resort jokes that if you’re a good travel writer and say nice things about Smuggs, you might get a trail named after you too.', // smuggs.com/facility-location/madonna-mountain or sterling-mountain
  },
  jackson: {
    "Corbet's Couloir": 'In 1960 Barry Corbet looked at it and said “Someday someone will ski that.” Patroller Lonnie Ball did in 1967, partly by accident: the snow he was standing on broke off.', // en.wikipedia.org/wiki/Corbet's_Couloir; Powder, 2024-02-01
    'North Hoback': 'John Hoback was a trapper who guided an expedition through Jackson Hole in 1811.', // en.wikipedia.org/wiki/Hoback_River
    'Middle Hoback': 'Besides these runs, a river, a town and a mountain near here all carry the trapper John Hoback’s name.', // en.wikipedia.org/wiki/Hoback_River, Hoback,_Wyoming and Hoback_Peak
    'South Hoback': 'The Hobacks are known for being long: about 2,500 vertical feet.', // dcski.com/articles/1479 and trip reports
    'Headwall': 'In December 2008, an avalanche here ran all the way into the Bridger Restaurant. Nobody was hurt.', // en.wikipedia.org/wiki/Jackson_Hole_Mountain_Resort
    "Dick's Ditch": 'Patroller Dick Porter was buried in an avalanche here in 1967. He was dug out alive about an hour later, and the gully has had his name ever since.', // jacksonhole.com/blog/why-dicks-matters
    'Gros Ventre': 'It’s French for “big belly”, the name traders gave a Plains tribe. It was probably a mistake: they seem to have misread a hand sign.', // en.wikipedia.org/wiki/Gros_Ventre
    'Amphitheater': 'The patrollers caught in the 1967 avalanche that named Dick’s Ditch had just skied in through here.', // jacksonhole.com/blog/why-dicks-matters
    "Pepi's Run": 'Pepi Stiegler won Olympic slalom gold in 1964, then became Jackson’s first ski school director. He cut this run himself.', // jhnewsandguide.com, Resort notables left their names on the map, 2015-12-16
    'Werner': 'Named for racer Buddy Werner, who was the first choice to run Jackson’s ski school. An avalanche in Switzerland killed him before he could start.', // jhnewsandguide.com, Resort notables left their names on the map, 2015-12-16
    'Coombs': 'Named for Doug Coombs, twice the world extreme skiing champion. He started the resort’s Steep and Deep camps.', // jhnewsandguide.com, Resort notables left their names on the map, 2015-12-16
    "Horn's Hole Traverse": 'There’s a four-foot dip here. Patroller Rick Horn fell in, broke both his skis and still skied to the bottom.', // jhnewsandguide.com, Resort notables left their names on the map, 2015-12-16
  },
  magic: {
    'Slide of Hans': 'Say it fast and it sounds like “sleight of hand”. It’s also a nod to Hans Thorner, the Swiss ski instructor who started Magic.', // allmountainmamas.skivermont.com, Magic Mountain; the writer's reading of the name
    'Red Line': 'It’s called that because it runs right under the Red Chair.', // firsttracksonline.com 2004-10-04
    'Talisman': 'Skiers have raced giant slalom down this one.', // firsttracksonline.com 2004-10-04
    'Wizard': 'It opened for the winter of 1969-70, to give intermediate skiers a way down the west side from the summit.', // newenglandskihistory.com/Vermont/magicmtn.php
    'Show-Off': 'Magic’s first lift, a T-bar, ran up this slope. When the mountain opened in 1960, it was the only lift there was.', // liftblog.com/magic-mountain-vt, a visitor's comment; T-bar and year: newenglandskihistory.com/Vermont/magicmtn.php
    'Little Dipper': 'This slope used to be called Hocus Pocus. It opened in 1964 as a beginner area, with its own little chairlift.', // newenglandskihistory.com/skiareaexpansions/Vermont/magicmtn/hocuspocus.php
    'Rabbit Run': 'It vanished from the trail map in 2008. Now it’s back.', // newenglandskihistory.com/skiareaexpansions/Vermont/magicmtn/hocuspocus.php; the resort's 2026 map
    'Black Line': 'An older chairlift used to run here. The concrete bases of its towers were left behind, and skiers use them as jumps.', // liftblog.com/black-line-magic-mountain-vt, a visitor's comment
    'Kinderspiel': 'It’s German for “child’s play”, which fits: it’s one of the easy ones.', // en.wiktionary.org/wiki/Kinderspiel
    'Goniff Glade': 'Goniff is a Yiddish word for a thief.', // merriam-webster.com/dictionary/goniff
  },
  creek: {
    'Southern Sojourn': 'Sojourn means a short stay somewhere. This trail takes you from Granite Peak over to South Peak. When the chairlift beside it was gone from 2010 to 2012, people had to take a shuttle bus between them.', // firsttracksonline.com, July 2012
    'Garden State': 'The Garden State is New Jersey’s nickname.', // en.wikipedia.org/wiki/New_Jersey
    "Halley's Comet": 'The real Halley’s Comet flies past about every 75 years. It last came in 1986, and it’s due back in 2061.', // en.wikipedia.org/wiki/Halley's_Comet
    'Khyber Pass': 'The real Khyber Pass goes through the mountains between Pakistan and Afghanistan. It was part of the Silk Road, the old trade route across Asia.', // en.wikipedia.org/wiki/Khyber_Pass
    'Independence Pass': 'There’s a much bigger Independence Pass in Colorado, near Aspen. It’s over 12,000 feet high, and the road closes every winter because of the snow.', // en.wikipedia.org/wiki/Independence_Pass
    'Sayonara': 'It’s a Japanese word for goodbye.', // en.wiktionary.org/wiki/sayonara
    'Osprey': 'An osprey is a big bird that eats almost nothing but fish.', // en.wikipedia.org/wiki/Osprey
    'Grand Prix': 'It used to be called Devil’s Bit.', // liftblog.com/granite-peak-mountain-creek-nj, a visitor's comment
  },
  loveland: {
    "Bennett's Bowl": 'Al Bennett ran the ski area in its early days. He pulled skiers up the hill on a rope tow powered by a Model T engine.', // 5280.com, 6 Reasons to Shred at Loveland; skiloveland.com/history
    "Chet's Run": 'It’s named for Chet Upham, whose family has owned Loveland since the 1950s. It goes past the Ginny Lee Cabin, which is named for his wife Virginia.', // 5280.com, 6 Reasons to Shred at Loveland; skiloveland.com/history
    'Zip Basin Street': 'Zip is short for the Zipfelbergers, a ski club that hiked up here in the 1930s. There was no lift on this side until 1990.', // skiloveland.com/history; denvergazette.com, 2022-11-02
    'Forest Meadow': 'Couples get married here on skis every Valentine’s Day. In 2025 there were 130 of them at once.', // coloradosun.com, 2025-02-14 (Associated Press)
    'Over the Rainbow': 'It used to be called just Rainbow. In 1996 the ski patrol set off an avalanche that made the run bigger, so they gave it a bigger name.', // coloradosummitmag.com, Summit County's Top 40 Runs, 2017; only seen in a search summary
    'Poma Line': 'A Poma is a lift that drags you uphill on a little round seat. One ran here from 1970 until 2015, when the Ptarmigan Lift took over.', // liftblog.com/loveland-co; skiloveland.com/history
    'The Face': 'It ends on the wrong side of Interstate 70. To get back to the lodge, you ski through a tunnel under the highway.', // the resort's map
    'Marmot': 'No lift goes to the top of this one. You hike, or catch a free ride along the Continental Divide in a snowcat.', // skiloveland.com/the-ridge-cat
    'Mambo': 'There was a Mambo Cafe near here too. It opened in the winter of 1958-59, by the bottom of what’s now Lift 4.', // skiloveland.com/history
    'Roulette': 'Look at the other runs off Lift 6: Blackjack, Keno, Royal Flush, Dealer’s Choice. They’re all named after gambling.', // the resort's map
    'Apollo': 'Apollo was the space program that landed people on the Moon. The run beside it is Mercury, the name of the one that first sent Americans into space.', // en.wikipedia.org/wiki/Project_Mercury, Apollo_program
  },
  alta: {
    "Alf's High Rustler": 'It’s named for Alf Engen, the ski jumper who helped start Alta and taught here for decades. It was just High Rustler until the 1980s. People say he used to ski it straight down with no turns.', // skiutah.com, The Icons Behind Some of Utah's Ski Trail Names; skiutah.com, Alan Engen interview
    "Eddie's High Nowhere": 'Eddie Morris was a ski instructor here. When people saw him hiking up and asked where he was going, he said “Nowhere.”', // alta.com, The 8 Steepest Ski Runs at Alta
    'Collins Face': 'It’s named for Charles Collins, a miner in Alta’s silver days. The first lift here was named for him too. It was built partly out of old mine trolley parts and opened in January 1939, for 25 cents a ride.', // engenmuseum.org, Utah Ski History FAQs; alta.com timeline
    'Patsey Marley': 'Patsey was Patrick Marley, an Irish miner and prize fighter who came to Alta in 1870. Later, people got the story mixed up and said Patsey was a woman.', // Utah Historical Quarterly 68:2 (2000), Charles Keller; summitpost.org/patsy-marley
    'Cecret Saddle': 'You say it like “secret.” It’s spelled that way after Cecret Lake, just below. The story is that miners here weren’t great at spelling, and the mistake stuck.', // saltlakemagazine.com/cecret-lake-little-cottonwood-canyon; en.wikipedia.org/wiki/Cecret_Lake
    'Gunsight': 'It follows a crack in the rock. Miners cared about cracks like this one, because that’s where the silver was.', // altahistory.org/gunsight
    'Baldy Chutes': 'The biggest one, Main Chute, lines up with Gunsight on the other side of the ridge. The same crack in the mountain made them both.', // altahistory.org/the-main-chute; alta.com, The 8 Steepest Ski Runs at Alta
    "Devil's Castle": 'A few thousand years ago, the front of this cliff fell off in a huge landslide. You can still find its boulders in the woods below.', // altahistory.org/devils-castle
    "Fred's Slot": 'A lift called Germania went up here until 1974. Then it was moved over to where the top half of Collins runs now.', // alta.com/about/timeline
    "Aggie's Alley": 'In 1940 Alta tried out a strange lift here called the Barge. It was gone a year later.', // alta.com/about/timeline
    'Ballroom': 'A glacier made this bowl. Ice sat here for thousands of years, under the cliffs of Mount Baldy.', // altahistory.org/ballroom
    "Eagle's Nest": 'Miners cut down the trees here in the late 1800s to build houses and hold up their tunnels. The ones you see now all grew back since.', // alta.com, The 8 Steepest Ski Runs at Alta
    'EBT to Collins': 'EBT stands for East Baldy Traverse. It opened in 1992, and it takes you from the top of Sugarloaf over to the top of Collins.', // alta.com/about/timeline
  },
  butternut: {
    'Twist': 'This trail is older than the ski area. A Depression-era work program, the Civilian Conservation Corps, cut it in 1936 and called it Taconic.', // newenglandskihistory.com/cccskitrails/Massachusetts/warnermtn.php
    'Fiddler': 'It used to have a better name: Forgotten Bridge. The Civilian Conservation Corps cut it in 1936, almost 30 years before Butternut opened.', // newenglandskihistory.com/cccskitrails/Massachusetts/warnermtn.php
    'Pied Piper': 'When Butternut opened in the winter of 1963, only two trails came down from the top. This was the one for beginners.', // newenglandskihistory.com/Massachusetts/butternut.php
    "Lucifer's Leap": 'It’s one of the two original trails from the top, from the winter of 1963. This was the hard one. The easy one was Pied Piper.', // newenglandskihistory.com/Massachusetts/butternut.php
    'Whip': 'Butternut added this one for its second winter. Before that, there were only two ways down from the top.', // newenglandskihistory.com/Massachusetts/butternut.php
    'Applejack': 'The state had to say yes before anyone could cut this trail. Work finally started in the fall of 1966.', // newenglandskihistory.com/Massachusetts/butternut.php
    'Cruiser': 'It opened in the ski area’s second winter, with its own T-bar to pull people up. The T-bar is long gone, and the lift here now is the third one.', // newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/eastarea.php
    'Main Street': 'It was cut in 1968, along with a new chairlift called the Highline. That lift was swapped for a bigger one in 2004, but the name stayed.', // newenglandskihistory.com/skiareaexpansions/Massachusetts/butternut/highline.php
    'Race Course': 'It once had a secondhand lift. Butternut’s founder, Channing Murdock, spotted it in someone’s backyard, covered in brush, and bought it.', // skibutternut.com, The Vision Behind Butternut
    'Uptown': 'You used to have to go uphill for part of this trail. In 2025 a new lift, Jane’s Quad, was built with its top higher up, so now it’s downhill.', // skibutternut.com, New Lift
  },
  okemo: {
    'Mountain Road': 'It\u2019s a real paved road, and in summer you can drive up it. When it first opened from the very top, in 1969, skiers got a run four and a half miles long.', // newenglandskihistory.com/Vermont/okemo.php; en.wikipedia.org/wiki/Okemo_Mountain
    'Muellers\' Run': 'It was called Defiance until 2018. The new name honors the Mueller family, who ran Okemo for 36 years and then sold it to Vail Resorts.', // newenglandskihistory.com/Vermont/okemo.php
    'Tomahawk': 'One of the three trails Okemo opened with on January 31, 1956. A year later it was used for a junior race, and one of the kids in it was Suzy Chaffee, who went on to ski in the Olympics.', // newenglandskihistory.com/Vermont/okemo.php
    'Wardance': 'When the upper part opened in 1963, its steepest stretch had a name of its own: the Bear Slide. The local paper called it a challenge to the best of skiers.', // newenglandskihistory.com/Vermont/okemo.php, quoting the Vermont Journal
    'Arrow': 'The upper part opened in 1963 with a row of eight S-turns, which the local paper promised would delight most skiers.', // newenglandskihistory.com/Vermont/okemo.php, quoting the Vermont Journal
    'Sachem': 'It was cut in 1965 to go with Okemo\u2019s very first chairlift. Before it opened, the local paper said it would be the finest beginners\u2019 trail in New England.', // newenglandskihistory.com/Vermont/okemo.php, quoting the Vermont Journal
    'Southern Crossing': 'It was built to join two parts of the resort. It opened in the 2003-04 season, when Jackson Gore got its own base area, and links it to the Morning Star lift.', // newenglandskihistory.com/skiareaexpansions/Vermont/okemo/morningstar.php
    'Halfpipe': 'Ross Powers, who won Olympic gold in the halfpipe in 2002, helped design Okemo\u2019s superpipe. Its walls were 18 feet high.', // alpinezone.com, Okemo Superpipe opens first in East; en.wikipedia.org/wiki/Ross_Powers
  },
  sugarloaf: {
    'Winter\'s Way': 'It’s named after a person, not the season. Amos Winter got locals to help cut Sugarloaf’s first trail in 1950, and people skied it the next January.', // newenglandskihistory.com/Maine/sugarloaf.php
    'Narrow Gauge': 'The World Cup raced here in 1971. The full downhill course drops 2,430 feet.', // en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Sluice': 'It was cut in the summer of 1955, at the same time as Narrow Gauge. That winter Sugarloaf got its first T-bar.', // en.wikipedia.org/wiki/Sugarloaf_(ski_resort); newenglandskihistory.com/Maine/sugarloaf.php
    'Gondola Line': 'A real gondola used to run up here. It carried skiers for about 30 years, and it’s been gone since the 1990s.', // themainemag.com/2629-sugarloaf-trails; newenglandskihistory.com/Maine/sugarloaf.php
    'Misery Whip': 'A misery whip is a big two-handled saw for cutting down trees. A T-bar used to go up this narrow strip.', // themainemag.com/2629-sugarloaf-trails (saw, former T-bar line)
    'King\'s Landing': 'It sounds like royalty, but it’s named after King Cummings, who used to own Sugarloaf.', // themainemag.com, The Insider's Guide to Skiing Sugarloaf
    'Double Bitter': 'It was cut for the 1960-61 season, the same year the base lodge was made bigger.', // newenglandskihistory.com/Maine/sugarloaf.php
    'Tote Road': 'A tote road was a rough road for hauling supplies. Most of the trails here are named after things from logging.', // en.wiktionary.org/wiki/tote_road; en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Peavy X-Cut': 'A peavey is a spiked pole for rolling logs. A blacksmith from Maine, Joseph Peavey, invented it in the 1850s.', // en.wikipedia.org/wiki/Cant_hook; logging names: en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Widowmaker': 'It’s a logging word. A widowmaker is a loose branch or treetop that can fall on the person working below.', // en.wikipedia.org/wiki/Widowmaker_(forestry); logging names: en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Skidder': 'A skidder is a machine that drags cut trees out of the woods. Before that, horses did the job.', // en.wikipedia.org/wiki/Skidder; logging names: en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Whistle Punk': 'That was a real job. The whistle punk blew a whistle to tell the crew’s machine operator when to pull the logs.', // en.wikipedia.org/wiki/Lumberjack; logging names: en.wikipedia.org/wiki/Sugarloaf_(ski_resort)
    'Scoot': 'This was one of the first three trails at Bucksaw, along with Windrow and Glancer. They opened with Sugarloaf’s first chairlift, in 1969.', // newenglandskihistory.com/skiareaexpansions/Maine/sugarloaf/bucksaw.php
  },
  steamboat: {
    'Buddy\'s Run': 'It’s named after Buddy Werner, a local ski racer who went to the Olympics. He died in an avalanche in 1964, and the whole mountain was named after him the next year.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Nelson\'s Run': 'Nelson Carmichael grew up in Steamboat. He won a bronze medal in moguls at the 1992 Olympics.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Rudi\'s Run': 'This used to be called Central Park. It was renamed after Rudi Schnackenberg, a supervisor at the ski school.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources; steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
    'Ted\'s Ridge': 'Ted Cordova was a cowboy who drove a groomer here in winter and a bulldozer in summer. He worked on most of the trails on the mountain.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Jess\' Cut-Off': 'Jess Brenton cut most of the lower trails, like See Me and Voo Doo.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'High Noon': 'The runs named after times, like this one and Two O’Clock, are named for when the sun hits them.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Rolex': 'It was named after the watches. People from Rolex came to the grand opening and skied it in four feet of powder.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Closets': 'Locals came up with the name. The area was closed, but they skied it anyway.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Spike': 'Loris Werner was out looking for a place to put a trail in 1982 when he ran into a spike elk, a young male.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Mother Nature': 'Nobody planned this one. A lot of snow melted one spring and caused a mudslide, and it left a new run between Betwixt and Lower Concentration.', // steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
    'Crowtrack': 'It’s a cattle brand. Raymond Pedersen, a rancher in Oak Creek, used one called Crowtrack Quarter Circle.', // steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
    'Flying Z': 'It’s the brand of J. Frank Stetson, a rancher who was also a county commissioner.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources; steamboatpilot.com/explore-steamboat/tom-ross-meet-me-at-giggle-gulch
    'Daybreak': 'There was a naming contest in 1974, and a lift operator won with this. He later ran the ski patrol.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Huffman\'s': 'It’s named in memory of Garry Huffman, who was a ski patroller here for a long time.', // steamboatpilot.com/news/trail-names-come-from-a-variety-of-sources
    'Head Wall': 'The first lift at the resort was a Poma lift on this slope. It opened in December 1961.', // coloradoskihistory.com/areahistory/steamboat.html
  },
  bigsky: {
    'Big Couloir': 'For a while it was called Smitty’s Couloir, after a dog who made it down in the late 1970s. The first person known to ski it was Mark Kalitowski, on June 23, 1973.', // bigsky.com/stories/whats-in-a-name-the-lone-peak-couloirs
    'Dictator Chutes': 'Skiers who hiked up here before the tram opened in 1995 came up with the name. The chutes are next to Castro’s, so they had to be named after bad guys too.', // bigsky.com/stories/whats-in-a-name-dictator-chutes-marx-and-lenin
    'Castro\'s': 'From the side, it’s supposed to look like Fidel Castro’s face.', // bigsky.com/stories/whats-in-a-name-dictator-chutes-marx-and-lenin
    'Marx': 'After the tram was built, the resort tried to rename Marx and Lenin to Thunder and Lightning. The locals refused.', // bigsky.com/stories/whats-in-a-name-dictator-chutes-marx-and-lenin
    'Dirtbag Wall': 'When the tram opened in 1995, the resort let its workers name a lot of the new runs. Ski bums here call themselves dirtbags, and the ski patrol has thrown a party called the Dirtbag Ball since 1979.', // bigsky.com/stories/whats-in-a-name
    'Three Moons': 'Three ski patrollers were hiking to the A-Z Chutes in the winter of 1989–90. They radioed their friends on the Challenger chairlift to look over, and they had their pants down.', // bigsky.com/stories/whats-in-a-name
    'Chicken Head Bowl': 'Chicken heads are the hard chunks of snow a snowcat leaves behind. They end up here when the road above gets plowed.', // bigsky.com/stories/whats-in-a-name
    'Spotted Elk': 'Spotted Elk was a Lakota chief who was killed in the Wounded Knee massacre in 1890. The run used to be called Wounded Knee.', // explorebigsky.com, Historian documents Indigenous names of Big Sky Resort
    'Morningstar': 'Morning Star was a Northern Cheyenne chief. He was also known as Dull Knife.', // explorebigsky.com, Historian documents Indigenous names of Big Sky Resort
    'Silver Knife': 'It’s named after a Comanche chief. He was also called White Knife.', // explorebigsky.com, Historian documents Indigenous names of Big Sky Resort
    'Mad Wolf': 'Mad Wolf was a leader of the Blackfeet. A double chair with the same name used to run here, starting in 1978.', // explorebigsky.com, Historian documents Indigenous names of Big Sky Resort; bigskyresort.com/2025/historic-timeline
  },
  bachelor: {
    'Ed\'s Garden': 'Ed was a Forest Service landscape architect. In 1976 he said a run could be cut here only if every tree stump stayed. They stood about waist-high until the mid-1980s. Nobody remembers Ed’s last name.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Cliffhanger': 'Named for Cliff Blann, who ran the mountain for years. He told a local race coach, “You need a run that’s all yours,” and this became the team’s speed course.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'DSQ': 'DSQ is short for “disqualified.” This was the mountain’s first downhill race course.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Atkeson\'s Zoom': 'Named for Ray Atkeson, a photographer known for his black-and-white pictures of early skiers. That’s why the run next to it is called Snapshot Alley.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Healy Heights': 'Named for Bill Healy, who started the ski area in 1958. The run beside it, Beverly Hills, is named for his wife, Beverly.', // bendbulletin.com/2006/03/05/whats-in-a-name-3; en.wikipedia.org/wiki/Mount_Bachelor_ski_area
    'Avalanche': 'The first clearing here was made by a real avalanche, which knocked down the trees in its path.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Dilly Dally Alley': 'Kids gave this run its name. Around Christmas it has been called Candy Cane Lane, with painted candy canes along the way.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Grotto': 'The story goes that Bill Healy put a statue of the Virgin Mary in a lone tree here in 1958, to bless the mountain with snow.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Wanoga Way': 'From this run you look across at Wanoga Butte, which gave it its name.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Cow\'s Face': 'There are two stories about this name: that it’s as steep as a cow’s face, or that it looks like one. A longtime employee said he never could see the cow.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
    'Tippy Toe': 'This name was already on the first trail map, from 1958, when the mountain was still called Bachelor Butte.', // bendbulletin.com/2006/03/05/whats-in-a-name-3
  },
  targhee: {
    'Pierre\'s Hole': 'Pierre’s Hole is the old name for the valley below the resort. It comes from Pierre Tivanitagon, a trader for the Hudson’s Bay Company who was killed in 1827.', // en.wikipedia.org/wiki/Pierre's_Hole
    'Rendezvous': 'A rendezvous was a big summer meet-up for fur trappers. One of the largest was in the valley below here in July 1832, with about 400 mountain men. It ended in a battle.', // en.wikipedia.org/wiki/Pierre's_Hole
    'Beaver Dick\'s': 'Beaver Dick was Richard Leigh, a trapper and guide from England. A government survey named Leigh Lake after him in 1872, and Jenny Lake after his Shoshone wife.', // nps.gov/grte/learn/historyculture/trap.htm; wyohistory.org/encyclopedia/beaver-dick-leigh-mountain-man-tetons
    'Bird Woman': 'Bird Woman is what Sacagawea means in Hidatsa. Lewis and Clark named a river after her in May 1805. The lift next to this run is named Sacajawea.', // nps.gov/knri/learn/historyculture/sacagawea.htm; en.wikipedia.org/wiki/Sacagawea
    'Sitting Bull': 'Sitting Bull toured with Buffalo Bill’s Wild West show in 1885. He became friends with the sharpshooter Annie Oakley and gave her the name Little Sure Shot.', // en.wikipedia.org/wiki/Sitting_Bull
    'Crazy Horse': 'Crazy Horse avoided cameras his whole life, so there’s no photo that everyone agrees is him. A giant carving of him in South Dakota was started in 1948 and still isn’t finished.', // en.wikipedia.org/wiki/Crazy_Horse
    'Chief Joseph Bowl': 'In 1877, Chief Joseph and his people, the Nez Perce, fled the U.S. Army for 1,170 miles. They were stopped about 40 miles from Canada.', // en.wikipedia.org/wiki/Chief_Joseph
    'North Pole': 'This terrain park opened in 2004. The resort’s first one, called Trick Town, opened two years earlier.', // grandtarghee.com/the-history-of-grand-targhee
    'Middle Earth': 'A windstorm in 2020 knocked down thousands of trees at the resort, and Middle Earth was one of the places it hit.', // grandtarghee.com/the-history-of-grand-targhee
  },
  snowbird: {
    'Chip\'s Run': 'It’s named for the son of a friend of Dick Bass, who paid for the resort. Chip was killed in the Vietnam War.', // snowbird.com/blog/snowbird-trail-names
    'Silver Fox': 'The Silver Fox was Ted Johnson, who bought up old mining claims here to make a ski resort. His hair went gray early.', // snowbird.com/blog/snowbird-trail-names; sltrib.com, A coup, a band and a burger
    'Regulator Johnson': 'It sounds like a person, but Regulator Johnson was a mine. It has nothing to do with Ted Johnson, who helped start the resort.', // sltrib.com, A coup, a band and a burger
    'Gad Chutes': 'A gad is a pointed tool that miners used to break up rock. Gad Valley and the Gad lifts get their name from it too.', // snowbird.com/blog/snowbird-trail-names
    'Bananas': 'Before Snowbird opened in 1971, Dick Bass threw a party where the guests made up names for the runs. This was one of them.', // snowbird.com/blog/snowbird-trail-names
    'Bassackwards': 'Dick Bass, who paid for the resort, put his own name in this one. Alice Avenue is named for his wife.', // snowbird.com/blog/snowbird-trail-names
    'Dalton\'s Draw': 'Charlie Dalton was a ski patroller at Alta, next door. He often skied over to Snowbird.', // skiutah.com, Snowbird trail names: Funky, historic, intimate
    'Tricep': 'A ski patroller named Tom Trulock was clearing brush here when he fell on his chainsaw and cut his arm. The run was first called Trulock’s Tricep.', // skiutah.com, Snowbird trail names: Funky, historic, intimate
    'Road to Provo': 'It heads south, the same way you’d drive to get to the city of Provo.', // snowbird.com/blog/snowbird-trail-names
    'Phone 3 Shot': 'Before cell phones, there was an emergency phone on a post at the top of this run. “Shot” is another word for a run.', // snowbird.com/blog/snowbird-trail-names
    'Junior\'s Powder Paradise': 'Junior Bounous was Snowbird’s first ski school director. He’s in the U.S. Ski Hall of Fame.', // snowbird.com/blog/snowbird-trail-names
    'Glen\'s': 'Glen Doherty worked at Snowbird before he became a Navy SEAL, and he loved this run. He was killed in the 2012 attack in Benghazi, Libya. The run was named for him a year later.', // lifted.ikonpass.com/destination-signature-trails
    'Wilbere Bowl': 'Wilma Johnson helped start Snowbird with her husband, Ted. Wilbere was her nickname, from a chef at a lodge in Alta where she worked.', // snowbird.com/blog/from-wilma-to-wilbere
    'Barry Barry Steep': 'A charity once held an auction where you could buy the right to name a run. That’s how this one and Rothman Way got their names.', // skiutah.com, Snowbird trail names: Funky, historic, intimate
  },
  burke: {
    'Graham Slam': 'It was called Lower Fox’s Folly until 2019. The new name honors Don Graham, who helped the mountain and its ski-racing school for 50 years.', // vtdigger.org, Burke Mountain announces renaming of trail, Feb 2019
    'Deer Run': 'This is the old road to the top, paved in 1935. The next January, skiers raced down it. The winner, a local student, took 4 minutes.', // newenglandskihistory.com, Burke Mountain; nyskiblog.com says Deer Run is the toll road
    'Bear Den': 'The Civilian Conservation Corps, a government program that gave young men jobs, built this trail in the 1930s. The first Northeastern Vermont downhill race was held on it in 1939.', // newenglandskihistory.com, Burke Mountain
    'Wilderness': 'It’s one of Burke’s first trails, built in the 1930s. The mountain didn’t get a lift until 1956, so skiers had to climb up.', // newenglandskihistory.com, Burke Mountain
    'Big Dipper': 'This trail and Little Dipper were both new in the winter of 1955–56, when Burke got its first lifts.', // newenglandskihistory.com, Burke Mountain
    'Dipper': 'It’s sometimes used for Super G, one of the fastest kinds of ski racing. Only downhill is faster.', // nyskiblog.com, Burke Mountain
    'Warren\'s Way': 'Its nickname is the Training Hill. Students from Burke Mountain Academy, a school for ski racers, practice on race courses here.', // nyskiblog.com, Burke Mountain
    'Dashney Mile': 'The terrain park here opened on December 26, 2005, in time for the holiday week.', // alpinezone.com, New terrain parks at Burke Mountain a major hit
    'The Gap': 'In the winter of 2005–06, this was a terrain park for experts.', // alpinezone.com, New terrain parks at Burke Mountain a major hit
  },
  revelstoke: {
    'Last Spike': 'It’s named after the spike that finished Canada’s first railway across the country in 1885, hammered in just west of here. The resort says this is its longest run, at 15.2 kilometres.', // name: the resort's 2025 brand book; spike: revelstokerailwaymuseum.org; length: revelstokemountainresort.com, Mountain Stats
    'Kill the Banker': 'The story goes that the resort’s first investor was led down it in 2007, just before opening, and asked if they were trying to kill him. There’s now a running race up it, called the Bank Heist.', // huffpost.com, Revelstoke Promises a Jolt, 2015; revelstokereview.com, Sept 2017
    'Pitch Black': 'Aksel Lund Svindal, an Olympic champion ski racer from Norway, skied it on a visit and said it could be a World Cup-class downhill course.', // huffpost.com, 2015
    'Hickory Run': 'Skiers here used this name long before the resort. In 1947, a beginner slope on Mount Revelstoke, on the other side of town, was called Hickory Run too.', // seerevelstoke.com, The History of Skiing in Revelstoke
    'Pyromania': 'Four runs side by side have names from 1980s heavy metal. Pyromania and Hysteria are both albums by Def Leppard.', // travel.destinationcanada.com, The soul of skiing, defined: Revelstoke
    'Metal Health': 'It shares its name with a 1983 album by Quiet Riot. Stay Hungry, next to it, is also a Twisted Sister album.', // travel.destinationcanada.com, as above, for the heavy-metal names
  },
  nubsnob: {
    'Sno Pro': 'It was called Northwest Passage until 1987, when bulldozers reshaped it. The new name honors Jim Dilworth.', // nubsnob.com/history
    'Dories Bowl': 'Dorie Sarns took over running the ski area in 1958. Two years later, this bowl got a Poma, a lift that pulls you up on a little disk.', // nubsnob.com/history
    'Smokey': 'This is one of the oldest runs here. It was added in 1959 as Old Smokey, along with Scarface, Chute and Valley.', // nubsnob.com/history
    'S.C. Glade': 'S.C. is short for Southern Comfort. When it opened in 1995, the resort called it the first run through the trees in Michigan.', // nubsnob.com/history
    'Powerline Glade': 'When it opened in 2000, it was the first double black diamond at Nub’s Nob.', // nubsnob.com/history
    'Foo-Foo Land': 'Kids had secret runs in the woods here. In 1999 they let the trail crew open them to everyone, as Foo Land and Foo-Foo Land.', // nubsnob.com/history
    'The Big 4-0': 'It was cut in 1998, for the ski area’s 40th birthday.', // nubsnob.com/history
    'Big Time': 'This beginner area opened in 1992. The resort says it was the first in the country that was free to ski.', // nubsnob.com/history
    'Valley': 'A chairlift called the Blue Lift was taken down after the 2020 season. The crew then moved a lot of earth to reshape this run.', // nubsnob.com/history
    'Birch Run': 'It has a race course, with lights for racing at night, timing clocks and a hut at the start to keep racers warm.', // nubsnob.com/history, 2022
  },
  solitude: {
    'Barrett\'s Glade': 'Robert Barrett made a fortune mining uranium in Moab, Utah. He used it to build this ski resort, which opened in 1957.', // ksl.com, The stories behind some of Utah's most unusual ski trail names; skiutah.com, Ski Utah Resort Histories: Solitude
    'Navarone': 'The resort used to keep a gun near here for setting off avalanches. So it named the run after a war story, The Guns of Navarone.', // sltrib.com, A coup, a band and a burger
    'Summit Access West': 'The resort built it when the Summit Express was new, to get people from the top of the Apex Express to the bottom of that lift.', // ksl.com, Dine inside a yurt, enjoy new ski run, Jan 2016, which describes it without its name
    'Prince of Wales': 'It’s not about the royal family. The Prince of Wales was one of the silver mines that dotted this canyon by 1875.', // ksl.com, as above; lifestyleprops.com/solitude-history
    'Voltaire': 'It’s said to be named for a mine in the canyon, not for the French writer.', // ksl.com, as above: the only source
    'Olympia': 'It has nothing to do with the Olympics. It’s said to be named for a mine in the canyon.', // ksl.com, as above: the only source
    'Evening Star': 'The first mine in this area had the same name. A man named Silas Bryan found it in 1863.', // lifestyleprops.com/solitude-history, which doesn't mention the run
    'Woodlawn': 'It shares its name with a silver mine that was here by 1875, when there were hundreds of mines nearby.', // lifestyleprops.com/solitude-history, which doesn't mention the run
  },
};
