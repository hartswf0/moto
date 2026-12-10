#!/usr/bin/env python3
"""Build release/RELEASE.md and release/release.json for THE ACCOUNTABILITY SINK.

All copy lives in this file as data; chapter times come from chapters.py
(ffprobe durations) and archival credits from ledger_summary.py
(each film's final/source-ledger.json). Re-run after any re-render:

    python3 -I build_release.py

Validates: titles <= 70 chars, alt titles <= 70, loglines <= 140, 15 tags each,
3-5 hashtags, total tag text <= 500 chars (YouTube limit).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chapters  # noqa: E402
import ledger_summary  # noqa: E402

# ---- placeholders to fill at upload time -------------------------------------
LONGCUT_URL = "[LINK: full album film]"
PLAYLIST_URL = "[LINK: playlist]"
ANIM_CREDIT = "the SCION film unit for Cool Radio (drawn cast built in code; archive re-cut on the beat)"
ARCHIVE_HOST = "Moving Image Archive / Internet Archive collections"

ALBUM = "THE ACCOUNTABILITY SINK"
ARTIST = "Cool Radio"

DISCLAIMER = ("Satire and commentary. Warren Buffett appears only as a drawn caricature, a "
              "silhouette or an archival stand-in seen from behind: no real footage, voice or "
              "likeness of him is used. Not affiliated with or endorsed by him, Berkshire "
              "Hathaway, or any brand shown.")

BASE_TAGS = ["Warren Buffett", "Oracle of Omaha", "Cool Radio", "The Accountability Sink",
             "satire", "animated music video"]

# ---- per-video copy (playlist order) -----------------------------------------
V = [
 dict(folder="03-annual-report", title_song="The Oracle's Annual Report", dur="0:34",
  title='"You Made Money in Your Sleep" | The Oracle\'s Annual Report · Buffett',
  alt=['The Oracle\'s Annual Report: Warren Buffett in 34 Seconds | Cool Radio',
       'Which One of You Deserves to Rest? | The Oracle\'s Annual Report'],
  logline='34 seconds, one question: you made money in your sleep, your workers made money losing sleep. Which of you deserves to rest in peace?',
  body=[
   "A sleeping hand in moonlight. A vault door swinging open for a man we only ever see from behind. Then the sodium lamps strike, the night shift pours through the gate, and the film becomes a crosscut: money made in the dark against money made in the foundry.",
   "The Oracle appears once, huge and underlit, his lenses opaque with scrolling numbers. A frog sits in a pot nobody is watching while a long-fingered hand turns the burner up one notch. A time card clocks 03:14 and then a rubber stamp comes down: REST IN PEACE. The outline tears, and the song cuts off mid-tear.",
   "This is the album's cold open. The same five lines return at the very end, slowed into a eulogy.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#Shorts", "#AnimatedMusicVideo"],
  pinned="Made money in your sleep, or made money losing sleep: which one are you? The full album film (13 songs, 36 min) is here: " + LONGCUT_URL,
  tags=["you made money in your sleep", "rest in peace", "workers vs billionaires", "night shift",
        "foundry archive footage", "billionaire satire", "short music video", "visual album",
        "eat the rich song"]),

 dict(folder="01-oracle-of-omaha", title_song="The Oracle of Omaha", dur="4:45",
  title='How a Barn Became Berkshire | The Oracle of Omaha (Buffett satire)',
  alt=['The Oracle of Omaha: Luke 12, a Barn, and a $31,500 House | Cool Radio',
       'Everybody Relax. This a Barn. | The Oracle of Omaha (Buffett satire)'],
  logline='Luke 12 meets the holding company: a barn becomes a granary, a granary becomes the economy, and the camera ends on one little house.',
  body=[
   "The parable of the rich fool (Luke 12) re-engraved in copper. A man watches from a window, crops pile up, barns come down and bigger ones go up, and \"holding company\" turns the whole plate to gold. Then the scale jumps. Freight trains, soft-serve, Coca-Cola signs and boxed chocolates slam down on hinged plates one per beat, and the barn becomes Berkshire.",
   "The Oracle arrives as an engraved caricature: from behind, then from below, with ticker tape in his lenses. His shadow falls across a line of tiny walking workers. His hand turns the burner up under a frog that never notices. Colour enters only through his glasses, then floods the film when the song finally asks you to imagine judging the Roman Empire by the price of Caesar's sandals.",
   "It ends on the $31,500 house from 1958, the one every documentary mentions, and on a field of little houses counted toward a million. The song is cut off mid-sentence, and the next video picks the story back up.",
  ],
  hashtags=["#WarrenBuffett", "#OracleOfOmaha", "#Satire", "#Animation"],
  pinned="\"Imagine evaluating the Roman Empire by how reasonably priced Caesar's sandals were.\" What's the 'little house' of your favourite billionaire? Full album film: " + LONGCUT_URL,
  tags=["Luke 12", "rich fool parable", "bigger barns", "Berkshire Hathaway satire",
        "Buffett house Omaha", "copper engraving animation", "boiling frog", "holding company",
        "billionaire satire"]),

 dict(folder="02-warren-buffett-1", title_song="Warren Buffett (1)", dur="3:35",
  title='Everybody Relax. This a Camel. | Warren Buffett (1) · Cool Radio',
  alt=['$157 Billion and a Needle: Warren Buffett (1) | Cool Radio (satire)',
       'The Rich Young Ruler Meets the Oracle of Omaha | Warren Buffett (1)'],
  logline='A paper-cut parade passes the same stage again and again. Every pass adds a debt, and the camel keeps growing as the needle widens.',
  body=[
   "Saul Bass-style paper titles in oxblood and cream (EVERYBODY / RELAX. / THIS A CAMEL.) cut into colour footage of a 1941 New Orleans parade. Every \"Everybody relax\" puts a new paper object into the procession: a camel, a ruler, a column of capital, coins planted like seeds.",
   "The parade comes round again and again, and each pass takes a little more. A camel built from ledger scraps and brand labels grows in the corner while coins are punched out of the picture and fly into it. The widow's two coins leave a striped sleeve, and a suited palm stacks them. The burner goes up, the frog goes red, and the friendly mask slips to show ticker tape in the lenses.",
   "It ends on a steel needle seen from below and the parade-filled camel forcing its head through the eye. The song cuts mid-word, \"making the needle wider\", and Camel Through the Needle continues from there.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#SaulBass", "#Animation"],
  pinned="\"It is easier for a camel to go through the eye of a needle...\" So he researched undervalued needle manufacturers. Watch the whole album film: " + LONGCUT_URL,
  tags=["camel through the eye of a needle", "rich young ruler", "widow's two coins",
        "Saul Bass titles", "paper cutout animation", "Mardi Gras parade 1941", "$157 billion",
        "everybody relax", "billionaire satire"]),

 dict(folder="08-camel-through-the-needle", title_song="Camel Through the Needle", dur="3:49",
  title='Can a $157B Camel Fit Through a Needle? | Camel Through the Needle',
  alt=['Camel Through the Needle: Warren Buffett vs. Matthew 19:24 | Cool Radio',
       'Warren Buffett, a Camel and a Spreadsheet | Camel Through the Needle'],
  logline='A green vector screen draws a needle, then a camel, then a spreadsheet that ticks $157,000,000,000 up by one. The camel never fits.',
  body=[
   "The electro-funk version of the camel song, with the Giving Pledge verse added, played on a single simulated phosphor tube. The beam draws a needle, then a camel walks up to it. Archive comes through in two colours: labour in P31 green and wealth in desert gold.",
   "The Oracle's lenses fill the screen with green ticker. Then the operational footage: quotation boards, adding machines, armoured trucks and a vector spreadsheet whose one cell reads 157,000,000,000 and ticks up by one. A vector ruler measures the camel and then the eye. Diptychs set cash against a bank-run queue and an island castle against a shack, and his shadow looms on the factory wall.",
   "The song quotes his 2010 Giving Pledge letter (\"My family and I will give up nothing we need or want\") and sets it beside the widow's two coins. It ends with the camel at the eye one more time as the tape slows down: \"...making the needle any wider.\"",
  ],
  hashtags=["#WarrenBuffett", "#GivingPledge", "#Satire", "#VectorArt"],
  pinned="\"My family and I will give up nothing we need or want.\" Generous, or the cheapest pledge ever made? Full album film: " + LONGCUT_URL,
  tags=["Giving Pledge", "Matthew 19:24", "eye of a needle", "vector CRT animation",
        "phosphor green", "electro funk", "157 billion", "philanthropy satire",
        "billionaire satire"]),

 dict(folder="07-charitable-trust", title_song="The Charitable Trust", dur="1:22",
  title='"You Cannot Make a King. You Can Only Ask." | The Charitable Trust',
  alt=['The Charitable Trust: Billionaire Giving, Burned | Cool Radio',
       'Warren Buffett\'s Gilt Portrait Burns | The Charitable Trust (satire)'],
  logline='Eight times over a boom-bap loop: you cannot make a king, you can only ask. Every print on the hotplate burns to reveal the next.',
  body=[
   "Index cards, photographs and archive prints lie on a hotplate, and each one burns to reveal the next. The only colour in the film is fire and the things fire touches: gold on money, molten metal, a cherry can, ember numbers in a pair of lenses. The line \"You cannot make a king. You can only ask.\" comes back eight times, typed, branded, curled and set alight.",
   "Every act, a long-fingered hand turns the knob up a notch. A gilt portrait gets a brass plaque. He folds the newspaper and the factory gate folds away with it. In the end the whole hotplate ignites at once, and the coil cools to black on the last sound.",
   "This is what charity looks like when the giver sets the terms: the asking never changes who holds the crown.",
  ],
  hashtags=["#WarrenBuffett", "#Philanthropy", "#Satire", "#BoomBap"],
  pinned="You cannot make a king. You can only ask. Who are you still asking? Full album film: " + LONGCUT_URL,
  tags=["you cannot make a king", "you can only ask", "charitable trust", "billionaire philanthropy",
        "burning film animation", "boom bap", "lo-fi hip hop", "fire on monochrome",
        "short music video"]),

 dict(folder="04-oracles-moat", title_song="The Oracle's Moat", dur="3:26",
  title='Saint Warren in Stained Glass | The Oracle\'s Moat (a radio play)',
  alt=['"This Is Not a Song." The Oracle\'s Moat | Warren Buffett satire',
       'Does the Kingdom of God Have an Economic Moat? | The Oracle\'s Moat'],
  logline='"This is not a song. Please watch our video." A radio-play sermon staged as a church window that never moves. Only the light does.',
  body=[
   "\"Good evening, shareholders... I mean mourners. Old habits.\" The radio-play version of the Oracle of Omaha, with several voices, staged entirely in leaded glass. The window is cut once and never moves. All the drama is light passing through it, and archive plays behind the lead lines in jewel colours: gold for money, cobalt and emerald for the workers.",
   "Reiniger-style silhouettes act out the reading. The Oracle becomes a stained-glass saint with dark glasses and a halo. Then comes the moat: on \"defensible economic moat\" a ring of dark glass floods around the centre panel and cuts its light off from everyone else. From there the window cracks, and every image after it breaks piece by piece.",
   "It ends the way the recording does. The voice trails off mid-sentence (\"how reasonably priced...\"), the piano plays on, and the window goes dark one pane at a time. This is the close of side A.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#StainedGlass", "#RadioPlay"],
  pinned="Whether eternal life could be purchased below intrinsic value: discuss. Full album film: " + LONGCUT_URL,
  tags=["economic moat", "stained glass animation", "Lotte Reiniger silhouettes", "radio play",
        "shareholders mourners", "financial saint", "kingdom of God", "Luke 12",
        "billionaire satire"]),

 dict(folder="09-golden-calf", title_song="The Gospel of the Golden Calf", dur="4:16",
  title='A Golden Calf Built From Wages | The Gospel of the Golden Calf',
  alt=['The Idol Assembles | The Gospel of the Golden Calf (instrumental)',
       'No Words, Just the Idol | The Gospel of the Golden Calf · Buffett'],
  logline='No words. Wages, coins and molten gold go into the fire, and an idol of glass shards assembles itself hoof by hoof, one beat at a time.',
  body=[
   "The album's only instrumental and its centrepiece. Wages, a widow's two coins, a time clock and molten silver go into the fire, and a calf of glowing glass shards builds itself from the hooves up, one batch of shards on each measured beat.",
   "Then it moves. It turns in a real 3D orbit with bullion and vault doors refracted in its shards. It walks through the NYSE floor and a parade of brands, towers over a town of little glass houses, and splits into a stampede of calves. The Oracle watches from his window with the idol mirrored in his glasses, and he turns the burner up.",
   "At the song's one quiet stretch the light trails go out and the calf stands lit by nothing. Then it ignites, sheds its shards beat by beat, and spirals down a drain.",
  ],
  hashtags=["#GoldenCalf", "#WarrenBuffett", "#Synthwave", "#3DAnimation"],
  pinned="Instrumental. No words needed. What does the calf remind you of? The full album film: " + LONGCUT_URL,
  tags=["golden calf", "idol", "synth boogie", "instrumental music video", "glass shard animation",
        "1985 computer graphics", "dark arpeggio", "money worship", "capitalism art"]),

 dict(folder="05-unaccountability-machine", title_song="The Unaccountability Machine", dur="1:11",
  title='Who Is Responsible for the Unaccountability Machine? | Buffett satire',
  alt=['The Unaccountability Machine (Dan Davies\' "sink") | Cool Radio',
       'A Machine That Swallows Blame | The Unaccountability Machine · Buffett'],
  logline='Dan Davies calls it a sink, like a septic tank. Here it is: a wall-sized machine that takes in complaints and pays out coins.',
  body=[
   "\"There's this thing Dan Davies calls the unaccountability machine... He calls it a sink, 'cause it's like a septic tank.\" The film builds that machine. It fills a wall, drawn and running: a switchboard intake, a conveyor of tiny workers, a glass tube of complaint slips, forty clicking relays, four homeostat gauges that always settle back to centre, and a drain over a riveted septic tank.",
   "The beat drops and the machine runs. Workers fall into the hopper and coins come out of the spout. A typed card goes into the slot: WHERE IS RESPONSIBILITY? The gauges kick and settle, the room floods, and the camera goes straight down into the vortex.",
   "Then the reveal. We pull back, and the whole machine is running inside the Oracle's glasses.",
  ],
  hashtags=["#UnaccountabilityMachine", "#WarrenBuffett", "#DanDavies", "#Satire"],
  pinned="Who is responsible for the unaccountability machine? Wrong answers only. Full album film: " + LONGCUT_URL,
  tags=["unaccountability machine", "Dan Davies", "blame", "cybernetics",
        "Stafford Beer", "homeostat", "septic tank", "corporate responsibility",
        "short music video"]),

 dict(folder="10-unaccountability-machine-1", title_song="The Unaccountability Machine (1)", dur="4:38",
  title='Blame Down, Profit Up | The Unaccountability Machine (1) (satire)',
  alt=['Who Holds the Strings? | The Unaccountability Machine (1) · satire',
       'Buffett\'s Puppet Show | The Unaccountability Machine (1) · satire'],
  logline='A six-storey dollhouse where every floor passes the blame down and every coin rides up to Omaha. Ev-ev-everybody needs a puppet show.',
  body=[
   "\"Three hundred thousand moving parts, and nobody responsible?\" A pink cutaway dollhouse, six storeys of marionettes, swings open on three turntable scratches. A red buck gets handed down from the boardroom floor by floor to the basement sink, while coins ride a riser up to a gold cup on the roof.",
   "\"We delegate almost to the point of abdication\": his hand yanks the bar and every puppet points at the next. The house goes ice-blue room by room while only the chairman's thermostat glows gold, and the camera pulls back to show the Oracle as a giant holding the rig. The sink overflows and the flood climbs the floors.",
   "\"What should we write?\" GREAT INVESTOR, FINANCIAL INNOVATOR and LEGENDARY CAPITAL ALLOCATOR are gilded onto the gable and then scraped off. The façade becomes a headstone and three carved strikes read HERE LIES, with the name line left empty. Then, \"Ev-ev-everybody needs a puppet show\", and the house dances.",
   "Warren Buffett is alive. This is satire, not a death notice.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#Turntablism", "#Animation"],
  pinned="\"Responsibility travels downward, profit travels up.\" Name one company where that isn't true. Full album film: " + LONGCUT_URL,
  tags=["unaccountability machine", "delegate to the point of abdication", "dollhouse animation",
        "marionettes", "puppet show", "here lies", "turntable scratches", "Berkshire Hathaway satire",
        "boom bap"]),

 dict(folder="06-buck-stops-nowhere", title_song="The Buck Stops Nowhere", dur="2:28",
  title='Nobody Signed a Thing. | The Buck Stops Nowhere (Buffett satire)',
  alt=['The Buck Stops Nowhere: Ask the Manager, Ask the Board | Cool Radio',
       'Who Approved It? Nobody. | The Buck Stops Nowhere · Oracle of Omaha'],
  logline='Bring the coffin in, set it by the pew. A red buck of light hops from desk to desk across a grey office and never stops.',
  body=[
   "Grey office archive, from the 1920s through the 1950s, in which only a few reds survive: the Coca-Cola sign, flames, a cherry can, and a hot red spot of lamplight, the buck, hopping desk to desk on the beat. Rubber stamps hit on the sung words: RELAX., NOWHERE, WHO?, HOURLY WAGE.",
   "An org chart builds itself from live clerks, and the camera climbs one chain of command to the top box, where there is no name, only his face with the lenses gone white. A 1945 signature un-writes itself. Every \"Who approved the form?\" gets a literal archive answer: a stamp, a typing pool, a pen on the dotted line.",
   "For \"A moment of silence for the greatest investor of our age\", he looms from below, underlit red, his lenses filled with numbers: FROG 212, WAGE 7.25, NOBODY SIGNED 0.00. Make it quick.",
  ],
  hashtags=["#TheBuckStopsNowhere", "#WarrenBuffett", "#Satire", "#OfficeLife"],
  pinned="Ask the manager. Ask the board. Ask the person who checked the box. Tag whoever checked the box. Full album film: " + LONGCUT_URL,
  tags=["the buck stops nowhere", "the buck stops here", "org chart", "office archive footage",
        "corporate bureaucracy", "rubber stamp", "nobody's wrong", "hourly wage",
        "accountability"]),

 dict(folder="11-empty-plate", title_song="The Oracle's Empty Plate", dur="2:25",
  title='They Cooked. He Brought the Plate. | The Oracle\'s Empty Plate',
  alt=['Steak or Stake? The Oracle\'s Empty Plate | Warren Buffett satire',
       'The Oracle\'s Empty Plate: Graeber, Class War and a Gospel Choir'],
  logline='The farmer raised the cattle, the butcher made the cut, the chef made the dinner, and somehow the richest man brought the empty plate.',
  body=[
   "A funeral banquet laid in red, with an empty carved chair at the head of the table. PROFIT becomes PROPHET when two letters drop out and fill with ticker tape. Then every worker on screen turns into visible pixels, and the pixels start draining away: \"The more your work benefits other people, the less you get paid for it\" (David Graeber).",
   "STEAK becomes STAKE. Cattle, harvest, butcher, knife and chef hand the meal along the line, and then the farmer, butcher and chef are eaten away and their pixels fly onto a real 1951 empty plate as a cut of meat. Next comes an ad campaign at one cut per beat: Coca-Cola, Dairy Queen, Heinz, the drive-in, and his breakfast bag beside the cherry can.",
   "The song quotes his own 2006 line to the New York Times about class warfare (\"...and we're winning\"), and the gospel choir comes in. The answer to \"what does the Oracle manufacture?\" is a printing press running off another annual report.",
  ],
  hashtags=["#WarrenBuffett", "#ClassWarfare", "#DavidGraeber", "#Satire"],
  pinned="\"Everybody had a hand in making something great; somehow the richest man was the one who brought an empty plate.\" Who made your dinner? Full album film: " + LONGCUT_URL,
  tags=["empty plate", "class warfare", "David Graeber", "bullshit jobs", "workers made the product",
        "gospel choir", "Kodachrome food footage", "steak stake", "billionaire breakfast"]),

 dict(folder="12-warren-buffett", title_song="Warren Buffett", dur="1:53",
  title='"Mr. Buffett! Who\'s Responsible?" | Warren Buffett · Cool Radio (satire)',
  alt=['Press Flashes at an Empty Revolving Door | Warren Buffett (Cool Radio)',
       'Where Does the Money Go? | Warren Buffett, a Cool Radio satire'],
  logline='The press pack shouts at a revolving door that nobody comes out of. The questions pile up into a wall: who\'s responsible?',
  body=[
   "A drawn revolving door turns in an empty lobby. Newsreel cameras and flash guns cut against it, and each pass of the glass carries something different: a Cherry Coke can, a burger bag, a frog in a pot, a newspaper, his shadow. Nobody ever walks out.",
   "Then comes extraction. MONEY, PEOPLE and PROFIT are cut out of the footage as giant letters, with vaults, bullion, counting rooms and cash conveyors split into 2x2 and 3x3 grids, faster and faster, while the frog comes to the boil.",
   "In the last act the questions become a Paula Scher-style type wall built line by line over the door: WHERE DOES IT GO? WHO IS ACCOUNTABLE FOR IT? Each word of the final line punches in full frame, WHO'S / RESPONSIBLE / FOR THE / UNACCOUNTABILITY / MACHINE?, and the wall closes to white. Nothing on screen is a real news report. The film is a staged, drawn ambush of an empty door.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#Typography", "#BoomBap"],
  pinned="We really need to know: who's responsible for the unaccountability machine? Full album film: " + LONGCUT_URL,
  tags=["who's responsible", "unaccountability machine", "revolving door", "press flashes",
        "Paula Scher typography", "kinetic typography", "soul guitar boom bap", "Dan Davies",
        "black and white music video"]),

 dict(folder="13-eulogy", title_song="Eulogy For Warren Buffett", dur="1:48",
  title='Eulogy For Warren Buffett (a satire) | Which of You Deserves Rest?',
  alt=['Eulogy For Warren Buffett: You Made Money in Your Sleep (Cool Radio)',
       'A Satirical Eulogy For Warren Buffett, Sung 12 Times | Cool Radio'],
  logline='The cold open, slowed to a lament. Sung twelve times over neo-soul piano: tell me which one of you deserves to rest in peace.',
  body=[
   "The album ends where it began, on the same words. \"You made money in your sleep. They called it a masterpiece. Your workers made money... losing sleep.\" Now it's neo-soul piano and drums, and the question is sung until it fades.",
   "Night money is cut against the night shift: mint furnaces, banknote bricks and silver ingots against the foundry, the switchboard and the time clock. He is seen from behind at a sunset window, can in hand, while his shadow grows across nine worker plates. In the daylight Kodachrome that follows, the whole inventory of his empire passes by, and each refrain returns to the pot, hotter. The line becomes an inscription over an empty crematorium hall and an empty carved chair.",
   "Then the satire is set down. A night-shift worker carries his crate home, first light comes up over a misty field, and a cherry can stands on an empty red seat in the low sun: REST IN PEACE.",
   "Warren Buffett is alive. This is a satirical eulogy for an idea of him, not a death notice.",
  ],
  hashtags=["#WarrenBuffett", "#Satire", "#NeoSoul", "#RestInPeace"],
  pinned="This is satire, not news. The question stands: which one of you deserves to rest in peace? All 13 songs as one film: " + LONGCUT_URL,
  tags=["eulogy", "rest in peace", "you made money in your sleep", "neo soul", "night shift",
        "workers", "satirical eulogy", "dawn", "album closer"]),
]

# ---- thumbnails: what release/thumbs.py actually builds ------------------------
# frames = exact seconds of each film's final.mp4 that thumbs.py grabs (scan label + 0.25 s).
# Regenerate with `python3 -I thumbs.py`; this block must describe the built files.
THUMBS = {
 "03-annual-report": dict(frames=[20.75], text="THEY LOST SLEEP.",
   idea="The underlit Oracle from below, lenses blazing, pushed to the right on black; night-blue / sodium-amber split tone. Amber type stacked at upper left."),
 "01-oracle-of-omaha": dict(frames=[264.25, 226.25], text="JUST THE LITTLE HOUSE.",
   idea="Split frame on a gold diagonal seam: the little house (264.25 s) on the left, the engraved Oracle with blazing gold lenses (226.25 s) on the right. White type along the bottom left."),
 "02-warren-buffett-1": dict(frames=[180.25], text="STILL DOESN'T FIT.",
   idea="Saul Bass red paper: the money-bag camel beside the needle, full frame. Cream type across the top."),
 "08-camel-through-the-needle": dict(frames=[6.75], text="EASIER FOR A CAMEL?",
   idea="The whole phosphor-green vector camel (head, neck, both humps, legs) standing on the horizon line, with the gold needle and its eye on the right; black ground, lines thickened with CRT bloom so they hold at 168 px. Yellow type at upper left."),
 "07-charitable-trust": dict(frames=[32.25], text="FACE IT.",
   idea="The gilt-framed portrait with glowing white lenses, warm fire tint. Big white type at left."),
 "04-oracles-moat": dict(frames=[132.25], text="NOT A SONG.",
   idea="The stained-glass Oracle saint with halo and black lenses, jewel colour. Yellow type at left."),
 "09-golden-calf": dict(frames=[200.25], text="KNEEL.",
   idea="The molten shard calf in profile on black. White type at lower left."),
 "05-unaccountability-machine": dict(frames=[58.25], text="WHERE DOES IT GO?",
   idea="The underlit cyan Oracle with the machine running in his lenses. Cyan type stacked at left."),
 "10-unaccountability-machine-1": dict(frames=[240.25], text="PUPPET SHOW. / A SATIRE",
   idea="The giant Oracle holding the pink six-storey dollhouse rig on strings, purple night. Pink type at left; under it a solid white label reading A SATIRE at 86 px (about twice the old 44 px line) so it reads at 168x94."),
 "06-buck-stops-nowhere": dict(frames=[99.8], text="PASS IT ON (lens readout: BUCK NOWHERE / WAGE 7.25)",
   idea="The Oracle's pink face with smile and both lens rims in frame. The film's scrolling readout is clipped by the lens edges, so the lens interiors are refilled and the film's own readout words are re-set whole in its monospace: BUCK / NOWHERE (left lens), WAGE / 7.25 (right lens). No ghost glyphs, no truncation. A tilted red PASS IT ON rubber stamp at lower left."),
 "11-empty-plate": dict(frames=[80.75, 106.25], text="STEAK OR STAKE?",
   idea="The gold-lens Oracle (106.25 s) fills the frame; in front of him at lower left, the real empty plate with its fork (80.75 s) is cut out on an oval, regraded to cold white china with a dark rim and drop shadow, so it reads as 'he holds out the empty plate'. White type with oxblood stroke at upper left."),
 "12-warren-buffett": dict(frames=[49.75], text="BUSY MAN?",
   idea="The Oracle's giant glasses shadow on the wall with both lenses glowing white, tiny hard-hatted workers carrying boxes past it; high-contrast black and white with a press-flash bloom at upper left. Yellow type at left."),
 "13-eulogy": dict(frames=[107.25], text="EMPTY SEAT.",
   idea="The cherry can on the empty red seat in low dawn sun, light grain. White type at upper left. No 'rest in peace' on the thumbnail, so it cannot read as an obituary."),
 "longcut": dict(frames=["02@156.25", "04@168.25", "08@10.25", "10@79.75", "11@56.25", "05@58.25"],
   text="13 SONGS. ONE BILLIONAIRE.",
   idea="A 3x2 grid of the Oracle in six media (red paper, stained glass, green CRT, dollhouse, Kodachrome, cyan machine), each with opaque lenses, under a black title band in yellow. Series mark reads ALL."),
}

LONGCUT = dict(
 title='Warren Buffett: The Whole Album as One Film | THE ACCOUNTABILITY SINK',
 alt=['THE ACCOUNTABILITY SINK: 13 Songs About the Oracle of Omaha',
      'Who\'s Responsible? A 36-Min Animated Satire of Warren Buffett'],
 logline='13 songs, 13 films, one question: where does responsibility go? The full animated satire of the Oracle of Omaha, one continuous cut.',
 body=[
  "THE ACCOUNTABILITY SINK is an album by Cool Radio about Warren Buffett and \"accountability sinks\", the systems that absorb blame so that nobody is ever responsible. Each song has its own film in its own medium: copper engraving, Saul Bass paper cutouts, stained glass, a green vector screen, a glass-shard idol, a six-storey dollhouse, burning prints, a Paula Scher type wall. The cast runs through all of them: the Oracle (a drawn caricature, never his face), a frog that never notices the water heating, the sink, the workers, and the brands of the empire.",
  "Here it is as one film, in a new running order. A 34-second accusation opens it. Then the origin myth, the parade of debts and the camel through the needle, side A closing on a moat that floods, the golden calf in the middle, and the machine twice over. The coffin, the empty plate and the press ambush follow, and it ends on a eulogy that sings the opening lines back.",
 ],
 hashtags=["#WarrenBuffett", "#TheAccountabilitySink", "#Satire", "#VisualAlbum", "#Animation"],
 pinned="Pick one: the frog, the camel, the calf or the empty plate. Which film hit hardest? Chapters are in the description. Each video is also in the playlist: " + PLAYLIST_URL,
 tags=["visual album", "full album film", "Oracle of Omaha", "Berkshire Hathaway", "accountability sink",
       "unaccountability machine", "Dan Davies", "billionaire satire", "animated film",
       "archival footage", "music documentary"],
)

PLAYLIST = dict(
 title="THE ACCOUNTABILITY SINK: a film in 13 songs (Warren Buffett satire) · Cool Radio",
 description=(
  "Thirteen songs about Warren Buffett, the Oracle of Omaha, and the \"accountability sink\": "
  "the machine that absorbs blame so nobody is ever responsible. Every track has its own animated "
  "film in its own medium, built from a drawn caricature and decades of archival business, labour "
  "and money footage. Watch in this order. It opens with a 34-second accusation and closes with a "
  "eulogy that sings the same words back.\n\n"
  "Prefer one sitting? The full album as one continuous film, with chapters: " + LONGCUT_URL + "\n\n"
  "Songs by Cool Radio. " + DISCLAIMER),
)

RATIONALE = [
 ("1", "03", "Cold open", "34 seconds, the hook that also works as a Short. It plants the question (\"which one of you deserves to rest in peace?\") and the 03:14 time card."),
 ("2", "01", "The myth", "Origin story: Luke 12's barn becomes Berkshire, then the economy, then \"just the little house\". It hard-cuts mid-word, so the next film arrives as a continuation."),
 ("3", "02", "The parade", "The debts pile up on every pass. It cuts mid-word on \"making the needle wider\"..."),
 ("4", "08", "The needle", "...and Camel Through the Needle picks it straight up: the same verses as electro-funk with the Giving Pledge added. Placed back to back, the 'reprise' plays as part two instead of a repeat."),
 ("5", "07", "Charity", "After the Giving Pledge verse, the giving that isn't. Short, hypnotic and loop-based, it gives the ear a break after two long verbal tracks."),
 ("6", "04", "The moat", "A radio-play sermon in stained glass whose voice trails off into piano: the natural close of side A."),
 ("7", "09", "The idol", "The wordless centrepiece. Four minutes without lyrics resets the listener before side B, and the idol assembled from wages is the album's thesis as an image."),
 ("8", "05", "The machine", "Side B opens by naming the system: Dan Davies' unaccountability machine, introduced in 71 seconds."),
 ("9", "10", "The bigger machine", "The same idea at full scale: the six-storey dollhouse and \"Here lies Warren Buffett\" x3. It's the peak of side B."),
 ("10", "06", "The coffin", "After the inscription, the coffin is brought in and the buck circles the office. The funeral now has paperwork."),
 ("11", "11", "The empty plate", "The funeral banquet, with the meal made of workers and the gospel choir. This is the emotional high point and the most quotable track."),
 ("12", "12", "The ambush", "A boom-bap reprise of track 8's monologue that confronts the door: \"Who's responsible?\" Nobody comes out."),
 ("13", "13", "The eulogy", "The satire is set down. The words of track 1 come back slowed into a lament, and it ends at dawn on an empty seat. A bookend."),
]

SHORTS = [
 dict(rank=1, folder="03-annual-report", t_in=0.0, t_out=34.41, length=34.4,
      title="You made money in your sleep. #Shorts",
      description="Track 1 of THE ACCOUNTABILITY SINK by Cool Radio, the whole song. Full album film: " + LONGCUT_URL + "\nSatire. Warren Buffett appears only as a drawn caricature; no real footage of him. Not affiliated with or endorsed by him.",
      why="The whole song is a complete Short with a self-contained hook and payoff (the REST IN PEACE stamp and a hard cut mid-tear). Crop 9:16 centred on the action: hands, the frog pot, the Oracle reveal at 19-23 s, which is centre-framed. Shorts allow up to 3 minutes, so the full 34 s fits."),
 dict(rank=2, folder="11-empty-plate", t_in=57.70, t_out=89.12, length=31.4,
      title="Steak or stake? He brought an empty plate. #Shorts",
      description="From The Oracle's Empty Plate, track 11 of THE ACCOUNTABILITY SINK by Cool Radio. Full album film: " + LONGCUT_URL + "\nSatire. Warren Buffett appears only as a drawn caricature; no real footage of him. Not affiliated with or endorsed by him.",
      why="STEAK becomes STAKE, the hand-to-hand meal relay, workers' pixels flying onto a real empty plate (76.24-81.18), then SAME / SAME / SAME on the little house and \"That's what they want you to think\" (86.32-89.12). It's the most quotable lyric run and the type is legible in a vertical crop."),
 dict(rank=3, folder="10-unaccountability-machine-1", t_in=190.50, t_out=225.50, length=35.0,
      title="What should we write on the headstone? (satire) #Shorts",
      description="Warren Buffett is alive. This is satire, not a death notice. From The Unaccountability Machine (1), track 9 of THE ACCOUNTABILITY SINK by Cool Radio. Full album film: " + LONGCUT_URL + "\nSatire. Warren Buffett appears only as a drawn caricature; no real footage of him. Not affiliated with or endorsed by him.",
      why="\"What should we write?\" GREAT INVESTOR / FINANCIAL INNOVATOR / LEGENDARY CAPITAL ALLOCATOR are gilded and then scraped off on \"No.\", the dark house, then three carved HERE LIES strikes (215.67 / 217.23 / 220.35) and the snap into \"Ev-ev-everybody needs a puppet show\" (223.88). The dollhouse façade is a tall subject that crops naturally to 9:16. \"(satire)\" is in the caption itself, and the Short's description opens with \"Warren Buffett is alive. This is satire, not a death notice.\""),
]
SHORTS_ALT = [
 dict(folder="12-warren-buffett", t_in=89.0, t_out=112.875, length=23.9,
      note="The Scher type wall: WHO'S / RESPONSIBLE / FOR THE / UNACCOUNTABILITY / MACHINE? punching in full frame (104.44-108.08). The typography reads perfectly vertical."),
 dict(folder="02-warren-buffett-1", t_in=23.58, t_out=48.10, length=24.5,
      note="\"Dearly beloved... a small biblical complication.\" Then the Bass titles EVERYBODY / RELAX. / THIS A CAMEL. and the paper camel walking into the 1941 parade."),
]

LEADS = [
 ("11-empty-plate", "Lead single", "Its lyric is the most quotable on the album and its imagery the most universal (food, workers, an empty plate). It has a genuine documented quote as the turn and a gospel-choir lift. It's the easiest video to share with someone who doesn't follow finance."),
 ("10-unaccountability-machine-1", "Second single / the 'event' video", "It has the biggest production (the dollhouse), turntable scratches, and \"Here lies Warren Buffett\" x3 as a shock line. The title and thumbnail must carry the word satire so it never reads as death news."),
 ("03-annual-report", "Short / teaser and album trailer", "At 34 seconds it's the album's thesis. Release it first as a Short a few days before the album, then pin it as the playlist opener."),
]

# ------------------------------------------------------------------------------

def credits_block(folder, title_song):
    s = ledger_summary.summarise(folder)
    yrs = f", {s['years'][0]}–{s['years'][1]}" if s["years"] else ""
    top = "; ".join(s["top"][:5])
    return (f"Song: \"{title_song}\" by {ARTIST}, from the album {ALBUM}.\n"
            f"Animation, design & edit: {ANIM_CREDIT}.\n"
            f"Archival footage: {s['n_clips']} clips from {s['n_titles']} archive films and ads{yrs} "
            f"({ARCHIVE_HOST}), including {top}. Every shot is logged in a per-film source ledger.")


def description(pos, v):
    parts = [v["logline"], ""]
    for p in v["body"]:
        parts += [p, ""]
    parts += [f"Track {pos} of {ALBUM} — full album film: {LONGCUT_URL}",
              f"Playlist (all 13 videos in order): {PLAYLIST_URL}", "",
              credits_block(v["folder"], v["title_song"]), "",
              DISCLAIMER, "", " ".join(v["hashtags"])]
    return "\n".join(parts)


def longcut_description(chs):
    L = LONGCUT
    parts = [L["logline"], ""]
    for p in L["body"]:
        parts += [p, ""]
    parts += ["CHAPTERS"] + [f"{c['t']} {c['label']}" for c in chs] + [""]
    parts += [f"Each video separately (playlist): {PLAYLIST_URL}", "",
              f"Songs by {ARTIST}. Animation, design & edit: {ANIM_CREDIT}.",
              "Archival footage: archive films, newsreels, industrial, training and advertising films, "
              f"1917–2019 ({ARCHIVE_HOST}). Most used: The Money Story (2000), Golden Gate City, "
              "Inside the Fed (1994), Using the Bank (1947), Money Connection (1997), Where the Bankers Bank (1989), "
              "Master Hands (1936), Berlin: Symphony of a Great City (1927), This Is My Railroad (1940), "
              "Life Insurance Occupations (1948), and a 1941 home movie of the Krewe of Rex parade. "
              "Every shot is logged in a per-film source ledger.",
              "Quoted in the lyrics: Dan Davies, The Unaccountability Machine; David Graeber; Luke 12 and Matthew 19; "
              "Warren Buffett's own published words (shareholder letters, the 2010 Giving Pledge letter, "
              "the New York Times 2006).", "",
              DISCLAIMER, "", " ".join(L["hashtags"])]
    return "\n".join(parts)


def tags_for(v):
    t = BASE_TAGS + [v["title_song"]] + v["tags"]
    out = []
    for x in t:
        if x.lower() not in [y.lower() for y in out]:
            out.append(x)
    return out[:15]


def validate(name, title, alts, logline, tags, hashtags):
    errs = []
    for t in [title] + alts:
        if len(t) > 70:
            errs.append(f"{name}: title {len(t)}>70: {t}")
    if len(logline) > 140:
        errs.append(f"{name}: logline {len(logline)}>140")
    if len(tags) != 15:
        errs.append(f"{name}: {len(tags)} tags")
    if sum(len(x) + (2 if " " in x else 0) for x in tags) + len(tags) - 1 > 500:
        errs.append(f"{name}: tags exceed 500 chars")
    if not 3 <= len(hashtags) <= 5:
        errs.append(f"{name}: {len(hashtags)} hashtags")
    return errs


def main():
    rows, total = chapters.table()
    chs = chapters.youtube(rows, total)
    dur = {r["folder"]: r["duration_s"] for r in rows}
    errs, videos = [], []
    for pos, v in enumerate(V, 1):
        tags = tags_for(v)
        errs += validate(v["folder"], v["title"], v["alt"], v["logline"], tags, v["hashtags"])
        r = rows[pos - 1]
        assert r["folder"] == v["folder"], (r["folder"], v["folder"])
        videos.append(dict(
            position=pos, track_id=v["folder"][:2], folder=v["folder"], song_title=v["title_song"],
            duration_s=dur[v["folder"]], longcut_start=chs[pos - 1]["t"],
            longcut_start_s=r["start_s"],
            title=v["title"], alt_titles=v["alt"], logline=v["logline"],
            description=description(pos, v), tags=tags, hashtags=v["hashtags"],
            pinned_comment=v["pinned"],
            thumbnail=f"release/thumbs/{v['folder']}.jpg",
            thumbnail_brief=THUMBS[v["folder"]],
            video=f"{v['folder']}/final/out/final.mp4"))
    lc_tags = (["Warren Buffett", "Cool Radio", "The Accountability Sink", "satire"] + LONGCUT["tags"])[:15]
    errs += validate("longcut", LONGCUT["title"], LONGCUT["alt"], LONGCUT["logline"], lc_tags, LONGCUT["hashtags"])
    longcut = dict(title=LONGCUT["title"], alt_titles=LONGCUT["alt"], logline=LONGCUT["logline"],
                   description=longcut_description(chs), tags=lc_tags, hashtags=LONGCUT["hashtags"],
                   pinned_comment=LONGCUT["pinned"], thumbnail="release/thumbs/00-longcut.jpg",
                   thumbnail_brief=THUMBS["longcut"], video="release/out/accountability-sink-album.mp4",
                   layout={"album_card_s": chapters.ALBUM_CARD, "interstitial_s": chapters.GAP,
                           "end_card_s": chapters.END_CARD},
                   total_s=round(total, 3), total=chapters.stamp(total),
                   chapters=chs, chapter_table=rows)
    if errs:
        print("\n".join(errs))
        sys.exit(1)
    data = dict(album=ALBUM, artist=ARTIST,
                order=[dict(position=i + 1, track_id=f[:2], folder=f, song_title=t)
                       for i, (f, t) in enumerate(chapters.ORDER)],
                order_rationale=[dict(position=int(p), track_id=tid, beat=b, why=w) for p, tid, b, w in RATIONALE],
                playlist=PLAYLIST, videos=videos, longcut=longcut,
                lead_singles=[dict(folder=f, role=r, why=w) for f, r, w in LEADS],
                shorts=SHORTS, shorts_alternates=SHORTS_ALT,
                placeholders={"LONGCUT_URL": LONGCUT_URL, "PLAYLIST_URL": PLAYLIST_URL,
                              "ANIM_CREDIT": ANIM_CREDIT},
                publishing_gates=[dict(gate=g, status=st, closes_when=w) for g, st, w in GATES],
                rights_pass=_R)
    json.dump(data, open(os.path.join(HERE, "release.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(HERE, "RELEASE.md"), "w").write(markdown(data))
    print(f"ok: {len(videos)} videos + long cut, total {longcut['total']}")


def fmt_t(s):
    m, sec = divmod(s, 60)
    return f"{int(m)}:{sec:05.2f}"


def markdown(d):
    o = [f"# {d['album']} — release kit ({d['artist']})", "",
         "Generated by `build_release.py` (copy), `chapters.py` (long-cut chapters from ffprobe) and "
         "`ledger_summary.py` (archival credits from each film's `source-ledger.json`). Machine-readable twin: `release.json`. "
         f"Fill the placeholders `{LONGCUT_URL}` and `{PLAYLIST_URL}` at upload time.", "",
         "## Playlist", "", f"**Title:** {d['playlist']['title']}", "", "**Description:**", "", "```",
         d["playlist"]["description"], "```", "",
         "## Running order and why", "",
         "The arc runs cold open → myth → parade → needle → charity → moat → idol → machine → bigger machine → coffin → empty plate → ambush → eulogy. "
         "Side A (1-6) is the case against the man: where the fortune came from and what it was for. It closes on the moat trailing into piano. "
         "The wordless calf (7) is the hinge. Side B (8-13) is the case against the system, the machine that makes nobody responsible, "
         "and it ends by handing the opening accusation back as a lament.", "",
         "| # | track id | beat | why here |", "|---|---|---|---|"]
    for r in d["order_rationale"]:
        song = d["order"][r["position"] - 1]["song_title"]
        o.append(f"| {r['position']} | {r['track_id']} {song} | {r['beat']} | {r['why']} |")
    o += ["", "**Hand-offs to protect in the long cut:** 01 and 02 end on true hard cuts mid-word, so the 2.0 s interstitial after them should be "
          "a cut to black (no fade) so the break still feels like a tear. 04 trails off and earns the pause. 09 → 05 runs from wordless to spoken.", "",
          "**Bookend:** the album opens (03) and closes (13) on the same lyric, \"You made money in your sleep... which one of you deserves to rest in peace\". "
          "Track 1's 03:14 time card is on screen (03:14:00 → 03:14:11, stamped REST IN PEACE). "
          "*Check before publishing:* the brief says the clock returns at 03:16 in the Eulogy, but no clock card is in `13-eulogy/final/out/final.mp4` "
          "(its coda is a worker walking home → dawn over a misty field → the cherry can on an empty red seat, \"REST IN PEACE.\"). "
          "None of the copy below promises the clock callback. If it gets added in the long cut's end card, it can be mentioned then.", "",
          "## Lead singles and Shorts", ""]
    for l in d["lead_singles"]:
        o.append(f"- **{l['role']}: {l['folder']}.** {l['why']}")
    o += ["", "### Vertical Short cuts (9:16, from the finished films; times in seconds of each film's final.mp4)", "",
          "| # | film | in → out | length | caption | description | why |", "|---|---|---|---|---|---|---|"]
    for s in d["shorts"]:
        o.append(f"| {s['rank']} | {s['folder']} | {fmt_t(s['t_in'])} → {fmt_t(s['t_out'])} ({s['t_in']:.2f}–{s['t_out']:.2f} s) | {s['length']} s | {s['title']} | {s['description'].replace(chr(10), ' ')} | {s['why']} |")
    o += ["", "Alternates:"]
    for s in d["shorts_alternates"]:
        o.append(f"- {s['folder']} {fmt_t(s['t_in'])} → {fmt_t(s['t_out'])} ({s['length']} s): {s['note']}")
    o += ["", "Every Short caption should link the full film, and the Short's description should carry the one-line satire disclaimer.", "",
          "## Satire guard-rails applied", "",
          "- Titles quote only lyrics of record or ask questions. No title states a fact about Buffett's conduct, health or death. "
          "The two death-themed videos (10, 13) carry 'satire' in their titles, 10 also on its thumbnail (A SATIRE label), and both descriptions say plainly: \"Warren Buffett is alive.\" The HERE LIES Short has (satire) in its caption and the same line in its description.",
          "- Real quotes are named as his published words, with their source (shareholder letters, 2010 Giving Pledge letter, NYT 2006). Nothing else is attributed to him.",
          "- Thumbnails use only frames of the drawn caricature, silhouettes, traces and archive. No photo of him, and no news chyrons or breaking-news styling.",
          "- Brands appear as archival ads and signage. Every description says that no brand endorses the video.",
          "- Rights: every source ledger marks rights as *unverified* (public-domain-leaning archive, clear per use). The descriptions credit sources "
          "but do **not** claim public domain. The evidence pass is done (`RIGHTS.md`); human sign-off on the remaining sources is still a publishing gate (see Repair).", ""]
    # long cut
    L = d["longcut"]
    o += ["## The long cut", "", f"**Title:** {L['title']}", "", "**A/B alternates:**"] + [f"- {a}" for a in L["alt_titles"]] + [
          "", f"**Logline:** {L['logline']}", "",
          f"**Layout:** {L['layout']['album_card_s']} s album card, 13 films in order, {L['layout']['interstitial_s']} s interstitial after "
          f"each of the first 12, {L['layout']['end_card_s']} s end card. Total **{L['total']}** ({L['total_s']} s).", "",
          "| # | film | exact start (s) | duration (s) | chapter stamp |", "|---|---|---|---|---|"]
    for r, c in zip(L["chapter_table"], L["chapters"]):
        o.append(f"| {r['pos']} | {r['folder']} | {r['start_s']:.3f} | {r['duration_s']:.3f} | {c['t']} |")
    o += ["", "Chapter stamps are floored to the second, so each one lands inside the 2.0 s card that names the track. YouTube requires every chapter to be "
          "at least 10 s long, and the 4.0 s album card is shorter than that, so the 00:00 chapter is labelled \"Album card + 1. ...\".", "",
          "**Description:**", "", "```", L["description"], "```", "",
          f"**Pinned comment:** {L['pinned_comment']}", "", f"**Tags:** {', '.join(L['tags'])}", "",
          f"**Thumbnail** (`{L['thumbnail']}`): text \"{L['thumbnail_brief']['text']}\". {L['thumbnail_brief']['idea']}", ""]
    o += ["## The 13 videos", ""]
    for v in d["videos"]:
        tb = v["thumbnail_brief"]
        o += [f"### {v['position']}. {v['song_title']} (track id {v['track_id']}, {[x for x in V if x['folder']==v['folder']][0]['dur']})", "",
              f"**Title:** {v['title']}", "", "**A/B alternates:**", f"- {v['alt_titles'][0]}", f"- {v['alt_titles'][1]}", "",
              f"**Logline:** {v['logline']}", "", "**Description:**", "", "```", v["description"], "```", "",
              f"**Pinned comment:** {v['pinned_comment']}", "", f"**Tags (15):** {', '.join(v['tags'])}", "",
              f"**Thumbnail** (`{v['thumbnail']}`): frames {', '.join(str(x) + ' s' for x in tb['frames'])}; text \"{tb['text']}\". {tb['idea']}", ""]
    o += REPAIR
    return "\n".join(o)


def _rights():
    try:
        return json.load(open(os.path.join(HERE, "rights-pass.json")))["summary"]
    except Exception:
        return None


_R = _rights()
_RLINE = (f"{_R['by_status_sources'].get('CLEARED-ON-RECORD', 0)} of {_R['sources']} source films "
          f"({_R['by_status_clips'].get('CLEARED-ON-RECORD', 0)} of {_R['clips']} ledger clip entries) are cleared on record: the archive page states public domain. "
          f"{_R['by_status_sources'].get('NEEDS DECISION', 0)} sources ({_R['by_status_clips'].get('NEEDS DECISION', 0)} clips, in "
          + ", ".join(f[:2] for f, c in _R["per_film"].items() if c.get("NEEDS DECISION")) +
          ") need a human decision: sign off, replace or cut") if _R else "rights_pass.py has not been run"

GATES = [
 ("Long-cut and playlist links", "OPEN (upload-time)",
  f"`{LONGCUT_URL}` and `{PLAYLIST_URL}` can only be filled once the long cut and playlist exist on YouTube. Upload the long cut and create the playlist first, set both constants at the top of `build_release.py`, re-run it, then upload the 13 videos and 3 Shorts with the regenerated copy. `grep -c '\\[LINK:' RELEASE.md` must return 0 before any single goes live."),
 ("ANIM_CREDIT", "OPEN (director sign-off)",
  f"The current credit line is \"{ANIM_CREDIT}\". The director has to confirm or replace it in `build_release.py`. It appears in all 13 descriptions and the long-cut description."),
 ("Rights clearance", "EVIDENCE DONE, SIGN-OFF OPEN",
  "`rights_pass.py` read every source page (the movingimagearchive.com rights block, cross-checked against the Internet Archive item licence) and wrote `RIGHTS.md` / `rights-pass.json`. " + _RLINE +
  ". The 'Needs decision' table in `RIGHTS.md` is the remaining work. The per-film ledgers are left as written ('unverified'). Until sign-off, the descriptions and the end card keep crediting sources without claiming public domain."),
]

REPAIR = [
 "## Repair", "",
 "Fixes for the critic's must-fix list. Everything below is regenerated by the scripts, so re-running them gives the same pack.", "",
 "- **Track 10 / position 9 (the 'event' video).** The title is now `Blame Down, Profit Up | The Unaccountability Machine (1) (satire)` (65 chars), and both A/B alternates carry 'satire' as well. The description gains the line \"Warren Buffett is alive. This is satire, not a death notice.\", matching 13. On the thumbnail, A SATIRE is now a solid white label set at 86 px (it was a 44 px line) and is legible at 168x94 (`thumbs-mobile.jpg`).",
 "- **Short #3 (10, 190.50-225.50 s).** The caption is now `What should we write on the headstone? (satire) #Shorts`. Every Short now has its own `description`. #3's description opens with \"Warren Buffett is alive. This is satire, not a death notice.\"",
 "- **11-empty-plate.jpg (lead single).** Rebuilt. The gold-lens Oracle (106.25 s) fills the frame. The real empty plate with its fork (80.75 s) is cut out on an oval, regraded to white china with a dark rim and a drop shadow, and set in front of him at lower left, so he holds out the empty plate. Plate rim and fork read at 168x94.",
 "- **08-camel-through-the-needle.jpg.** Re-picked at 6.75 s. The whole vector camel (head, neck, both humps, legs) stands on the horizon beside the gold needle and its eye, with the lines thickened so they survive at 168 px.",
 "- **06-buck-stops-nowhere.jpg.** Rebuilt from 99.8 s, where the face, smile and both lens rims are in frame. The film's readout scrolls and is clipped by the lens edge, so the lens interiors are refilled and the film's own words are re-set whole in its monospace: BUCK / NOWHERE and WAGE / 7.25. Nothing is truncated, there are no ghost glyphs, and the rims read as his glasses. PASS IT ON is unchanged.",
 "- **12-warren-buffett.jpg.** Switched to 49.75 s: the Oracle's giant glasses shadow on the wall, both lenses glowing white, with hard-hatted workers walking past. High-contrast B/W with a flash bloom. It reads clearly at 168x94.",
 "- **Thumbnail briefs.** `THUMBS` in `build_release.py` now describes the files `thumbs.py` actually builds: the exact source seconds (scan label + 0.25 s) and the text on each thumbnail, including the long-cut grid at 02@156.25 / 04@168.25 / 08@10.25 / 10@79.75 / 11@56.25 / 05@58.25. The old plan (WHO DESERVES REST?, REST IN PEACE?, EMPTY PLATE, $157B CAMEL, FINANCIAL SAINT, the 02@62.5 grid) is gone from `release.json` and this file.",
 "- **Long-cut path.** `release.json` longcut.video is now `release/out/accountability-sink-album.mp4`, matching LONGCUT.md and the built file.",
 "- **Long cut not rebuilt.** No join, sync or chapter error was reported. The chapter labels use song names, not video titles, so the title change does not touch them, and the chapters in `out/chapters.txt`, the CHAPTERS block and `release.json` are unchanged (regenerated and diffed).",
 "- **thumbs-mobile.jpg** was regenerated and re-checked on white and dark at 168x94 and 320x180. All 14 thumbnails read, including the four that were rebuilt and the larger A SATIRE label.", "",
 "### Publishing gates (still open: do not publish until each one is closed)", "",
 "| gate | status | what closes it |", "|---|---|---|",
] + [f"| {g} | {st} | {w} |" for g, st, w in GATES] + [""]


if __name__ == "__main__":
    main()
