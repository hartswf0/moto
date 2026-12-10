"""Repair pass over motifs.json (run after motif_build.py, before motif_md.py).

Everything here was decided from the 1-fps dense sheets (tools/motif_dense.py + motif_densesheet.py -> library/dense/),
where every frame of every archive shot (t = 0, 1, 2 ... and the last frame) was viewed:
  * tightened in/out windows (junk next to the window, transitions, black lead-ins, title cards)
  * tag fixes that the regex root-fix in motif_build.py does not cover
  * replacement clips (boil / pot / burner, typing, till, owner's hands, casino)
  * tier (hero / support / filler), ranked hero list per motif, the clock POV set
  * upscale rule for every sub-HD clip, crop notes, effective-picture notes
  * archive.org master: auto title matches confirmed or rejected by metadata for every hero
  * checked_fps / content_check per clip
Then rebuilds frames/motif-<id8>.jpg (frame inside the window) and the sheet-motif-*.jpg contact sheets.
"""
import json, os, subprocess
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
D = json.load(open(f"{LIB}/motifs.json")); C = json.load(open(f"{M}/cands.json")); I = json.load(open(f"{M}/info.json"))
IA = json.load(open(f"{M}/ia.json"))

# ---- 1. windows, clip-relative seconds (from the dense sheets) -------------------------------------------------
WIN = {"9bea6dfc": (3.0, 6.3), "6cd35226": (27.8, 34.6), "7daac9f1": (14.0, 21.8), "c1f29936": (6.0, 12.4), "dcc4c008": (16.8, 26.5),
       "8df5ae9c": (38.0, 44.5), "1233686b": (0, 6.6), "f79b2427": (3.0, 10.0), "0cf0522b": (0, 4.6), "e6c1a8f9": (3.0, 7.7),
       "adb003ec": (3.0, 7.0), "fd923380": (0, 4.2), "ec1e6596": (17.0, 24.8), "aebd6237": (0.8, 6.7), "66b8f04a": (36.0, 43.6),
       "f9d2bac5": (6.0, 10.8), "2f412504": (0, 4.8), "1ec7db9d": (0, 2.2), "62c9e76a": (1.0, 5.8), "a386875d": (0, 4.6),
       "0fa14077": (3.0, 11.8), "2293f718": (0.8, 9.0), "8ddf5af7": (0.8, 8.2), "6f805d1c": (0, 4.8), "72f7f4a3": (0, 5.4),
       "d66861a4": (2.2, 7.3), "ffb17d68": (17.2, 23.3), "f8d76247": (2.0, 5.6), "f0af8bfc": (0.8, 3.5), "b5bb1c4f": (0.8, 7.5),
       "dd81c890": (11.0, 15.8), "1c51bdd1": (0, 1.6), "2ee9766c": (0, 2.6), "9d08a759": (0.6, 2.2), "a2492656": (1.8, 3.2),
       "3f09a282": (0.8, 2.0), "3d5b1cc2": (5.0, 9.6), "f589b156": (5.0, 14.6), "807827ea": (11.0, 16.6), "ac2008e0": (27.0, 41.6),
       "7ab1892c": (6.0, 13.6), "211e6206": (0.8, 4.8), "5d528b30": (40.6, 48.6), "02f7f9cd": (7.0, 10.8), "95189fec": (4.0, 9.8),
       "fb6f9827": (2.0, 7.8), "dc97200f": (24.6, 32.6), "9c955f41": (22.8, 26.8), "b6055857": (4.0, 7.8), "02d26e78": (9.0, 11.8),
       "22d4cd06": (7.2, 14.6), "bd338f7c": (0, 1.6), "23d38b11": (0.6, 5.8), "8d9a9fc4": (10.4, 27.5), "bedd3205": (3.0, 8.4),
       "81b94314": (0, 4.8), "662b7668": (0.8, 10.6), "9b83b6c4": (18.0, 27.6), "7fc0a4be": (4.0, 7.1), "de8d3f8e": (0, 1.6),
       "5d3164d0": (0.8, 2.7), "b7e10d6b": (17.6, 23.8), "000f3579": (3.0, 9.8), "8d13b8fc": (0, 4.8), "b39e5189": (0, 3.4), "c7d6c14d": (0.5, 2.5)}
# second pass: 4-fps edge check of every trimmed window (tools/motif_edges.py -> out/motif/edges-*.jpg) caught dissolves/cuts
# that fall between the 1-fps samples; these override WIN.
EDGE = {"ffa9938b": (1.0, 5.9), "9bea6dfc": (3.0, 5.8), "6cd35226": (27.8, 34.3), "7daac9f1": (14.0, 21.0), "f9d2bac5": (6.0, 9.9),
        "1ec7db9d": (0, 2.05), "ec1e6596": (17.0, 23.9), "62c9e76a": (1.0, 5.4), "1233686b": (0, 6.2), "0cf0522b": (0, 4.2),
        "0fa14077": (3.0, 11.2), "6f805d1c": (0, 3.6), "e929bb69": (3.0, 4.9), "5e694973": (19.0, 25.3), "dd81c890": (11.0, 15.2),
        "a386875d": (0, 4.1), "72f7f4a3": (0, 4.9), "f0af8bfc": (0.8, 3.3), "95189fec": (4.0, 9.3), "fb6f9827": (2.0, 7.2),
        "02f7f9cd": (7.0, 10.2), "9c955f41": (23.4, 26.8), "ac2008e0": (27.0, 41.0), "c7d6c14d": (0.5, 2.35), "1c51bdd1": (0, 1.2),
        "9d08a759": (0.6, 2.05), "f589b156": (5.0, 13.9), "bd338f7c": (0, 0.8), "81b94314": (0, 4.3), "23d38b11": (0.6, 5.0),
        "000f3579": (3.0, 9.2), "eafdeced": (6.0, 13.6), "8d13b8fc": (0, 4.0), "de8d3f8e": (0, 1.0), "7fc0a4be": (4.4, 7.1)}
WIN.update(EDGE)
TAGDROP = {"91eea98b": ["faucet"], "35524093": ["water"], "c7d6c14d": ["line"],"0cf0522b": ["littlehouse"], "aedd06c8": ["railroad"], "21bb6da3": ["railroad"], "5dfeb307": ["switchboard"],
           "812ea34b": ["widow"]}
TAGADD = {"ac2008e0": ["timeclock"], "36efdb0c": []}
WHY = {
 "ac2008e0": "Kitchen wall clock in time-lapse, the hands racing through the hours (Foundation Foods): time running out, a clock with a point of view.",
 "c7d6c14d": "Factory wall clock at 9:00 (Two Pay Days): the start bell; pairs with the time-clock punch 5a8ed43b.",
 "adfad259": "Wall clock stopped askew after the 1964 quake, 720x480 (Alaskan Earthquake): the clock that stopped.",
 "f8d76247": "Blue title card 'END OF SHIFT SHUTDOWN' (window = the card only; miners follow at 8 s): diegetic clocking-out text.",
 "9c955f41": "Line-drawn cartoon little house (Man of Action, 1950s). Window = the house only. The film's top-hatted, caped, long-nosed villain (36-48 s) is EXCLUDED: stereotype-adjacent in a money context.",
 "de8d3f8e": "Hands scooping a heap of pennies (1.0 s only; after it a girl at a coin counter).",
 "02d26e78": "Ornate carved armchair in a rich man's hall (The Poor Little Rich Girl, 1917); 2.8 s before the guests crowd in.",
 "0cf0522b": "Flood wreckage, smashed house fronts and debris (Pittsburgh 1936).",
 "8d9a9fc4": "Camel caravan in silhouette on a dune at sunset: wide file (10.4-20.4 s) then the close pair (21-27.5 s) - the camel hero shot.",
 "81612e81": "Empty committee dais with nameplates and microphones, colour 640x480. CROP the left 18%: a staffer sits at the far left edge in every frame.",
 "bd338f7c": "Empty high-backed leather chair at a hearing dais, colour 640x480 (0.8 s only; then a wide room with two people - use as a freeze/hold or slow it).",
 "d66861a4": "Operators from behind at a switchboard, hands up to the jacks (window starts after a businessman-on-the-phone cut).",
 "2ee9766c": "Studio clock at 9:00 (Network Broadcasting); 2.6 s before an announcer cut.",
}
# ---- 2. replacement / new clips ----------------------------------------------------------------------------------
NEW = [  # id, motif, quality, (in,out) rel, tags, why
 ("36819db7-12f8-5f94-9870-b48adc995a46", "frog", 5, (0.0, 6.3), ["frog", "pot", "hands", "water"],
  "Glass percolator of water on a gas ring; a hand comes in and turns the burner knob up (colour, 640x480): the hand that turns up the heat."),
 ("7d284657-2673-54f5-b243-2e70fce95664", "frog", 4, (5.0, 14.2), ["frog", "pot", "water"],
  "Water in a steel pot just starting to stir and simmer, close from above: the heat nobody notices."),
 ("ffa9938b-7dc9-5914-803f-3f1bd438314a", "frog", 4, (1.0, 5.9), ["frog", "pot", "water"],
  "A huge cauldron at a rolling boil, steam pouring off (Fundo in Chile): the water at full heat."),
 ("6e3fa731-0043-5dfc-9088-96ea312a4fee", "frog", 4, (3.0, 8.1), ["frog", "pot", "water"],
  "Boiling surface seen from straight above, churning white: the boil as texture (good under titles or a glass overlay)."),
 ("0407058f-2ba4-5fce-87c3-422df1259347", "frog", 4, (33.2, 39.6), ["frog", "pot", "water"],
  "Glass pot bubbling on a gas burner, Kodachrome 640x480 (This is Coffee): bubbles climbing, colour boil."),
 ("2b7dc36c-a848-5e8e-8e18-b13f6be9e6ae", "frog", 3, (0.0, 6.11), ["frog", "pot", "water"],
  "Kettle over an open fire boiling over, steam (Kentucky Pioneers): the folk-tale boil."),
 ("5470d346-4c18-5987-9f5c-f2bcf017662e", "workers", 4, (0.0, 2.2), ["workers", "hands", "typing"],
  "Typist's fingers on the keys, close, 640x480 (Telephone and Telegraph): the typing insert (replaces the De Joodsche invalide shots)."),
 ("14e40f67-e5fa-51c9-806c-d9f6291851e9", "workers", 4, (0.0, 12.55), ["workers", "hands", "typing"],
  "Typist's hands at an office typewriter, steady rhythm (Basic Typing, 1944): long typing insert."),
 ("e929bb69-f91e-51a7-95c1-9a1ccf09058e", "workers", 4, (3.0, 4.9), ["workers", "hands", "coins"],
  "Hands punching the keys of a cash register / adding machine, colour (The Front Line): the till."),
 ("eb89b8cc-d672-5bc7-acdf-4f447f0766be", "coins", 4, (0.0, 12.5), ["coins", "hands"],
  "French-cuffed hands beside a tray of coins, folding a slip, then drumming on a polished desk (colour): the owner's hands - an Oracle-trace insert."),
 ("5d2e4488-4fe5-5ce9-91b2-28c354b971b1", "coins", 3, (0.0, 4.0), ["coins"],
  "Men in dinner jackets crowd a roulette table while the croupier rakes the chips (Uruguay): money moving across the baize."),
]
NEW_IA = {"36819db7": None, "0407058f": None,
          "7d284657": dict(item="Alchemis1940", file="Alchemis1940.mpeg", res="640x480"),
          "6e3fa731": dict(item="0429_Alchemist_in_Hollywood_The_00_00_52_00", file="0429_Alchemist_in_Hollywood_The_00_00_52_00.m4v", res="640x480"),
          "ffa9938b": dict(item="FundoinC1949", file="FundoinC1949.mpeg", res="640x480"),
          "2b7dc36c": dict(item="kentucky_pioneers", file="kentucky_pioneers.mpeg", res="640x480"),
          "14e40f67": dict(item="basic_typing_1", file="basic_typing_1.mpeg", res="640x480"),
          "eb89b8cc": dict(item="WhatsItt1955_2", file="WhatsItt1955_2.mpeg", res="640x480")}
# ---- 3. tiers ------------------------------------------------------------------------------------------------------
HERO = {  # ranked, 3-5 per motif
 "frog": ["36819db7", "3f52e211", "704b05e2", "7d284657", "ffa9938b"],
 "sink": ["7346d01a", "f9d2bac5", "aebd6237", "7b113361", "c0011d91"],
 "workers": ["d2ed8576", "5a8ed43b", "c2a64396", "97e9dfbc", "d1a53bd9"],
 "clock": ["5a8ed43b", "ac2008e0", "adfad259", "e0a74d4b", "f8d76247"],
 "littlehouse": ["2f6a257f", "dc97200f", "b28831bb", "211e6206", "1f05d828"],
 "empty-chair": ["408b1444", "bd338f7c", "81612e81", "1f856017", "b1c278e3"],
 "camel": ["8d9a9fc4", "7fc0a4be", "662b7668", "81b94314"],
 "coins": ["65cc3803", "ed6c2a94", "eb89b8cc", "69209186", "000f3579"],
}
CLOCK_POV = ["5a8ed43b", "f5f048cf", "e0a74d4b", "f8d76247", "d2ed8576", "adfad259", "c7d6c14d", "ac2008e0"]
SUPPORT = set("""b6ba55d2 35524093 812ea34b e7b5d9bf 1454135c 6e3fa731 0407058f f42927a9 6f46ff83
2f412504 f79b2427 ec1e6596 c3557b98 713208f9 4bc92290 85675fa1 aac9c303 d5b6b1dd c1f29936 e6c1a8f9 91eea98b fd923380 1ec7db9d 6058aaf6 53922555 1e5711ee
f8d76247 f5f048cf 67779397 0fa14077 e2da5e75 0dcb05f1 2293f718 693dc5be 18687afb dc312517 2ef1396a 6f805d1c 0bbbb4cc 15241122 0519fdee 98d1535d da47f103
061ce367 9263a986 5470d346 14e40f67 e929bb69 88b6baf2 08be750a
c7d6c14d
fb6f9827 3c4da12a 16746242 05442fa5 95189fec b316f121 dad881e8 7ab1892c f318ecae 87cbc3ca 5d528b30
22d4cd06 b6055857 5dfeb307
bedd3205 23d38b11 9b83b6c4 76435c36
8e515b19 6ac75835 fee07cd4 eafdeced 6a6f1d6a 8d13b8fc b7e10d6b 922c682c 5d2e4488""".split())
# ---- 4. archive.org masters for every hero: auto title match confirmed or rejected from item metadata ------------------
REFUSED = "one download attempt 2026-12-10: proxy refused the dnNNNNNN/iaNNNNNN.*.archive.org download node (HTTP 403)"
IAFIX = {
 "704b05e2": ("rejected", None, "auto match was 'Fitchburg WI Police and Fire Commission 5-19-21' (a 2021 council meeting); no archive.org copy of 'Fire' (1946) found"),
 "3f52e211": ("confirmed", dict(item="youtube-KWLMNn6RXb8", file="KWLMNn6RXb8.mp4", res="640x480"), "USFWS America's Wildest Places vol. 1, 'Caribbean Islands in Peril' (2x the MIA copy)"),
 "c0011d91": ("confirmed", dict(item="ShockTro1938", file="ShockTro1938.mpeg", res="640x480"), "Prelinger, same film (1938)"),
 "7b113361": ("confirmed", dict(item="0200_Care_of_the_Skin_E00107_19_00_45_23", file="0200_Care_of_the_Skin_E00107_19_00_45_23.m4v", res="640x480"), "same film; same 640x480 as the MIA copy, no gain"),
 "7346d01a": ("confirmed", dict(item="gov.fws.aws.2.8", file="gov.fws.aws.2.8.mpeg", res="640x480"), "FedFlix USFWS refuge tour, same title"),
 "aebd6237": ("confirmed", dict(item="WeldingO1942", file="WeldingO1942.mpeg", res="640x480"), "Prelinger, same film (1942)"),
 "f9d2bac5": ("rejected->rematched", dict(item="tmp_BoulderD_2", file="tmp_BoulderD_2.mpeg", res="640x480"), "auto match ccoro_000136 is a 1940 home movie (G. Manley Cole); rematched to the government 'Boulder Dam' film, title-only - confirm the penstock shot by eye"),
 "2f412504": ("rejected->rematched", dict(item="tmp_BoulderD_2", file="tmp_BoulderD_2.mpeg", res="640x480"), "as f9d2bac5"),
 "d2ed8576": ("confirmed", dict(item="19454looktolockheedforleadershipvwr", file="19454 Look To Lockheed For Leadership_vwr.mov", res="960x540"), "Periscope Film, same 1940s Lockheed film (3x the MIA copy)"),
 "d1a53bd9": ("confirmed", dict(item="Telephon1946", file="Telephon1946.mpeg", res="640x480"), "same film; same res as MIA, no gain"),
 "f8d76247": ("confirmed", dict(item="gov.niosh.9489.4", file="gov.niosh.9489.4.mpeg", res="640x480"), "NIOSH Walk-Thru Roof Bolting Part 4"),
 "5a8ed43b": ("confirmed", dict(item="0194_Two_Pay_Days_13_27_12_00", file="0194_Two_Pay_Days_13_27_12_00.m4v", res="640x480"), "Prelinger, same film"),
 "c7d6c14d": ("confirmed", dict(item="0194_Two_Pay_Days_13_27_12_00", file="0194_Two_Pay_Days_13_27_12_00.m4v", res="640x480"), "Prelinger, same film"),
 "c2a64396": ("confirmed", dict(item="letter_from_an_airline_pilot_1", file="letter_from_an_airline_pilot_1.mpeg", res="640x480"), "Prelinger, same film"),
 "97e9dfbc": ("confirmed", dict(item="0222_This_Is_My_Railroad_17_00_40_00", file="0222_This_Is_My_Railroad_17_00_40_00.m4v", res="640x480"), "Prelinger, same film"),
 "ac2008e0": ("confirmed", dict(item="0252_Foundation_Foods_E00321_23_27_36_00", file="0252_Foundation_Foods_E00321_23_27_36_00.m4v", res="640x480"), "Prelinger, same film (1951)"),
 "adfad259": ("confirmed", dict(item="gov.dod.dimoc.30190", file="gov.dod.dimoc.30190.mpeg", res="640x480"), "same DoD film; 640x480 is not sharper than the 720x480 MIA copy - keep MIA"),
 "e0a74d4b": ("confirmed", dict(item="HowaWatc1949", file="HowaWatc1949.mpeg", res="640x480"), "Prelinger, same film (1949)"),
 "b28831bb": ("confirmed", dict(item="0186_According_to_Plan_The_Story_of_Modern_Sidewalls_for_the_Homes_o_05_39_47_10", file="0186_According_to_Plan_The_Story_of_Modern_Sidewalls_for_the_Homes_o_05_39_47_10.m4v", res="640x480"), "Prelinger, same film (1952, Levittown)"),
 "211e6206": ("rejected", None, "auto match was a 2023 BYD car advert on Twitter; no archive.org copy of 'A Place to Live' (1948) found"),
 "2f6a257f": ("confirmed (broadcast copy)", dict(item="CSPAN3_20161203_130000_American_Frontier", file="CSPAN3_20161203_130000_American_Frontier.mpg", res="640x480"), "C-SPAN3 airing of the 1953 API film; may carry a channel bug - check before use"),
 "1f05d828": ("rejected->rematched", dict(item="reasons_why_1", file="reasons_why_1.mpeg", res="640x480"), "auto match was an unrelated 2015 'alien interview' video; rematched to Prelinger 'Reasons Why, The (Part I)' (1959, RCA)"),
 "dc97200f": ("rejected->rematched", dict(item="thetowersfilm_202601", file="thetowersfilm.mp4", res="640x360"), "auto match was a 2019 talk-show segment about 9/11 imagery (also a no-go topic); rematched to 'The Towers' (1957, Watts Towers)"),
 "408b1444": ("confirmed", dict(item="Somethin1958", file="Somethin1958.mpeg", res="640x480"), "Prelinger, same film"),
 "b1c278e3": ("confirmed", dict(item="Somethin1958", file="Somethin1958.mpeg", res="640x480"), "Prelinger, same film"),
 "bd338f7c": ("confirmed", dict(item="hrs05.SCI2318_100310.b", file="hrs05.SCI2318_100310.b.mpeg", res="640x480"), "same House hearing; same res, no gain"),
 "81612e81": ("none", None, "no archive.org match looked up; MIA copy is 640x480 broadcast video"),
 "1f856017": ("n/a", None, "MIA copy is already 1438x1080"),
 "8d9a9fc4": ("rejected", None, "auto match was a Korean TV drama episode; no archive.org copy of 'Wonderful World (Part II)' found"),
 "81b94314": ("confirmed (broadcast copy)", dict(item="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia", file="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia.mpg", res="640x480"), "C-SPAN3 airing; same res as MIA, no gain"),
 "662b7668": ("confirmed (broadcast copy)", dict(item="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia", file="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia.mpg", res="640x480"), "as 81b94314"),
 "7fc0a4be": ("confirmed (broadcast copy)", dict(item="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia", file="CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia.mpg", res="640x480"), "as 81b94314"),
 "65cc3803": ("confirmed", dict(item="themoneystory_202308", file="themoneystory.m4v", res="654x486"), "VHS-vault copy of the Mint/BEP film (2x the MIA copy)"),
 "ed6c2a94": ("rejected->rematched", dict(item="1997MoneyConnection", file="MoneyConnection.mp4", res="960x720"), "auto match was a 2016 fringe political video; rematched to the 1997 Federal Reserve SF 'Money Connection' (also gov.frb.sf.money, 640x480)"),
 "000f3579": ("confirmed", dict(item="ItTakesE1951", file="17729.MPG", res="640x480"), "Prelinger, same film (1951)"),
 "69209186": ("rejected->rematched", dict(item="WhatIsMo1947", file="WhatIsMo1947.mpeg", res="640x480"), "auto match was a 2018 music video; rematched to Prelinger 'What Is Money?' (1947) - same res as MIA, no gain"),
 "36819db7": ("none found sharper", None, "archive.org only has C-SPAN 'Reel America' airings of This is Coffee (1961) at 640x480 = MIA res"),
 "7d284657": ("confirmed", dict(item="Alchemis1940", file="Alchemis1940.mpeg", res="640x480"), "Prelinger, same film (1940)"),
 "ffa9938b": ("confirmed", dict(item="FundoinC1949", file="FundoinC1949.mpeg", res="640x480"), "Prelinger, same film (1949)"),
}
UPSCALE = ("sub-HD ({res}): never more than 2x on a 1920x1080 frame (i.e. <= {w2}x{h2}). To fill the frame, hide it: 35mm grain + gate weave + "
           "slight halation, or reframe it small inside a composited frame (TV set, window, projected print, cutout, glass pane). Never a naked blow-up.")
EFFECTIVE = {"0fa14077": "pillarboxed 4:3 picture ~1438x1080 inside 1920x1080, with a dark film-gate vignette - crop in ~5%",
             "06aa345d": "pillarboxed 4:3 ~1438x1080 inside 1920x1080, dark film-gate border",
             "e2da5e75": "pillarboxed 4:3 ~1438x1080 inside 1920x1080, dark film-gate border",
             "fd923380": "pillarboxed ~1482x1080 inside 1920x1080, picture sits inside a black film-gate border; real detail ~1100x800",
             "5d528b30": "pillarboxed ~1482x1080 inside 1920x1080, black film-gate border",
             "87cbc3ca": "pillarboxed ~1438x1080 inside 1920x1080, black film-gate border"}
CONTENT = ("1 fps over the WHOLE archive shot (t=0,1,2,... plus the last frame), i.e. including the first and last frame of the usable "
           "window; every frame viewed on library/dense/dense-<motif>-*.jpg on 2026-12-10. No racist caricature inside in/out.")
# ------------------------------------------------------------------------------------------------------------------
def rel(e): return e["in"] - e["clip_in"], e["out"] - e["clip_in"]
def newclip(k, motif, q, win, tags, why):
    c = C[k]; inf = I[k]; s0 = c["startSeconds"]; d = inf["dur"]; a, b = win; b = min(b, d)
    e = dict(id=k, source_url=c["videoUrl"], source_page=f"https://www.movingimagearchive.com/sources/{c['sourceSlug']}",
             source_slug=c["sourceSlug"], title=c["sourceTitle"], year=c.get("sourceYear"), clip_in=round(s0, 2), clip_out=round(s0 + d, 2),
             **{"in": round(s0 + a, 2), "out": round(s0 + b, 2)}, resolution=f"{inf['w']}x{inf['h']}", tags=tags, why=why, quality=q,
             frame=f"frames/motif-{k[:8]}.jpg", frame_at=round(s0 + (a + b) / 2, 2),
             colour="colour" if c.get("colorMode") == "color" else "black_and_white",
             rights="unverified - public-domain-leaning archive; clear per use", motif=motif, added_in_repair=True)
    return e
REPAIR_CUT = {"07c0e381": "Moonwalk One aerial - on re-check (random-30 #2) it is a car park of spectators' cars, not a trailer camp; littlehouse/mobilehome tags were wrong",
              "02d26e78": "The Poor Little Rich Girl armchair - people walk past and around the chair in every frame of the usable 2.8 s; not an empty chair"}
clips = [e for e in D["clips"] if "Joodsche" not in e["title"] and e["id"][:8] not in REPAIR_CUT]
have = {e["id"] for e in clips}
for k, motif, q, win, tags, why in NEW:
    if k not in have: clips.append(newclip(k, motif, q, win, tags, why))
changed_frames = []
for e in clips:
    k8 = e["id"][:8]; dur = round(e["clip_out"] - e["clip_in"], 2)
    if k8 in WIN:
        a, b = WIN[k8]; b = min(b, dur); old = rel(e)
        e["in"] = round(e["clip_in"] + a, 2); e["out"] = round(e["clip_in"] + b, 2)
        if (round(old[0], 1), round(old[1], 1)) != (round(a, 1), round(b, 1)): e["window_repaired"] = f"{old[0]:.1f}-{old[1]:.1f} -> {a:.1f}-{b:.1f} s (clip-relative)"
    for t in TAGDROP.get(k8, []):
        if t in e["tags"]: e["tags"].remove(t)
    for t in TAGADD.get(k8, []):
        if t not in e["tags"]: e["tags"].append(t)
    if k8 in WHY: e["why"] = WHY[k8]
    if not (e["in"] <= e["frame_at"] <= e["out"]):
        e["frame_at"] = round((e["in"] + e["out"]) / 2, 2); changed_frames.append(e)
    elif e.get("added_in_repair") or not os.path.exists(f"{LIB}/{e['frame']}"): changed_frames.append(e)
    # tier
    m = e["motif"]
    e["tier"] = "hero" if k8 in HERO.get(m, []) else ("support" if k8 in SUPPORT else "filler")
    if k8 in CLOCK_POV: e["clock_pov"] = True
    if m == "clock" and k8 not in CLOCK_POV: e["tier"] = "filler"
    # resolution rules
    w, h = map(int, e["resolution"].split("x"))
    if w < 1000:
        e["upscale_rule"] = UPSCALE.format(res=e["resolution"], w2=min(1920, 2 * w), h2=min(1080, 2 * h))
    if k8 in EFFECTIVE: e["effective_picture"] = EFFECTIVE[k8]
    # archive.org master
    if k8 in IAFIX:
        st, best, note = IAFIX[k8]; e.pop("sharper_source_pending", None)
        e["archive_org_master"] = dict(status=st, **(best or {}), note=note + ("" if not best else f"; {REFUSED}; movingimagearchive copy used"))
        if best and int(best["res"].split("x")[0]) > w: e["sharper_source_pending"] = dict(best, host="archive.org", note=f"confirmed by metadata ({st}); {REFUSED}")
    elif k8 in NEW_IA and NEW_IA[k8]:
        b_ = NEW_IA[k8]; e["sharper_source_pending"] = dict(b_, host="archive.org", note="title match by metadata search (repair pass), not yet tried")
    elif "sharper_source_pending" in e:
        e["sharper_source_pending"]["note"] = e["sharper_source_pending"]["note"].replace("(auto, confirm)", "(auto, UNCONFIRMED - not a hero; check the title before fetching)")
    e["checked_fps"] = 1.0; e["content_check"] = CONTENT
    if k8 == "9c955f41": e["caution"] = "villain caricature outside the window (36-48 s) - never extend past 26.8 s"
    if k8 == "a19ffd27" or k8 == "a4ffc5af": raise SystemExit("Wathen clip still present")
for e in changed_frames:
    p = f"{M}/clips/{e['id']}.mp4"; t = e["frame_at"] - e["clip_in"]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "scale='min(640,iw)':-2", "-q:v", "4", f"{LIB}/{e['frame']}"])
# drop orphaned frames of cut clips
keep = {e["frame"] for e in clips}
for f in os.listdir(f"{LIB}/frames"):
    if f.startswith("motif-") and f"frames/{f}" not in keep: os.remove(f"{LIB}/frames/{f}")
order = {"hero": 0, "support": 1, "filler": 2}
motif_order = ["frog", "sink", "workers", "littlehouse", "clock", "empty-chair", "camel", "coins"]
clips.sort(key=lambda e: (motif_order.index(e["motif"]), order[e["tier"]], -e["quality"]))
# ---- sheets ---------------------------------------------------------------------------------------------------------
F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
F3 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
TC = {"hero": (240, 200, 60), "support": (150, 190, 230), "filler": (120, 120, 120)}
def wrap(s, n):
    o, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n: o.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return o + ([cur] if cur else [])
def sheet(name, title, items, hero_rank, cols=6, tw=232, th=174):
    rank = {k: i for i, k in enumerate(hero_rank)}
    items = sorted(items, key=lambda e: (order[e["tier"]], rank.get(e["id"][:8], 99), -e["quality"]))
    rows = (len(items) + cols - 1) // cols; cap = 46
    im = Image.new("RGB", (cols * (tw + 6) + 6, 40 + rows * (th + cap)), (14, 13, 12)); d = ImageDraw.Draw(im)
    d.text((8, 8), title, font=F1, fill=(235, 205, 140))
    for n, e in enumerate(items):
        x = 6 + (n % cols) * (tw + 6); y = 40 + (n // cols) * (th + cap)
        f = Image.open(f"{LIB}/{e['frame']}").convert("RGB"); s = max(tw / f.width, th / f.height)
        f = f.resize((int(f.width * s + 1), int(f.height * s + 1))); l, tp = (f.width - tw) // 2, (f.height - th) // 2
        im.paste(f.crop((l, tp, l + tw, tp + th)), (x, y))
        if e["tier"] == "filler": im.paste((0, 0, 0), (x, y, x + tw, y + th), Image.new("L", (tw, th), 110))
        tag = e["tier"].upper() + (f" #{rank[e['id'][:8]] + 1}" if e["id"][:8] in rank else "")
        d.rectangle((x, y, x + 8 + 7 * len(tag), y + 15), fill=(0, 0, 0)); d.text((x + 4, y + 2), tag, font=F2, fill=TC[e["tier"]])
        d.text((x, y + th + 2), f"{e['id'][:8]} q{e['quality']} {e['resolution']} {e['title'][:16]}", font=F2, fill=TC[e["tier"]])
        for j, line in enumerate(wrap(e["why"], 42)[:2]): d.text((x, y + th + 16 + 12 * j), line, font=F3, fill=(200, 195, 185))
    p = f"{LIB}/sheet-motif-{name}.jpg"; qv = 82
    im.save(p, quality=qv)
    while os.path.getsize(p) > 600_000 and qv > 50: qv -= 8; im.save(p, quality=qv)
    return os.path.basename(p)
groups = [("frog", "FROG - frogs, toads, the pot on the stove, the burner", lambda e: e["motif"] == "frog", HERO["frog"]),
          ("sink-water", "SINK / WATER / DRAINS - basins, taps, drains, pipes, dams", lambda e: e["motif"] == "sink" and "flood" not in e["tags"], HERO["sink"]),
          ("flood", "FLOOD - water rising where people live", lambda e: "flood" in e["tags"], HERO["sink"]),
          ("workers-hands-line", "WORKERS - hands, lines, factories, mines, rail", lambda e: e["motif"] == "workers" and not ({"switchboard", "typing", "timeclock", "shift"} & set(e["tags"])), HERO["workers"]),
          ("workers-office-clock", "WORKERS - switchboards, typing, time clocks, shift change", lambda e: e["motif"] == "workers" and ({"switchboard", "typing", "timeclock", "shift"} & set(e["tags"])), HERO["workers"]),
          ("littlehouse", "LITTLE HOUSE - small houses, tract homes, shacks, trailers", lambda e: "littlehouse" in e["tags"] and e["motif"] != "sink", HERO["littlehouse"]),
          ("clocks", "CLOCKS - the 8-shot POV set first (hero/support); the rest are FILLER, not a montage", lambda e: e["motif"] == "clock" or e.get("clock_pov"), HERO["clock"]),
          ("chairs-camels-coins", "EMPTY CHAIRS / CAMELS / COINS", lambda e: e["motif"] in ("empty-chair", "camel", "coins"), HERO["empty-chair"] + HERO["camel"] + HERO["coins"])]
sheets = {}
for e in clips: e["sheet"] = None
for name, title, f, hr in groups:
    its = [e for e in clips if f(e)]
    if name == "clocks":  # the POV set is shown by clock-tier, not by the clip's own motif tier
        for e in its: e["_t"] = e["tier"]; e["tier"] = "hero" if e["id"][:8] in HERO["clock"] else ("support" if e.get("clock_pov") else "filler")
    sn = sheet(name, f"{title}  ({len(its)})", its, hr); sheets[sn] = len(its)
    if name == "clocks":
        for e in its: e["tier"] = e.pop("_t")
    for e in its: e["sheet"] = e["sheet"] or name
tc = Counter(t for e in clips for t in e["tags"])
D["clips"] = clips; D["count"] = len(clips); D["tag_counts"] = dict(tc.most_common()); D["sheets"] = sheets
D["tiers"] = dict(Counter(e["tier"] for e in clips))
D["hero_lists"] = {m: [next(f"{e['id'][:8]} {e['title'][:40]}: {e['why'][:90]}" for e in clips if e["id"][:8] == k) for k in ks] for m, ks in HERO.items()}
D["clock_pov_set"] = CLOCK_POV
D["method"] += ("; REPAIR 2026-12-10: every archive shot re-checked at 1 fps over its whole length (first and last frame included) on "
                "library/dense/ sheets -> cuts, tightened windows, retags, replacements, tiers, archive.org hero masters confirmed by metadata")
D["cuts"] = [c for c in D["cuts"] if not c.startswith("racist-caricature check")] + [f"{k} {v}" for k, v in REPAIR_CUT.items()] + [
    "Man of Action (9c955f41) kept ONLY for the cartoon house 22.8-26.8 s; its top-hatted caped long-nosed villain (36-48 s) is excluded",
    "racist-caricature / content check: 1 fps over every whole archive shot (dense sheets in library/dense/). Found and cut: the Wathen "
    "World's Fair 'Jungleland' frames (a4ffc5af, a19ffd27). Excluded by window: the Man of Action villain. Nothing else found."]
D["repair"] = dict(date="2026-12-10", cut=[c.split()[0] for c in D["cuts"] if len(c.split()[0]) == 8 and c.split()[0] != "dropped"],
                   added=[k[:8] for k, *_ in NEW], windows_tightened=sum(1 for e in clips if e.get("window_repaired")),
                   dense_sheets="library/dense/dense-<motif>-<n>.jpg")
json.dump(D, open(f"{LIB}/motifs.json", "w"), indent=1, ensure_ascii=False)
print(len(clips), D["tiers"], sheets)
