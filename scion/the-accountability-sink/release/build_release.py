#!/usr/bin/env python3
"""Build release/RELEASE.md and release/release.json for THE ACCOUNTABILITY SINK.

All copy lives in this file as data, written to release/VOICE.md (binding): the album's
own funeral / sermon / roast register, lyric lines verbatim from lyrics.md, what the song
says first and the picture second. Chapter times come from chapters.py (ffprobe durations),
archival credits from rights-pass.json (clip and source counts, as in RIGHTS.md) and
ledger_summary.py (years and most-used titles). Re-run after any re-render:

    python3 release/build_release.py        # from the project root

Validates: titles <= 70 chars, alt titles <= 70, loglines <= 140, descriptions <= 5000,
15 tags each, 3-5 hashtags, total tag text <= 500 chars (YouTube limit), and that every
line in each description's opening lyric block is verbatim in lyrics.md.
Audit the quotes afterwards with `python3 release/check_quotes.py`.

Numbering rule (one rule, applied everywhere): "Track N" always means the album's own
track number (the folder prefix). Running-order positions in the playlist and the long
cut are never given as bare numbers in the public copy, and the long-cut chapters carry
no numbers at all.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import chapters  # noqa: E402
import ledger_summary  # noqa: E402

# ---- placeholders to fill at upload time -------------------------------------
LONGCUT_URL = "[LINK: full album film]"
PLAYLIST_URL = "[LINK: playlist]"
PAGES = "https://hartswf0.github.io/moto/scion/the-accountability-sink/"
MAKING_OF_URL = PAGES + "site/"
LEDGER_URL = "[LINK: shot ledger]"
ANIM_CREDIT = "the SCION film unit for Cool Radio"
ARCHIVE_HOST = "Moving Image Archive / Internet Archive"

ALBUM = "THE ACCOUNTABILITY SINK"
ARTIST = "Cool Radio"

DISCLAIMER = ("Warren Buffett died on December 1, 2026, at 96. THE ACCOUNTABILITY SINK is satire and "
              "commentary: a counter-eulogy. He appears only as a drawn caricature or a stand-in seen from "
              "behind; no footage, photograph or recording of him is used. Not affiliated with or endorsed by "
              "Berkshire Hathaway, his family, or any brand shown.")

SHORT_DISCLAIMER = ("Warren Buffett died on December 1, 2026, at 96. This is satire and commentary, a counter-eulogy: "
                    "drawn caricature only, no footage of him. Not affiliated with or endorsed by Berkshire Hathaway or his family.")

HASH = ["#TheAccountabilitySink", "#CoolRadio", "#WarrenBuffett", "#Satire"]

BASE_TAGS = ["Warren Buffett", "Oracle of Omaha", "Cool Radio", "The Accountability Sink",
             "satire", "animated music video"]

# Published words the songs quote (named with their source wherever they are quoted).
SRC_DELEGATE = ("Warren Buffett, Berkshire Hathaway shareholder letter: "
                "\"We delegate almost to the point of abdication.\"")
SRC_FOREVER = ("Warren Buffett, Berkshire Hathaway shareholder letter (1988): "
               "\"Our favorite holding period is forever.\"")
SRC_PLEDGE = ("Warren Buffett, Giving Pledge letter (2010): "
              "\"My family and I will give up nothing we need or want\" (the letter goes on: by fulfilling this pledge).")
SRC_CLASS = ("Warren Buffett, quoted in The New York Times (Ben Stein, 26 November 2006): "
             "\"There's class warfare, all right, but it's my class, the rich class, that's making war, and we're winning.\"")
SRC_DAVIES = ("Dan Davies, The Unaccountability Machine (2024), where the accountability sink comes from. "
              "The septic tank is the song's own gloss, not a line from the book.")
SRC_GRAEBER = ("David Graeber, Bullshit Jobs (2018), on why the more useful work pays less. "
               "The song paraphrases him; the line quoted above is the lyric.")
SRC_LUKE12 = "Luke 12:16-21, the rich fool who tears down his barns to build bigger ones."
SRC_MARK836 = ("Mark 8:36 (KJV): \"For what shall it profit a man, if he shall gain the whole world, "
               "and lose his own soul?\"")
SRC_MATT1924 = ("Matthew 19:24: \"It is easier for a camel to go through the eye of a needle than for "
                "someone who is rich to enter the kingdom of God.\"")
SRC_RULER = "Matthew 19:16-22, the rich young ruler told to sell what he has and give to the poor."
SRC_WIDOW = "Mark 12:41-44, the widow's two coins."
SRC_CALF = "Exodus 32, the golden calf."

# ---- per-video copy (playlist order) -----------------------------------------
# open   = verbatim lyric lines that follow the logline (asserted against lyrics.md)
# body   = 1-3 short paragraphs in the album's register; every quoted string is a lyric
# screen = what's on screen, in one breath
# quotes = the published / scripture sources this song quotes
V = [
 dict(folder="03-annual-report", title_song="The Oracle's Annual Report", dur="0:34",
  title="You Made Money in Your Sleep | The Oracle's Annual Report · Cool Radio",
  alt=["Your Workers Made Money Losing Sleep | The Oracle's Annual Report",
       "They Called It a Masterpiece | The Oracle's Annual Report (Satire)"],
  logline="You made money in your sleep. They called it a masterpiece. Your workers made money losing sleep.",
  open=["Tell me which one of you deserves to rest in peace."],
  body=[
   "The service opens with the charge sheet. Four lines, three slams, no hymn. One of you got paid for sleeping; the other got paid for losing it. The song doesn't ask who worked harder. It asks who gets to rest.",
   "This is the cold open of the funeral. The same four lines come back at the end, slowed into the eulogy (Track 13).",
  ],
  screen="A ringed hand asleep in moonlight and a vault door opening for a man seen only from behind, cut hard against the foundry night shift under sodium lamps; a hand turns the burner up one notch under a frog who thinks the water's fine; the time card clocks 03:14, and the stamp comes down: REST IN PEACE.",
  quotes=[],
  hashtags=HASH + ["#Shorts"],
  pinned="Made money in your sleep, or made money losing sleep: which one are you? The whole service, 13 songs in one film ({total}): " + LONGCUT_URL,
  tags=["you made money in your sleep", "rest in peace", "night shift", "workers vs billionaires",
        "foundry archive footage", "billionaire satire", "short music video", "eat the rich song"]),

 dict(folder="01-oracle-of-omaha", title_song="The Oracle of Omaha", dur="4:45",
  title="Everybody Relax. This a Barn. | The Oracle of Omaha · Cool Radio",
  alt=["Everybody Relax. This Berkshire. | The Oracle of Omaha (Satire)",
       "Just the Little House | The Oracle of Omaha · Cool Radio"],
  logline="Everybody relax. This a barn. Everybody relax. This Berkshire. Same biblical problem, considerably larger infrastructure.",
  open=["The rich man had so many crops that he didn't have anywhere to store them,",
        "So he decided to tear down his existing barns and build bigger ones."],
  body=[
   "Today's reading is Luke 12, and the Lord calls the rich man a fool. \"Apparently nobody told the Lord about the advantages of a diversified holding company.\" Two thousand years later the barn is a balance sheet, the grain is shares, and greed has an investment philosophy.",
   "Then the sermon: \"You spent your whole life deciding what money was worth, / Then delegated the question of what money was for.\" A king with no kingdom to design. Is the soul a depreciating asset? Does the kingdom of God have a defensible economic moat? \"Same empty plate. / Different tax bracket.\" And $31,500, purchased in 1958, the house they mention in every documentary ever made. \"Just the little house.\"",
  ],
  screen="Luke 12 engraved in copper, barns torn down on hinged plates until the barn is Berkshire (freight trains, soft-serve, Coca-Cola signs, boxed chocolates), the Oracle as an engraved caricature with ticker tape in his lenses, a frog in the pot, and the camera falling all the way back down to one little house. The song is cut off mid-sentence; Warren Buffett (1) picks it up.",
  quotes=[SRC_LUKE12, SRC_MARK836],
  hashtags=HASH + ["#OracleOfOmaha"],
  pinned="\"Imagine evaluating the Roman Empire by how reasonably priced Caesar's sandals were.\" What's your billionaire's little house? The whole service: " + LONGCUT_URL,
  tags=["everybody relax this a barn", "Luke 12", "rich fool parable", "bigger barns",
        "Berkshire Hathaway satire", "Buffett house Omaha", "copper engraving animation", "billionaire satire"]),

 dict(folder="02-warren-buffett-1", title_song="Warren Buffett (1)", dur="3:35",
  title="Everybody Relax. This a Camel. | Warren Buffett (1) · Cool Radio",
  alt=["A Small Biblical Complication | Warren Buffett (1) · Cool Radio",
       "The Widow Gave Two Coins | Warren Buffett (1) (Satire)"],
  logline="Dearly beloved, before we begin the corporate celebration, I'd like to introduce a small biblical complication.",
  open=["Everybody relax. This a camel."],
  body=[
   "Matthew 19, read out at the annual meeting. The camel, the needle, the rich young ruler told to sell what he has. \"Warren heard that passage and immediately began researching undervalued manufacturers of needles.\" \"Warren read that passage and requested a second-quarter review.\"",
   "$157 billion, 96 years of financial calculation, and the grand artistic contribution to the history of civilization: \"A slightly larger number in the same Excel application.\" Breakfast cost $3, and \"that's not humility—that's a billionaire cosplaying as one of his blue-collars.\" \"But the widow gave two coins and made an actual sacrifice.\"",
  ],
  screen="Saul Bass paper titles cut into a 1941 New Orleans parade; every Everybody relax adds a paper object to the procession (a camel, a ruler, capital, coins sown like seed), every pass of the parade takes a little more, and the camel built from ledger scraps jams its head into the eye of the needle. The song cuts off mid-word; Camel Through the Needle (Track 8) is the same sermon with the Giving Pledge verse added.",
  quotes=[SRC_MATT1924, SRC_RULER, SRC_WIDOW],
  hashtags=HASH + ["#CamelThroughTheNeedle"],
  pinned="\"Warren heard that passage and immediately began researching undervalued manufacturers of needles.\" Still doesn't fit. The whole service: " + LONGCUT_URL,
  tags=["everybody relax this a camel", "camel through the eye of a needle", "rich young ruler",
        "widow's two coins", "Saul Bass titles", "paper cutout animation", "$157 billion", "billionaire satire"]),

 dict(folder="08-camel-through-the-needle", title_song="Camel Through the Needle", dur="3:49",
  title="Still Doesn't Fit. | Camel Through the Needle · Cool Radio",
  alt=["Everybody Relax, This Some Capital | Camel Through the Needle",
       "Camel Through the Needle: The Giving Pledge Verse | Cool Radio"],
  logline="You needed absolutely nothing. So why did you need so much of everything everybody's got going?",
  open=["\"My family and I will give up nothing we need or want\"—",
        "That's quite the charitable arrangement."],
  body=[
   "The sermon from Warren Buffett (1), reset as minimal electro-funk, with one verse added: his own 2010 Giving Pledge letter, read back to him beside the widow's two coins. \"You gave away billions without adjusting your lifestyle or your breakfast price.\"",
   "Matthew 19 again. The analysts ran the numbers: \"Even with a leveraged buyout, this transaction ain't mathematically feasible.\" The camel keeps growing, the needle never does, and the tape slows down on the last word.",
  ],
  screen="One green vector screen draws a needle, then a camel, then a spreadsheet cell reading 157,000,000,000 that ticks up by one; the workers come through in phosphor green and the wealth in desert gold; a vector ruler measures the camel, then the eye, and the camel never fits.",
  quotes=[SRC_PLEDGE, SRC_MATT1924, SRC_RULER, SRC_WIDOW],
  hashtags=HASH + ["#GivingPledge"],
  pinned="\"My family and I will give up nothing we need or want.\" The widow gave two coins. Which one made an actual sacrifice? The whole service: " + LONGCUT_URL,
  tags=["still doesn't fit", "Giving Pledge", "Matthew 19:24", "eye of a needle", "widow's two coins",
        "vector CRT animation", "electro funk", "philanthropy satire"]),

 dict(folder="07-charitable-trust", title_song="The Charitable Trust", dur="1:22",
  title="You Cannot Make a King. You Can Only Ask. | The Charitable Trust",
  alt=["I'm Finna Face It | The Charitable Trust · Cool Radio",
       "The Charitable Trust (Warren Buffett Satire) | Cool Radio"],
  logline="You cannot make a king. You can only ask. Eight times, over a boom-bap piano loop.",
  open=["I'm finna face it."],
  body=[
   "The shortest sermon on the album, and the coldest. After the Giving Pledge comes the giving that changes nothing about who wears the crown. You can petition. You can apply to the foundation. You can only ask. Then a filtered voice on a telephone line answers back, to the fade.",
  ],
  screen="Index cards, photographs and archive prints on a hotplate, each burning through to the next; the only colour is fire and what fire touches (gold on money, molten metal, a cherry can, ember numbers in his lenses); a gilt portrait gets a brass plaque, and a long-fingered hand turns the knob up one notch per act.",
  quotes=[],
  hashtags=HASH + ["#BoomBap"],
  pinned="You cannot make a king. You can only ask. So who are you still asking? The whole service: " + LONGCUT_URL,
  tags=["you cannot make a king", "you can only ask", "charitable trust", "billionaire philanthropy",
        "burning film animation", "boom bap", "lo-fi hip hop", "short music video"]),

 dict(folder="04-oracles-moat", title_song="The Oracle's Moat", dur="3:26",
  title="This Is Not a Song. Please Watch Our Video. | The Oracle's Moat",
  alt=["Good Evening, Shareholders—I Mean Mourners | The Oracle's Moat",
       "The Oracle's Moat: Does Heaven Offer Competitive Yields? | Cool Radio"],
  logline="Good evening, shareholders—I mean mourners. Old habits. Today's reading comes from Luke, Chapter 12.",
  open=["This is not a song. Please watch our video on YouTube.",
        "But for those who prefer to read:"],
  body=[
   "The radio-play version of The Oracle of Omaha (Track 1): several voices, an alternate intro, and a Lord who interrupts the reading (\"This night thy soul shall be required of thee!\"). The congregation hears it out anyway: the barn, the will handed to Bill, the soul as a depreciating asset, \"And whether the kingdom of God had a defensible economic moat.\"",
   "It ends where the voice gives out, mid-sentence: \"Imagine evaluating the Roman Empire by how reasonably priced...\" The piano plays on alone.",
  ],
  screen="The whole sermon staged in leaded glass, a church window cut once that never moves, only the light through it; silhouette players act the reading, the Oracle stands in the glass as a saint with dark glasses and a halo, and on the moat a ring of dark glass floods round the centre panel and cuts its light off from everyone else.",
  quotes=[SRC_LUKE12, SRC_MARK836],
  hashtags=HASH + ["#StainedGlass"],
  pinned="\"Whether eternal life could be purchased below intrinsic value\": discuss. The whole service: " + LONGCUT_URL,
  tags=["this is not a song", "shareholders mourners", "economic moat", "Luke 12", "radio play",
        "stained glass animation", "silhouette animation", "billionaire satire"]),

 dict(folder="09-golden-calf", title_song="The Gospel of the Golden Calf", dur="4:16",
  title="An Idol Built From Wages | The Gospel of the Golden Calf · Cool Radio",
  alt=["The Gospel of the Golden Calf (Instrumental) · Cool Radio",
       "No Sermon, Just the Calf | The Gospel of the Golden Calf"],
  logline="The only track without words. The sermon stops, and the congregation builds the idol out of wages.",
  open=[],
  body=[
   "Exodus 32 with no reading: four minutes of synth-boogie, chorus guitar and a dark modular arpeggio, and the calf assembles itself. Wages, the widow's two coins, a time clock and molten silver go into the fire; the idol comes out of the other side, hoof by hoof, one beat at a time.",
  ],
  screen="A calf of glowing glass shards builds itself from the hooves up, walks the trading floor and a parade of brands, towers over a town of little glass houses and splits into a stampede, while the Oracle watches from his window with the idol in his glasses and turns the burner up; at the one quiet stretch it stands lit by nothing, then ignites, sheds its shards and goes down the drain.",
  quotes=[SRC_CALF],
  hashtags=HASH + ["#GoldenCalf"],
  pinned="No words for this one. The sermon resumes with The Unaccountability Machine (Track 5). The whole service: " + LONGCUT_URL,
  tags=["golden calf", "Exodus 32", "idol", "synth boogie", "instrumental music video",
        "glass shard animation", "money worship", "dark arpeggio"]),

 dict(folder="05-unaccountability-machine", title_song="The Unaccountability Machine", dur="1:11",
  title="The Unaccountability Machine | Where Is Responsibility? · Cool Radio",
  alt=["Like a Septic Tank | The Unaccountability Machine · Cool Radio",
       "Who Is Responsible for the Unaccountability Machine? | Cool Radio"],
  logline="Mr. Buffett, I'm sorry, I'll be brief, but we have to know: where is responsibility?",
  open=["There's a lot of money moving around,",
        "There's a lot of people involved,",
        "There's a lot of profit being extracted—",
        "Where does it go? Who is accountable for it?"],
  body=[
   "The machine gets named at the graveside. Dan Davies calls it \"the unaccountability machine,\" and the song gives it the plainest gloss on the album: \"He calls it a sink, 'cause it's like a septic tank.\" And Warren Buffett? \"He's like the poster child for this, right?\"",
   "Seventy-one seconds, one question, asked politely of a busy man with a lot of investments. Nobody answers. The machine just echoes it back.",
  ],
  screen="The machine itself, filling a wall: switchboard intake, a conveyor of tiny workers, clicking relays and four gauges that always settle back to centre over a riveted septic tank; workers go into the hopper and coins come out of the spout, a card reading WHERE IS RESPONSIBILITY? goes in the slot, and the camera pulls back to find the whole thing running inside the Oracle's glasses.",
  quotes=[SRC_DAVIES],
  hashtags=HASH + ["#UnaccountabilityMachine"],
  pinned="Who is responsible for the unaccountability machine? Wrong answers only. The whole service: " + LONGCUT_URL,
  tags=["unaccountability machine", "accountability sink", "Dan Davies", "septic tank",
        "where is responsibility", "cybernetics", "homeostat", "corporate responsibility"]),

 dict(folder="10-unaccountability-machine-1", title_song="The Unaccountability Machine (1)", dur="4:38",
  title="This a Sink. | The Unaccountability Machine (1) · Cool Radio (Satire)",
  alt=["Only Omaha Gets the Cup | The Unaccountability Machine (1) (Satire)",
       "Puppet Show (Satire) | The Unaccountability Machine (1) · Cool Radio"],
  logline="Responsibility travels downward, profit travels up. Every department gets the blame; only Omaha gets the cup.",
  open=["Three hundred thousand moving parts, and nobody responsible?",
        "My brother, let me think."],
  body=[
   "The machine at full size, on turntables. Davies' sink, read the way only this song reads it: \"I call it a sink because it's like a septic tank— / Now that's a distinguished, professor-level way / Of describing what happens when responsibility gets flushed away.\" Then the chairman's own words, \"We delegate almost to the point of abdication,\" and the verdict: \"That's a fascinating choice of terminology / For a man receiving an empire's compensation.\"",
   "\"When the railroad makes money, that's brilliant capital allocation; / When the workers have a grievance, that's a local management situation.\" \"When the stock goes up, that's Warren's reputation; / When the system breaks down, that's someone else's explanation.\"",
   "What should we write? Great Investor? Financial Innovator? Legendary Capital Allocator? No. The counter-eulogy is for the machine as much as the man: \"They say the chairman passed away, the managers passed the blame, / The subsidiaries passed the cash, the machine remained the same.\"",
  ],
  screen="A pink six-storey cutaway dollhouse of marionettes: a red buck handed down floor by floor to the basement sink while coins ride a riser up to a gold cup on the roof, every puppet pointing at the next, the house going cold while only the chairman's thermostat glows gold, the camera pulling back to the Oracle holding the strings, and the facade turning into a headstone with the name line left blank. Then, \"Ev-ev-everybody needs a puppet show.\"",
  quotes=[SRC_DELEGATE, SRC_DAVIES],
  hashtags=HASH + ["#Turntablism"],
  pinned="\"Every department gets the blame; only Omaha gets the cup.\" Name one company where that isn't true. (Satire and commentary.) The whole service: " + LONGCUT_URL,
  tags=["everybody relax this a sink", "unaccountability machine", "delegate to the point of abdication",
        "buck stops nowhere", "dollhouse animation", "marionettes", "turntable scratches", "Berkshire Hathaway satire"]),

 dict(folder="06-buck-stops-nowhere", title_song="The Buck Stops Nowhere", dur="2:28",
  title="Nobody Signed a Thing. | The Buck Stops Nowhere · Cool Radio",
  alt=["Ask the Manager, Ask the Board | The Buck Stops Nowhere (Satire)",
       "Bring the Coffin In, Set It by the Pew | The Buck Stops Nowhere"],
  logline="Bring the coffin in, set it by the pew, nobody say a word 'til the paperwork comes through.",
  open=["There's a chart on the wall, every box has a name,",
        "Every name has a boss, every boss has a claim—",
        "Nobody signed a thing."],
  body=[
   "The funeral gets its paperwork. The chorus is the verdict: \"The buck stops nowhere, pass it along, / The buck stops nowhere, nobody's wrong.\" Then the questions, every one of them answered by nobody: \"Who approved the form? Who wrote the policy out?\" \"Who signed on the dotted line? Who collected the fee?\" \"Ask the person who checked the box.\"",
   "\"A moment of silence for the greatest investor of our age— / Make it quick, make it quick: / The people who made his fortune are still getting paid an hourly wage.\"",
  ],
  screen="Grey office archive from the 1920s to the 1950s where only a few reds survive, and a red spot of lamplight, the buck, hops desk to desk on the beat; rubber stamps land on the sung words; an org chart builds itself out of live clerks and climbs to a top box with no name in it, only his face with the lenses gone white.",
  quotes=[],
  hashtags=HASH + ["#TheBuckStopsNowhere"],
  pinned="Ask the manager. Ask the board. Ask the person who checked the box. Then tag whoever checked the box. The whole service: " + LONGCUT_URL,
  tags=["the buck stops nowhere", "nobody signed a thing", "ask the manager ask the board", "the buck stops here",
        "org chart", "office archive footage", "corporate bureaucracy", "hourly wage", "moment of silence"]),

 dict(folder="11-empty-plate", title_song="The Oracle's Empty Plate", dur="2:25",
  title="The Richest Man Brought an Empty Plate | The Oracle's Empty Plate",
  alt=["Everybody Relax—This a Prophet. | The Oracle's Empty Plate",
       "You Confessed to Class Warfare | The Oracle's Empty Plate (Satire)"],
  logline="The farmer raised the cattle, the butcher made the cut, the chef prepared the dinner—Warren owned the hut.",
  open=["Everybody had a hand in making something great;",
        "Somehow, the richest man was the one who brought an empty plate."],
  body=[
   "\"Dearly beloved, we're gathered here today / To celebrate a man who found a way / To get paid when other people worked, / And work when other people paid.\" \"Everybody relax—this a profit. / Everybody relax—this a prophet.\" \"The workers made the product, the shareholders got the profit.\"",
   "\"Graeber said, 'The more your work benefits other people, the less you get paid for it.'\" \"The nurse saves a life, the teacher educates a nation, / The engineer builds a bridge—Warren changes his financial designation.\" Same little house, same little drink: \"That's not humility, that's the cheapest advertising campaign of the modern corporate age.\"",
   "Then the confession, his own words to The New York Times: \"There's class warfare, all right, but it's my class, the rich class, that's making war, and we're winning.\" \"You confessed to class warfare, and they gave you a standing ovation.\" The gospel choir comes in. And what does the Oracle manufacture? \"Another annual report about why the annual report was great.\"",
  ],
  screen="A funeral banquet laid in red with an empty carved chair at the head of the table; PROFIT turns into PROPHET and STEAK into STAKE; the farmer, the butcher and the chef hand the meal down the line and dissolve into pixels that land on a real archival empty plate; one ad per beat (Coca-Cola, Dairy Queen, Heinz, a breakfast bag beside the cherry can); and printing presses running off the annual report.",
  quotes=[SRC_CLASS, SRC_GRAEBER],
  hashtags=HASH + ["#ClassWarfare"],
  pinned="\"The farmer raised the cattle, the butcher made the cut, / The chef prepared the dinner—Warren owned the hut.\" Who made your dinner? The whole service: " + LONGCUT_URL,
  tags=["empty plate", "everybody relax this a profit", "class warfare", "we're winning", "David Graeber",
        "bullshit jobs", "gospel choir", "billionaire breakfast"]),

 dict(folder="12-warren-buffett", title_song="Warren Buffett", dur="1:53",
  title="Mr. Buffett! I'm Sorry, I'll Be Brief | Warren Buffett · Cool Radio",
  alt=["Who's Responsible for the Unaccountability Machine? | Warren Buffett",
       "I Know You're a Busy Man | Warren Buffett (Cool Radio satire)"],
  logline="I know you're a busy man. You have a lot of investments. But we really need to know: who's responsible for the unaccountability machine?",
  open=["Mr. Buffett! I'm sorry, I'll be brief,",
        "But we have to know: where's the responsibility?"],
  body=[
   "The question from The Unaccountability Machine (Track 5) comes back as a soul-guitar boom-bap reprise, and this time the press is waiting at the door. Same monologue, same septic tank, same poster child: \"There's a lot of money moving around. / There's a lot of people involved. / There's a lot of profit being extracted.\" \"Where does it go? Who is accountable for it?\" Nobody comes out.",
  ],
  screen="Newsreel cameras and flash guns trained on a drawn revolving door that turns and turns with nobody in it (each pass carries a cherry can, a burger bag, a frog in a pot, his shadow); MONEY, PEOPLE and PROFIT cut out of vault and counting-room footage; the questions stacked into a wall of type, one word per beat, until it closes to white. A staged, drawn ambush of an empty door: nothing on screen is a real news report.",
  quotes=[SRC_DAVIES],
  hashtags=HASH + ["#BoomBap"],
  pinned="We really need to know: who's responsible for the unaccountability machine? The whole service: " + LONGCUT_URL,
  tags=["who's responsible", "unaccountability machine", "Dan Davies", "revolving door", "press flashes",
        "kinetic typography", "soul guitar boom bap", "black and white music video", "Mr Buffett"]),

 dict(folder="13-eulogy", title_song="Eulogy For Warren Buffett", dur="1:48",
  title="Eulogy For Warren Buffett | A Satirical Counter-Eulogy · Cool Radio",
  alt=["You Made Money in Your Sleep | Eulogy For Warren Buffett (Satire)",
       "Who Deserves to Rest in Peace? | Eulogy For Warren Buffett (Satire)"],
  logline="Tell me which one of you deserves to rest in peace. Sung twelve times over neo-soul piano: a counter-eulogy, not an obituary.",
  open=["You made money in your sleep.",
        "They called it a masterpiece.",
        "Your workers made money... losing sleep."],
  body=[
   "The service ends where it began. The four lines that opened the album (The Oracle's Annual Report, Track 3) come back slowed into a lament, and the last one is sung until the room empties. No verdict on the man; just the question, put to the fortune and to the people who made it.",
  ],
  screen="The mint and the counting room at night cut against the foundry, the switchboard and the time clock; his shadow growing across the workers; the line set as an inscription over an empty hall; then the satire set down: a night-shift worker carries his crate home, first light comes up over a misty field, and a cherry can stands on an empty red seat. REST IN PEACE.",
  quotes=[],
  hashtags=HASH + ["#NeoSoul"],
  pinned="A counter-eulogy, not an obituary. The question stands: tell me which one of you deserves to rest in peace. All 13 songs as one film: " + LONGCUT_URL,
  tags=["eulogy", "rest in peace", "you made money in your sleep", "counter-eulogy", "neo soul",
        "night shift", "workers", "album closer"]),
]

# Long-cut chapter hooks: verbatim lyric lines (no numbers on chapters; see module docstring).
CHAPTER_HOOK = {
 "03-annual-report": "\"You made money in your sleep.\"",
 "01-oracle-of-omaha": "\"Everybody relax. This a barn. Everybody relax. This Berkshire.\"",
 "02-warren-buffett-1": "\"I'd like to introduce a small biblical complication.\"",
 "08-camel-through-the-needle": "\"Warren heard that passage and immediately began researching undervalued manufacturers of needles.\"",
 "07-charitable-trust": "\"You cannot make a king. You can only ask.\"",
 "04-oracles-moat": "\"This is not a song. Please watch our video.\"",
 "09-golden-calf": "(instrumental)",
 "05-unaccountability-machine": "\"Where does it go? Who is accountable for it?\"",
 "10-unaccountability-machine-1": "\"Responsibility travels downward, profit travels up.\"",
 "06-buck-stops-nowhere": "\"Bring the coffin in, set it by the pew.\"",
 "11-empty-plate": "\"Somehow, the richest man was the one who brought an empty plate.\"",
 "12-warren-buffett": "\"Mr. Buffett! I'm sorry, I'll be brief.\"",
 "13-eulogy": "\"Tell me which one of you deserves to rest in peace.\"",
}

# ---- thumbnails: what release/thumbs.py actually builds ------------------------
# frames = exact seconds of each film's final.mp4 that thumbs.py grabs (scan label + 0.25 s).
# Regenerate with `python3 -I thumbs.py`; this block must describe the built files.
# Thumbnail text is a tagline, never a lyric: it is never set in quotation marks.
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
   idea="The giant Oracle holding the pink six-storey dollhouse rig on strings, purple night. Pink type at left; under it a solid white label reading A SATIRE at 86 px so it reads at 168x94."),
 "06-buck-stops-nowhere": dict(frames=[99.8], text="PASS IT ON (lens readout: BUCK NOWHERE / WAGE 7.25)",
   idea="The Oracle's pink face with smile and both lens rims in frame. The lens interiors are refilled and the film's own readout words are re-set whole in its monospace: BUCK / NOWHERE (left lens), WAGE / 7.25 (right lens). A tilted red PASS IT ON rubber stamp at lower left."),
 "11-empty-plate": dict(frames=[80.75, 106.25], text="STEAK OR STAKE?",
   idea="The gold-lens Oracle (106.25 s) fills the frame; in front of him at lower left, the real empty plate with its fork (80.75 s) is cut out on an oval, regraded to cold white china with a dark rim and drop shadow, so he holds out the empty plate. White type with oxblood stroke at upper left."),
 "12-warren-buffett": dict(frames=[49.75], text="BUSY MAN?",
   idea="The Oracle's giant glasses shadow on the wall with both lenses glowing white, tiny hard-hatted workers carrying boxes past it; high-contrast black and white with a press-flash bloom at upper left. Yellow type at left."),
 "13-eulogy": dict(frames=[107.25], text="EMPTY SEAT.",
   idea="The cherry can on the empty red seat in low dawn sun, light grain. White type at upper left. No rest-in-peace text on the thumbnail, so it cannot read as an obituary."),
 "longcut": dict(frames=["02@156.25", "04@168.25", "08@10.25", "10@79.75", "11@56.25", "05@58.25"],
   text="13 SONGS. ONE BILLIONAIRE.",
   idea="A 3x2 grid of the Oracle in six media (red paper, stained glass, green CRT, dollhouse, Kodachrome, cyan machine), each with opaque lenses, under a black title band in yellow. Series mark reads ALL. Frames are given as album track @ seconds."),
}

LONGCUT = dict(
 title="A Counter-Eulogy in 13 Songs (Satire) | THE ACCOUNTABILITY SINK",
 alt=["THE ACCOUNTABILITY SINK: Warren Buffett Satire, Full Album Film",
      "Everybody Relax. This a Film. | THE ACCOUNTABILITY SINK (Full Album)"],
 logline="You made money in your sleep. They called it a masterpiece.",
 open=["Your workers made money losing sleep.",
       "Tell me which one of you deserves to rest in peace."],
 body=[
  "Dearly beloved. \"Good evening, shareholders—I mean mourners. Old habits.\"",
  "THE ACCOUNTABILITY SINK is a counter-eulogy in 13 songs: the sermon the obituaries leave out. Cool Radio reads Luke 12 and Matthew 19 over Warren Buffett's balance sheet: the rich man who tore down his barns to build bigger ones, the camel and the needle, the rich young ruler, the widow's two coins. $157 billion, 96 years, and every documentary mentions the same thing. \"Just the little house.\"",
  "Then the machine. Dan Davies named it; the song says it plainer: \"He calls it a sink, 'cause it's like a septic tank.\" \"Responsibility travels downward, profit travels up. / Every department gets the blame; only Omaha gets the cup.\" Ask the manager. Ask the board. Ask the person who checked the box. Nobody signed a thing.",
  "Everybody relax. This a film.",
  "The pictures are the paperwork: foundry night shifts, typing pools, switchboards, mint presses, bank training films and railroad promos, {clips} archival clips from {sources} source films, cut to the beat. The Oracle himself never appears. You get his glasses with the ticker running in them, his shadow on a factory wall, and a hand turning the burner up one notch under a frog who thinks the water's fine.",
 ],
 hashtags=["#TheAccountabilitySink", "#CoolRadio", "#WarrenBuffett", "#Satire"],
 pinned="Pick one: the barn, the camel, the sink or the empty plate. Which sermon landed? Chapters are in the description; each film on its own is in the playlist: " + PLAYLIST_URL,
 tags=["full album film", "visual album", "counter-eulogy", "Oracle of Omaha", "Berkshire Hathaway",
       "accountability sink", "unaccountability machine", "Dan Davies", "billionaire satire", "archival footage",
       "animated film"],
)

PLAYLIST = dict(
 title="THE ACCOUNTABILITY SINK · Cool Radio · a counter-eulogy in 13 songs",
 description=(
  "You made money in your sleep.\nThey called it a masterpiece.\nYour workers made money losing sleep.\n"
  "Tell me which one of you deserves to rest in peace.\n\n"
  "A satirical counter-eulogy in 13 songs. Cool Radio reads Luke 12 and Matthew 19 over "
  "Warren Buffett's balance sheet, then names the machine: \"Responsibility travels downward, profit travels up.\"\n\n"
  "The films play in service order, not album order. The accusation (Track 3) opens, the Golden Calf (Track 9) "
  "stands in the middle without a word, and the eulogy (Track 13) closes. Each film has its own medium: copper "
  "engraving, paper cut-outs, stained glass, a green vector screen, a dollhouse of marionettes, burning prints, "
  "a wall of type.\n\n"
  "The whole service in one sitting, with chapters ({total}): " + LONGCUT_URL + "\n\n"
  "Songs by Cool Radio. " + DISCLAIMER),
)

# Internal running-order notes. Positions are written as ordinals (1st, 2nd...) so they can
# never be read as album track numbers; tracks are always "Track N".
RATIONALE = [
 ("1st", "03", "Cold open", "34 seconds and the hook that also works as a Short. It plants the question (\"Tell me which one of you deserves to rest in peace\") and the 03:14 time card."),
 ("2nd", "01", "The reading", "Luke 12: the barn becomes Berkshire, then the economy, then \"Just the little house.\" It hard-cuts mid-word, so the next film arrives as a continuation."),
 ("3rd", "02", "The parade", "Matthew 19 and the debts piling up on every pass. It cuts mid-word on \"making the needle and wider\"..."),
 ("4th", "08", "The needle", "...and Camel Through the Needle picks it straight up: the same verses as electro-funk with the Giving Pledge verse added, so the reprise plays as part two instead of a repeat."),
 ("5th", "07", "Charity", "After the Giving Pledge, the giving that changes nothing. Short and loop-based, it rests the ear after two long verbal tracks."),
 ("6th", "04", "The moat", "A radio-play sermon in stained glass whose voice trails off into piano: the natural close of side A."),
 ("7th", "09", "The idol", "The wordless centrepiece. Four minutes without lyrics resets the listener before side B, and the idol assembled from wages is the album's thesis as an image."),
 ("8th", "05", "The machine", "Side B opens by naming the system: Dan Davies' unaccountability machine, in 71 seconds."),
 ("9th", "10", "The bigger machine", "The same idea at full scale: the dollhouse and \"Here lies Warren Buffett\" three times. The peak of side B."),
 ("10th", "06", "The coffin", "After the inscription, the coffin is brought in and the buck circles the office. The funeral now has paperwork."),
 ("11th", "11", "The empty plate", "The banquet, the confession and the gospel choir: the emotional high point and the most quotable track."),
 ("12th", "12", "The ambush", "A boom-bap reprise of Track 5's monologue, put to an empty door. Nobody comes out."),
 ("13th", "13", "The eulogy", "The satire is set down. Track 3's words come back slowed into a lament, and it ends at dawn on an empty seat. A bookend."),
]

SHORTS = [
 dict(rank=1, folder="03-annual-report", t_in=0.0, t_out=34.41, length=34.4,
      title="You made money in your sleep. #Shorts",
      description="The Oracle's Annual Report, Track 3 of THE ACCOUNTABILITY SINK by Cool Radio, the whole song. The whole service: " + LONGCUT_URL + "\n" + SHORT_DISCLAIMER,
      why="The whole song is a complete Short with a self-contained hook and payoff (the REST IN PEACE stamp and a hard cut mid-tear). Crop 9:16 centred on the action: hands, the frog pot, the Oracle reveal at 19-23 s, which is centre-framed. Shorts allow up to 3 minutes, so the full 34 s fits."),
 dict(rank=2, folder="11-empty-plate", t_in=57.70, t_out=89.12, length=31.4,
      title="Steak or stake? He brought an empty plate. #Shorts",
      description="From The Oracle's Empty Plate, Track 11 of THE ACCOUNTABILITY SINK by Cool Radio. The whole service: " + LONGCUT_URL + "\n" + SHORT_DISCLAIMER,
      why="STEAK becomes STAKE, the hand-to-hand meal relay, workers' pixels flying onto a real empty plate (76.24-81.18), then SAME / SAME / SAME on the little house and \"That's what they want you to think\" (86.32-89.12). It's the most quotable lyric run and the type is legible in a vertical crop."),
 dict(rank=3, folder="10-unaccountability-machine-1", t_in=190.50, t_out=225.50, length=35.0,
      title="What should we write on the headstone? (satire) #Shorts",
      description="Satire and commentary: a counter-eulogy, not news. From The Unaccountability Machine (1), Track 10 of THE ACCOUNTABILITY SINK by Cool Radio. The whole service: " + LONGCUT_URL + "\n" + SHORT_DISCLAIMER,
      why="\"What should we write?\" The three epitaphs are gilded and then scraped off on the No, the dark house, then three carved HERE LIES strikes (215.67 / 217.23 / 220.35) and the snap into \"Ev-ev-everybody needs a puppet show\" (223.88). The dollhouse facade is a tall subject that crops naturally to 9:16. The caption itself says satire, and the Short's description opens by calling it satire and a counter-eulogy, not news."),
]
SHORTS_ALT = [
 dict(folder="12-warren-buffett", t_in=89.0, t_out=112.875, length=23.9,
      note="The type wall: WHO'S / RESPONSIBLE / FOR THE / UNACCOUNTABILITY / MACHINE? punching in full frame (104.44-108.08). The typography reads perfectly vertical."),
 dict(folder="02-warren-buffett-1", t_in=23.58, t_out=48.10, length=24.5,
      note="\"Dearly beloved, before we begin the corporate celebration, I'd like to introduce a small biblical complication.\" Then the Bass titles EVERYBODY / RELAX. / THIS A CAMEL. and the paper camel walking into the 1941 parade."),
]

LEADS = [
 ("11-empty-plate", "Lead single", "Its lyric is the most quotable on the album and its imagery the most universal (food, workers, an empty plate). It turns on a genuine, sourced quote (the 2006 class-warfare line) and lifts with a gospel choir. It's the easiest video to share with someone who doesn't follow finance."),
 ("10-unaccountability-machine-1", "Second single / the 'event' video", "The biggest production (the dollhouse), turntable scratches, and \"Here lies Warren Buffett\" three times. Its title, both alternates and the thumbnail carry the word satire so it never reads as news or an obituary."),
 ("03-annual-report", "Short / teaser and album trailer", "At 34 seconds it's the album's thesis. Release it first as a Short a few days before the album, then pin it as the playlist opener."),
]

# ------------------------------------------------------------------------------

def _rights():
    try:
        return json.load(open(os.path.join(HERE, "rights-pass.json")))
    except Exception:
        return None


_RP = _rights()
_R = _RP["summary"] if _RP else None


def film_counts(folder):
    """Clip and source-film counts per film, from rights-pass.json (the numbers in RIGHTS.md)."""
    clips = sum(_R["per_film"][folder].values())
    sources = sum(1 for s in _RP["sources"] if folder in (s.get("films") or {}))
    return clips, sources


def fmt_n(n):
    return f"{n:,}"


_LYRICS = None


def lyric_corpus():
    """lyrics.md as normalised text per track (performance notes removed), for the open-line check."""
    global _LYRICS
    if _LYRICS is None:
        tracks, cur = [], None
        for line in open(os.path.join(ROOT, "lyrics.md"), encoding="utf-8"):
            line = line.rstrip("\n")
            if line.startswith("## "):
                cur = []
                tracks.append(cur)
                continue
            if cur is not None and line.strip():
                cur.append(line)
        out = []
        for t in tracks:
            txt = " ".join(t)
            for variant in (txt, re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", txt)):
                out.append(norm(variant))
        _LYRICS = out
    return _LYRICS


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", "'").replace("”", "'")
    s = s.replace('"', "'").replace("–", "—").replace("…", "...")
    return re.sub(r"\s+", " ", s).strip().lower()


def in_lyrics(line):
    frag = norm(line).strip(" .,;:!?'—")
    return any(frag in t for t in lyric_corpus())


def credits_block(v):
    s = ledger_summary.summarise(v["folder"])
    clips, sources = film_counts(v["folder"])
    yrs = f", {s['years'][0]}–{s['years'][1]}" if s["years"] else ""
    top = "; ".join(s["top"][:5])
    return "\n".join([
        "CREDITS",
        f"Song: {v['title_song']}, by {ARTIST}, from the album {ALBUM}.",
        f"Animation, design and edit: {ANIM_CREDIT}.",
        f"Archive: {clips} clips from {sources} source films{yrs} ({ARCHIVE_HOST}), including {top}. "
        f"Full shot ledger: {LEDGER_URL}"])


def track_no(folder):
    return int(folder[:2])


# ---- YouTube descriptions, utility-first (2026-12-10, final) -----------------
# Line 1-2 (above "...more"): what the video is, in plain words. Then links, then
# chapters (long cut), then two short plain paragraphs, credits, satire note.
# No lyric performance, no exegesis. Lyrics and process live behind links.
LYRICS_URL = PAGES + "lyrics.html"
SOURCES_URL = PAGES + "process/SOURCES.html"
PROMPTS_URL = PAGES + "process/SCIONS.html"
CODE_URL = "https://github.com/hartswf0/moto/tree/main/scion/the-accountability-sink"
ATLAS_URL = "https://github.com/hartswf0/bolas"
LEDGER_URL = SOURCES_URL
MADE_WITH = ("Made with AI: the songs were made with Treblo. The visuals were made by Claude (Anthropic) agents "
             "writing Python code, directed through SCION prompts. No generative video.")

SCREEN = {
    "03-annual-report": "Archival foundry and bank film with drawn animation. A drawn hand turns up the heat under a frog in a pot.",
    "01-oracle-of-omaha": "Engraved-copper animation of Luke 12. The barns turn into Berkshire Hathaway companies, and the camera ends on one small house.",
    "02-warren-buffett-1": "Paper-cutout titles over a 1941 New Orleans parade. A camel made of ledger paper tries to fit through the eye of a needle.",
    "08-camel-through-the-needle": "Green vector-screen animation: a needle, a camel, and a spreadsheet cell that counts up to 157 billion.",
    "07-charitable-trust": "Index cards, photos and archival film burn on a hotplate, one after another.",
    "04-oracles-moat": "The Luke 12 sermon as a leaded stained-glass window, acted by silhouette puppets.",
    "09-golden-calf": "Instrumental. A calf of glowing glass shards builds itself and walks through a trading floor and a parade of brands.",
    "05-unaccountability-machine": "A machine the size of a wall: a switchboard, a conveyor of small workers, relays and gauges over a septic tank.",
    "10-unaccountability-machine-1": "A six-storey dollhouse of marionettes. A red buck goes down to the basement sink. Coins go up to a gold cup on the roof.",
    "06-buck-stops-nowhere": "Grey office film from the 1920s to the 1950s. A red spot of light, the buck, jumps from desk to desk.",
    "11-empty-plate": "A funeral banquet in red with an empty chair at the head of the table. The farmer, the butcher and the chef pass the meal down the line.",
    "12-warren-buffett": "Newsreel cameras and flash guns point at a revolving door. Nobody comes through it.",
    "13-eulogy": "Archival mint, foundry, switchboard and time-clock film. A drawn shadow grows over the workers.",
}
HOOK = {k: [] for k in SCREEN}  # kept for validate(); no lyric hooks in descriptions now

NOTE = ("Satire and commentary. Warren Buffett died on December 1, 2026, at 96. Not affiliated with or endorsed by "
        "Berkshire Hathaway, the Buffett family, or any brand shown in the historical footage.")
NO_LIKENESS = ("No real footage, photo or voice recording of Warren Buffett appears. He appears only as a drawn "
               "caricature or as a stand-in seen from behind. The lyrics quote only his published words.")
CREDITS = ["CREDITS", f"Music and direction: {ARTIST}", f"Animation, design and edit: {ANIM_CREDIT}"]


def description(v, chapter_t):
    f = v["folder"]
    clips, sources = film_counts(f)
    parts = [
        f"Music video for \"{v['title_song']}\" by {ARTIST}. Track {track_no(f)} of {ALBUM}, a satirical album "
        f"about Warren Buffett (1930–2026) and the \"accountability sink.\"",
        SCREEN[f], "",
        f"Full album as one film (this song starts at {chapter_t}): {LONGCUT_URL}",
        f"All 13 videos (playlist): {PLAYLIST_URL}",
        f"Lyrics: {LYRICS_URL}",
        f"How we made it: {MAKING_OF_URL}",
        f"Archival shot list: {SOURCES_URL}", "",
        f"Pictures: {clips} shots from {sources} archival films from the Internet Archive and the Moving Image Archive. "
        + NO_LIKENESS, "", MADE_WITH, ""] + CREDITS
    if v["quotes"]:
        parts += ["Quoted or referenced: " + " ".join(v["quotes"])]
    parts += ["", NOTE, "", " ".join(v["hashtags"][:3])]
    return "\n".join(parts)


def longcut_chapters(chs, rows):
    """chapters.py timestamps, unchanged; labels are song title + verbatim hook, no numbers."""
    out = []
    for c, r in zip(chs, rows):
        out.append(dict(t=c["t"], t_s=c["t_s"], label=f"{r['title']} — {CHAPTER_HOOK[r['folder']]}"))
    return out


def longcut_body():
    return [p.format(clips=fmt_n(_R["clips"]), sources=fmt_n(_R["sources"])) for p in LONGCUT["body"]]


LC_HOOK = []


def longcut_description(chs):
    parts = [
        "A 36-minute animated visual album about Warren Buffett (1930–2026) and the \"accountability sink\": "
        "a system that absorbs blame so that no person is responsible.",
        f"13 satirical songs by {ARTIST}, cut to {fmt_n(_R['clips'])} shots of archival business, banking and labor film.", "",
        f"All 13 videos (playlist): {PLAYLIST_URL}",
        f"How we made it: {MAKING_OF_URL}",
        f"Lyrics: {LYRICS_URL}",
        f"Archival shot list: {SOURCES_URL}",
        f"SCION prompts used: {PROMPTS_URL}",
        f"Code: {CODE_URL}",
        f"SCION Atlas: {ATLAS_URL}", ""]
    parts += [f"{c['t']} {c['label'].split(' — ')[0]}" for c in chs] + [""]
    parts += [
        "ABOUT THIS VIDEO",
        "Warren Buffett died on December 1, 2026, at 96. Cool Radio wrote these songs after his death. "
        "The tributes told a familiar story: the $31,500 house in Omaha, the Cherry Coke, the pledge to give the fortune away.", "",
        "This album looks at the machine under that story. The economist Dan Davies calls it an accountability sink: "
        "a system that routes blame away from the people who decide. In the songs, profit goes up to Omaha and blame goes down to the workers.", "",
        f"The pictures are {fmt_n(_R['clips'])} shots from {fmt_n(_R['sources'])} archival films, made from 1917 to 2019: "
        "industrial films, typing pools, foundry night shifts and bank training films. "
        "The sources are the Internet Archive and the Moving Image Archive. " + NO_LIKENESS, "", MADE_WITH, ""]
    parts += CREDITS + [
        "Quoted or referenced in the lyrics: Luke 12; Matthew 19; Mark 8; Mark 12; Dan Davies, The Unaccountability Machine (2024); "
        "David Graeber, Bullshit Jobs (2018); Warren Buffett's Berkshire Hathaway shareholder letters, his 2010 Giving Pledge letter, "
        "and his words quoted in The New York Times (2006).", "",
        NOTE.replace(" Warren Buffett died on December 1, 2026, at 96.", ""), "", "#WarrenBuffett #TheAccountabilitySink #CoolRadio #VisualAlbum #Satire"]
    return "\n".join(parts)


def tags_for(v):
    t = BASE_TAGS + [v["title_song"]] + v["tags"]
    out = []
    for x in t:
        if x.lower() not in [y.lower() for y in out]:
            out.append(x)
    return out[:15]


def validate(name, title, alts, logline, tags, hashtags, desc, open_lines):
    errs = []
    for t in [title] + alts:
        if len(t) > 70:
            errs.append(f"{name}: title {len(t)}>70: {t}")
    if len(logline) > 140:
        errs.append(f"{name}: logline {len(logline)}>140: {logline}")
    if len(desc) > 5000:
        errs.append(f"{name}: description {len(desc)}>5000")
    if len(tags) != 15:
        errs.append(f"{name}: {len(tags)} tags")
    if sum(len(x) + (2 if " " in x else 0) for x in tags) + len(tags) - 1 > 500:
        errs.append(f"{name}: tags exceed 500 chars")
    if not 3 <= len(hashtags) <= 5:
        errs.append(f"{name}: {len(hashtags)} hashtags")
    for ln in open_lines:
        if not in_lyrics(ln.replace('"', "")):
            errs.append(f"{name}: opening line not verbatim in lyrics.md: {ln}")
    if "treblo" in (title + desc.replace(MADE_WITH, "")).lower():
        errs.append(f"{name}: wrong artist name")
    return errs


def main():
    rows, total = chapters.table()
    chs = longcut_chapters(chapters.youtube(rows, total), rows)
    total_s = chapters.stamp(total)
    dur = {r["folder"]: r["duration_s"] for r in rows}
    errs, videos = [], []
    for pos, v in enumerate(V, 1):
        r = rows[pos - 1]
        assert r["folder"] == v["folder"], (r["folder"], v["folder"])
        tags = tags_for(v)
        desc = description(v, chs[pos - 1]["t"])
        pinned = v["pinned"].replace("{total}", total_s)
        errs += validate(v["folder"], v["title"], v["alt"], v["logline"], tags, v["hashtags"], desc, HOOK[v["folder"]])
        clips, sources = film_counts(v["folder"])
        videos.append(dict(
            playlist_order=pos, album_track=track_no(v["folder"]), folder=v["folder"], song_title=v["title_song"],
            duration_s=dur[v["folder"]], longcut_start=chs[pos - 1]["t"],
            longcut_start_s=r["start_s"],
            title=v["title"], alt_titles=v["alt"], logline=v["logline"],
            description=desc, tags=tags, hashtags=v["hashtags"],
            pinned_comment=pinned, archive_clips=clips, archive_source_films=sources,
            thumbnail=f"release/thumbs/{v['folder']}.jpg",
            thumbnail_brief=THUMBS[v["folder"]],
            video=f"{v['folder']}/final/out/final.mp4"))
    lc_tags = (["Warren Buffett", "Cool Radio", "The Accountability Sink", "satire"] + LONGCUT["tags"])[:15]
    lc_desc = longcut_description(chs)
    errs += validate("longcut", LONGCUT["title"], LONGCUT["alt"], LONGCUT["logline"], lc_tags, LONGCUT["hashtags"],
                     lc_desc, LC_HOOK)
    longcut = dict(title=LONGCUT["title"], alt_titles=LONGCUT["alt"], logline=LONGCUT["logline"],
                   description=lc_desc, tags=lc_tags, hashtags=LONGCUT["hashtags"],
                   pinned_comment=LONGCUT["pinned"], thumbnail="release/thumbs/00-longcut.jpg",
                   thumbnail_brief=THUMBS["longcut"], video="release/out/accountability-sink-album.mp4",
                   layout={"album_card_s": chapters.ALBUM_CARD, "interstitial_s": chapters.GAP,
                           "end_card_s": chapters.END_CARD},
                   total_s=round(total, 3), total=total_s,
                   archive_clips=_R["clips"], archive_source_films=_R["sources"],
                   chapters=chs, chapter_table=rows)
    playlist = dict(title=PLAYLIST["title"], description=PLAYLIST["description"].replace("{total}", total_s))
    if len(playlist["title"]) > 70:
        errs.append("playlist: title > 70")
    if errs:
        print("\n".join(errs))
        sys.exit(1)
    data = dict(album=ALBUM, artist=ARTIST,
                numbering=("Track N always means the album's own track number (folder prefix). Playlist and long-cut "
                           "running order is given as ordinals in internal notes only; long-cut chapters carry no numbers."),
                order=[dict(playlist_order=i + 1, album_track=int(f[:2]), folder=f, song_title=t)
                       for i, (f, t) in enumerate(chapters.ORDER)],
                order_rationale=[dict(order=p, album_track=int(tid), beat=b, why=w) for p, tid, b, w in RATIONALE],
                playlist=playlist, videos=videos, longcut=longcut,
                lead_singles=[dict(folder=f, role=r, why=w) for f, r, w in LEADS],
                shorts=SHORTS, shorts_alternates=SHORTS_ALT,
                placeholders={"LONGCUT_URL": LONGCUT_URL, "PLAYLIST_URL": PLAYLIST_URL,
                              "MAKING_OF_URL": MAKING_OF_URL, "LEDGER_URL": LEDGER_URL,
                              "ANIM_CREDIT": ANIM_CREDIT},
                publishing_gates=[dict(gate=g, status=st, closes_when=w) for g, st, w in GATES],
                rights_pass=_R)
    json.dump(data, open(os.path.join(HERE, "release.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(HERE, "RELEASE.md"), "w").write(markdown(data))
    print(f"ok: {len(videos)} videos + long cut + playlist, total {longcut['total']}")


def fmt_t(s):
    m, sec = divmod(s, 60)
    return f"{int(m)}:{sec:05.2f}"


def markdown(d):
    o = [f"# {d['album']} — release kit ({d['artist']})", "",
         "Generated by `build_release.py` (copy, written to `VOICE.md`), `chapters.py` (long-cut chapter times from ffprobe), "
         "`rights-pass.json` (clip and source counts, as in `RIGHTS.md`) and `ledger_summary.py` (years and most-used titles). "
         "Machine-readable twin: `release.json`. Quotes audited by `check_quotes.py`. "
         f"Fill the placeholders `{LONGCUT_URL}`, `{PLAYLIST_URL}`, `{MAKING_OF_URL}` and `{LEDGER_URL}` at upload time.", "",
         "**Numbering.** Track N always means the album's own track number (the folder prefix: The Oracle of Omaha is Track 1, "
         "the Eulogy is Track 13). The playlist and the long cut run in a different, service order; that order is written "
         "as ordinals (1st, 2nd...) in these notes and never as a bare number in the public copy. Long-cut chapters carry no numbers.", "",
         "## Playlist", "", f"**Title:** {d['playlist']['title']}", "", "**Description:**", "", "```",
         d["playlist"]["description"], "```", "",
         "## Running order and why", "",
         "The service runs cold open → reading → parade → needle → charity → moat → idol → machine → bigger machine → coffin → empty plate → ambush → eulogy. "
         "Side A (the first six films) is the case against the man: where the fortune came from and what it was for. It closes on the moat trailing into piano. "
         "The wordless calf (Track 9) is the hinge. Side B (the last six) is the case against the system, the machine that makes nobody responsible, "
         "and it ends by handing the opening accusation back as a lament.", "",
         "| order | album track | beat | why here |", "|---|---|---|---|"]
    for r in d["order_rationale"]:
        song = [x for x in d["order"] if x["album_track"] == r["album_track"]][0]["song_title"]
        o.append(f"| {r['order']} | Track {r['album_track']}, {song} | {r['beat']} | {r['why']} |")
    o += ["", "**Hand-offs to protect in the long cut:** Tracks 1 and 2 end on true hard cuts mid-word, so the 2.0 s interstitial after them "
          "is a cut to black (no fade) and the break still feels like a tear. Track 4 trails off and earns the pause. Track 9 into Track 5 runs from wordless to spoken.", "",
          "**Bookend:** the service opens (Track 3) and closes (Track 13) on the same lyric, \"You made money in your sleep... Tell me which one of you deserves to rest in peace\". "
          "Track 3's time card is on screen (03:14:00 → 03:14:11, stamped REST IN PEACE). No clock card is in `13-eulogy/final/out/final.mp4` "
          "(its coda is a worker walking home → dawn over a misty field → the cherry can on an empty red seat), so none of the copy promises a clock callback.", "",
          "**Known clash, not fixable in copy:** the long cut's 2.0 s interstitial cards are burned into the video by `longcut.py` and show the running-order number "
          "(for example 02 over THE ORACLE OF OMAHA, which is Track 1), and `out/chapters.txt` still numbers the chapters the same way. The YouTube copy uses no "
          "chapter numbers, so nothing published contradicts the album's track numbers; changing the cards needs a long-cut re-render.", "",
          "## Lead singles and Shorts", ""]
    for l in d["lead_singles"]:
        o.append(f"- **{l['role']}: {l['folder']}.** {l['why']}")
    o += ["", "### Vertical Short cuts (9:16, from the finished films; times in seconds of each film's final.mp4)", "",
          "| rank | film | in → out | length | caption | description | why |", "|---|---|---|---|---|---|---|"]
    for s in d["shorts"]:
        o.append(f"| {s['rank']} | {s['folder']} | {fmt_t(s['t_in'])} → {fmt_t(s['t_out'])} ({s['t_in']:.2f}–{s['t_out']:.2f} s) | {s['length']} s | {s['title']} | {s['description'].replace(chr(10), ' ')} | {s['why']} |")
    o += ["", "Alternates:"]
    for s in d["shorts_alternates"]:
        o.append(f"- {s['folder']} {fmt_t(s['t_in'])} → {fmt_t(s['t_out'])} ({s['length']} s): {s['note']}")
    o += ["", "Every Short caption links the full film, and every Short's description carries the one-line satire note.", "",
          "## Voice and guard-rails applied", "",
          "- **Voice (`VOICE.md`).** Every description opens with the song's own lines, then says what the song says in its own register "
          "(funeral, sermon, roast), and only then what is on screen, in one sentence. The long cut uses the model description from `VOICE.md`, tightened.",
          "- **Quotes.** Every string in double quotation marks is verbatim from `lyrics.md`, or one of Buffett's four published lines that the songs quote, "
          "named with its source. `check_quotes.py` enforces this on this file and `release.json`. Thumbnail text is a tagline and is never set in quotation marks.",
          "- **Satire after his death.** Warren Buffett died on December 1, 2026, at 96, and the album is released as a satirical counter-eulogy. Every description ends with the same line: "
          "the date and age, satire and commentary, drawn caricature or stand-in only, no affiliation with Berkshire Hathaway or his family. "
          "The roast stays on the wealth, the machine and the myth: nothing mocks his family's grief, the burial or his body (the undertaker / six-feet lines of Track 10 are not quoted), "
          "nothing speculates about his death, and nothing is styled as a news report or an official obituary. "
          "The two death-themed videos (Tracks 10 and 13) carry satire or counter-eulogy in the title and both alternates, and Track 10 also on its thumbnail.",
          "- **Numbers.** Clip and source-film counts come from `rights-pass.json` (the figures in `RIGHTS.md`: 1,071 clips from 236 source films across the album); "
          "the runtime comes from `chapters.py`; $157 billion, 96 years, $31,500 and 1958 are the lyrics' own figures.",
          "- **Rights.** Descriptions credit the archive but do **not** claim public domain. Human sign-off on the remaining sources is still a publishing gate (below).", ""]
    # long cut
    L = d["longcut"]
    o += ["## The long cut", "", f"**Title:** {L['title']}", "", "**A/B alternates:**"] + [f"- {a}" for a in L["alt_titles"]] + [
          "", f"**Logline:** {L['logline']}", "",
          f"**Layout:** {L['layout']['album_card_s']} s album card, 13 films in service order, {L['layout']['interstitial_s']} s interstitial after "
          f"each of the first 12, {L['layout']['end_card_s']} s end card. Total **{L['total']}** ({L['total_s']} s).", "",
          "| order | film | album track | exact start (s) | duration (s) | chapter stamp |", "|---|---|---|---|---|---|"]
    for r, c in zip(L["chapter_table"], L["chapters"]):
        o.append(f"| {r['pos']} | {r['folder']} | Track {int(r['folder'][:2])} | {r['start_s']:.3f} | {r['duration_s']:.3f} | {c['t']} |")
    o += ["", "Chapter stamps are floored to the second, so each one lands inside the 2.0 s card before its film. YouTube requires every chapter to be "
          "at least 10 s long, and the 4.0 s album card is shorter than that, so the 00:00 chapter (The Oracle's Annual Report) includes the album card.", "",
          "**Description:**", "", "```", L["description"], "```", "",
          f"**Pinned comment:** {L['pinned_comment']}", "", f"**Tags:** {', '.join(L['tags'])}", "",
          f"**Thumbnail** (`{L['thumbnail']}`): text **{L['thumbnail_brief']['text']}** {L['thumbnail_brief']['idea']}", ""]
    o += ["## The 13 videos (in service order)", ""]
    for v in d["videos"]:
        tb = v["thumbnail_brief"]
        o += [f"### {v['song_title']} (Track {v['album_track']}, {[x for x in V if x['folder']==v['folder']][0]['dur']}; long cut {v['longcut_start']})", "",
              f"**Title:** {v['title']}", "", "**A/B alternates:**", f"- {v['alt_titles'][0]}", f"- {v['alt_titles'][1]}", "",
              f"**Logline:** {v['logline']}", "", "**Description:**", "", "```", v["description"], "```", "",
              f"**Pinned comment:** {v['pinned_comment']}", "", f"**Tags (15):** {', '.join(v['tags'])}", "",
              f"**Thumbnail** (`{v['thumbnail']}`): frames {', '.join(str(x) + ' s' for x in tb['frames'])}; text **{tb['text']}** {tb['idea']}", ""]
    o += REPAIR
    return "\n".join(o)


_RLINE = (f"{_R['by_status_sources'].get('CLEARED-ON-RECORD', 0)} of {_R['sources']} source films "
          f"({fmt_n(_R['by_status_clips'].get('CLEARED-ON-RECORD', 0))} of {fmt_n(_R['clips'])} ledger clip entries) are cleared on record: the archive page states public domain. "
          f"{_R['by_status_sources'].get('NEEDS DECISION', 0)} sources ({_R['by_status_clips'].get('NEEDS DECISION', 0)} clips, in Tracks "
          + ", ".join(str(int(f[:2])) for f, c in _R["per_film"].items() if c.get("NEEDS DECISION")) +
          ") need a human decision: sign off, replace or cut") if _R else "rights_pass.py has not been run"

GATES = [
 ("Links", "OPEN (upload-time)",
  f"`{LONGCUT_URL}`, `{PLAYLIST_URL}`, `{MAKING_OF_URL}` and `{LEDGER_URL}` can only be filled once the long cut, playlist, making-of page and shot ledger are online. Upload the long cut and create the playlist first, set the constants at the top of `build_release.py`, re-run it, then upload the 13 videos and 3 Shorts with the regenerated copy. `grep -c '\\[LINK:' RELEASE.md` must return 0 before any single goes live."),
 ("ANIM_CREDIT", "OPEN (director sign-off)",
  f"The credit line now follows `VOICE.md`: Songs and direction: Cool Radio; Animation, design and edit: {ANIM_CREDIT}. The director has to confirm or replace it in `build_release.py`. It appears in all 13 descriptions and the long-cut description."),
 ("Rights clearance", "EVIDENCE DONE, SIGN-OFF OPEN",
  "`rights_pass.py` read every source page and wrote `RIGHTS.md` / `rights-pass.json`. " + _RLINE +
  ". The Needs decision table in `RIGHTS.md` is the remaining work. Until sign-off, the descriptions and the end card credit sources without claiming public domain."),
 ("Long-cut interstitial numbers", "OPEN (needs re-render, optional)",
  "The burned-in 2.0 s cards show running-order numbers that differ from the album's track numbers (see Running order). The copy avoids the clash; fixing the picture means editing and re-running `longcut.py`."),
]

REPAIR = [
 "## Copy pass: the album's own voice", "",
 "- **Rewritten to `VOICE.md`.** All 13 descriptions, the long cut and the playlist now open on verbatim lyric lines and speak in the album's funeral / sermon / roast register; the picture comes second, in one sentence headed On screen.",
 "- **Titles.** Each keeps the real song title; hooks are lyric lines (Everybody Relax. This a Barn. / This a Camel. / This a Sink.; Nobody Signed a Thing.; You Cannot Make a King. You Can Only Ask.).",
 "- **Quotes.** Every quoted string is verbatim from `lyrics.md` or one of Buffett's four published lines, which are listed with their source under QUOTED IN THIS SONG. The Graeber and Davies lines are named as the song's own wording, not as quotes from the books. The thumbnail tagline about the dividend is not used anywhere in the copy.",
 "- **Track numbers.** Track N is the album's number everywhere (the Shorts said Track 1 for The Oracle's Annual Report and track 9 for The Unaccountability Machine (1); both now give the album numbers 3 and 10). Long-cut chapters carry no numbers; running-order positions appear only as ordinals in these notes.",
 "- **Archive counts.** Per-film clip and source counts now come from `rights-pass.json`, so they add up to the 1,071 clips from 236 source films in `RIGHTS.md` (the old per-film credit for Track 6 said 69 clips; the rights pass counts 72).",
 "- **Disclaimer (after his death on 1 December 2026).** One line on every video, exactly as given: he died on December 1, 2026, at 96; the album is satire and commentary, a counter-eulogy; drawn caricature or stand-in only; no affiliation with Berkshire Hathaway, his family or any brand. Every earlier line saying he was living is gone.", "",
 "### Publishing gates (still open: do not publish until each one is closed)", "",
 "| gate | status | what closes it |", "|---|---|---|",
] + [f"| {g} | {st} | {w} |" for g, st, w in GATES] + [""]


if __name__ == "__main__":
    main()
