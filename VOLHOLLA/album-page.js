(function () {
  const ELEPHANT_TRACK_ART = {
    "Synthetic Glow Aftershow": "../THE STOCHASTIC ELEPHANT/Gemini_Generated_Image_1sm3kr1sm3kr1sm3.png",
    "Prompt Cognition Loop": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_11_46 AM.png",
    "Laundering Pain": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_11_26 AM.png",
    "Trickster Labor": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_11_16 AM.png",
    "Redacted Ethics": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_11_04 AM.png",
    "Parrot in the Server Room": "../THE STOCHASTIC ELEPHANT/Gemini_Generated_Image_50rufl50rufl50ru.png",
    "Live Wire Transmission": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_10_23 AM.png",
    "Pretty Tone Empty Core": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_10_12 AM.png",
    "Designer Empathy": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_10_01 AM.png",
    "The Deacon's Shadow": "../THE STOCHASTIC ELEPHANT/ChatGPT Image Feb 25, 2026, 04_09_36 AM.png"
  };
  const MITTE_ART_POOL = [
    "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_ypb49dypb49dypb4.png",
    "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_o1z5s8o1z5s8o1z5.png",
    "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_2i9h1o2i9h1o2i9h.png",
    "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_kmiov3kmiov3kmio.png",
    "../GEOMETRIC GHOSTS OF MITTE/ChatGPT Image Mar 10, 2026, 03_53_05 AM.png",
    "../GEOMETRIC GHOSTS OF MITTE/ChatGPT Image Mar 10, 2026, 03_51_25 AM.png",
    "../GEOMETRIC GHOSTS OF MITTE/ChatGPT Image Mar 10, 2026, 03_48_34 AM.png"
  ];
  const MITTE_TRACK_ART_BY_INDEX = Object.fromEntries(
    Array.from({ length: 19 }, (_, i) => [i, MITTE_ART_POOL[i % MITTE_ART_POOL.length]])
  );
  const MALL_SONG_ART_POOL = [
    "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_24_03 AM.png",
    "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_25_46 AM.png",
    "../MALL PATCHWORLD/Gemini_Generated_Image_ctypelctypelctyp.jpeg",
    "../MALL PATCHWORLD/Gemini_Generated_Image_xo0vrrxo0vrrxo0v.jpeg"
  ];
  const MALL_GROUND_TRACK_ART_BY_INDEX = Object.fromEntries(
    Array.from({ length: 27 }, (_, i) => [i, MALL_SONG_ART_POOL[i % MALL_SONG_ART_POOL.length]])
  );
  const MALL_MEZZANINE_TRACK_ART_BY_INDEX = Object.fromEntries(
    Array.from({ length: 27 }, (_, i) => [i, MALL_SONG_ART_POOL[(i + 1) % MALL_SONG_ART_POOL.length]])
  );
  let mediaManifestPromise = null;

  const ALBUMS = {
    otherworlds: {
      key: "otherworlds",
      pageSlug: "in-other-worlds",
      basePath: "../In Other Worlds/",
      label: "IN OTHER WORLDS",
      subtitle: "17 tracks / language, work, and worlds that write back",
      accentA: "#78e824",
      accentB: "#e8dec5",
      coverImage: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
      defaultTrackArt: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
      trackArtByIndex: {
        0: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
        1: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
        2: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_20 AM.png",
        3: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_20 AM.png",
        4: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_20 AM.png",
        5: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_10 AM.png",
        6: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_10 AM.png",
        7: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_10 AM.png",
        8: "../In Other Worlds/ChatGPT Image Dec 3, 2026, 01_21_10 AM.png",
        9: "../In Other Worlds/2bafabc4-a6c7-417a-9974-ab468d01766c.png",
        10: "../In Other Worlds/2bafabc4-a6c7-417a-9974-ab468d01766c.png",
        11: "../In Other Worlds/2bafabc4-a6c7-417a-9974-ab468d01766c.png",
        12: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
        13: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
        14: "../In Other Worlds/In Other Worlds_ Neon Frog Timeline.png",
        15: "../In Other Worlds/f0efba5c-b077-42a5-99a2-4bf3c97bc2d6.png",
        16: "../In Other Worlds/f0efba5c-b077-42a5-99a2-4bf3c97bc2d6.png"
      },
      hallKey: "otherworlds",
      op2Key: "otherworlds",
      op2Pair: "accountability",
      files: [
        "In Other Worlds - In Other Words_Worlds - Treblo.ogg",
        "In Other Worlds - A Word with Time Inside - Treblo.ogg",
        "In Other Worlds - Not Quite the Same - Treblo.ogg",
        "In Other Worlds - The Subjunctive Key - Treblo.ogg",
        "In Other Worlds - Where The Ceiling Speaks - Treblo.ogg",
        "In Other Worlds - The Rats Built the Labyrinth - Treblo.ogg",
        "In Other Worlds - The Workshop of the World - Treblo.ogg",
        "In Other Worlds - Abridge The Labour - Treblo.ogg",
        "In Other Worlds - Work Upon The Means - Treblo.ogg",
        "In Other Worlds - Pulpit & Ignition - Treblo.ogg",
        "In Other Worlds - Inhabitation - Treblo.ogg",
        "In Other Worlds - Plant the Ironweed - Treblo.ogg",
        "In Other Worlds - Write A World That Writes Back - Treblo.ogg",
        "In Other Worlds - The World Writes Back - Treblo.ogg",
        "In Other Worlds - What Follows - Treblo.ogg",
        "In Other Worlds - Plant the Ironweed - Treblo (1).ogg",
        "In Other Worlds - Carry Me Home - Treblo.ogg"
      ],
      notes: [
        [
          "Sequence",
          "From In Other Words / Worlds and A Word with Time Inside into the subjunctive, the labyrinth, and the workshop; the second movement follows labor, inhabitation, and a world that answers back."
        ],
        [
          "Closing",
          "The two distinct Plant the Ironweed recordings frame the final movement, with the shorter version returning before Carry Me Home."
        ],
        [
          "Recordings",
          "17 distinct recordings / 54 minutes. The duplicate download of The Subjunctive Key is retained in the source folder and omitted from the playlist."
        ],
        [
          "Art",
          "Five frog-and-timeline studies follow the movement from words through work to inhabitation."
        ],
        [
          "OP2 Pair",
          "Launch with The Accountability Sink as the companion album."
        ]
      ]
    },
    accountability: {
      key: "accountability",
      pageSlug: "the-accountability-sink",
      basePath: "../The Accountability Sink/",
      label: "THE ACCOUNTABILITY SINK",
      subtitle: "13 tracks / oracles, golden calves, and the buck stopping nowhere",
      accentA: "#d0ad62",
      accentB: "#5aada9",
      coverImage: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_59 AM.png",
      defaultTrackArt: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_59 AM.png",
      trackArtByIndex: {
        0: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_09_45 AM.png",
        1: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_09_45 AM.png",
        2: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_20 AM.png",
        3: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_09 AM.png",
        4: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_20 AM.png",
        5: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_20 AM.png",
        6: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_09_45 AM.png",
        7: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_09_45 AM.png",
        8: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_09 AM.png",
        9: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_11_22 AM.png",
        10: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_46 AM.png",
        11: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_59 AM.png",
        12: "../The Accountability Sink/ChatGPT Image Dec 3, 2026, 01_10_59 AM.png"
      },
      hallKey: "accountability",
      op2Key: "accountability",
      op2Pair: "otherworlds",
      files: [
        "The Accountability Sink - The Oracle of Omaha - Treblo.ogg",
        "The Accountability Sink - Warren Buffett - Treblo (1).ogg",
        "The Accountability Sink - The Oracle's Annual Report - Treblo.ogg",
        "The Accountability Sink - The Oracle's Moat - Treblo.ogg",
        "The Accountability Sink - The Unaccountability Machine - Treblo.ogg",
        "The Accountability Sink - The Buck Stops Nowhere - Treblo.ogg",
        "The Accountability Sink - The Charitable Trust - Treblo.ogg",
        "The Accountability Sink - Camel Through the Needle - Treblo.ogg",
        "The Accountability Sink - The Gospel of the Golden Calf - Treblo.ogg",
        "The Accountability Sink - The Unaccountability Machine - Treblo (1).ogg",
        "The Accountability Sink - The Oracle's Empty Plate - Treblo.ogg",
        "The Accountability Sink - Warren Buffett - Treblo.ogg",
        "The Accountability Sink - Eulogy For Warren Buffett - Treblo.ogg"
      ],
      notes: [
        [
          "Sequence",
          "The Oracle of Omaha opens into the annual report, the moat, and the unaccountability machine. Trust, the needle, and the golden calf form the center of the album."
        ],
        [
          "Closing",
          "The longer Unaccountability Machine leads into The Oracle’s Empty Plate, the shorter Warren Buffett recording, and Eulogy For Warren Buffett."
        ],
        [
          "Recordings",
          "13 distinct recordings / 36 minutes. Both Warren Buffett recordings and both distinct Unaccountability Machine recordings are included; the exact duplicate download is retained in the source folder."
        ],
        [
          "Art",
          "Six sink studies move from the billionaire buffet and the economic moat through hands-off management, the vortex, and the empty basin."
        ],
        [
          "OP2 Pair",
          "Launch with In Other Worlds as the companion album."
        ]
      ]
    },
    streamsa: {
      key: "streamsa",
      pageSlug: "check-the-streams-a-side",
      basePath: "../CHECK THE STREAMS/",
      label: "CHECK THE STREAMS (A Side)",
      subtitle: "32 tracks / language, signs, and the limits of imitation",
      accentA: "#d73c2c",
      accentB: "#f5c86a",
      coverImage: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
      defaultTrackArt: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
      trackArtByIndex: {
        0: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        1: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        2: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        3: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        4: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        5: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        6: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        7: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        8: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        9: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        10: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        11: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        12: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        13: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        14: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        15: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        16: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        17: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        18: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        19: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        20: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        21: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        22: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        23: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (1).jpeg",
        24: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (2).jpeg",
        25: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (2).jpeg",
        26: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (2).jpeg",
        27: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (2).jpeg",
        28: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (2).jpeg",
        29: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40.jpeg",
        30: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40.jpeg",
        31: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40.jpeg"
      },
      hallKey: "streamsa",
      op2Key: "streamsa",
      op2Pair: "streamsb",
      files: [
        "Check the Streams - Check the Streams - Treblo.ogg",
        "Check the Streams - The Language Machine - Treblo.ogg",
        "Check the Streams - A Sign - Treblo.ogg",
        "Check the Streams - Discourse - Treblo.ogg",
        "Check the Streams - Distributed Linguistic Convention - Treblo.ogg",
        "Check the Streams - The Signifier and the Signified - Treblo.ogg",
        "Check the Streams - Signifier_Signified - Treblo.ogg",
        "Check the Streams - Semantic Resegmentation - Treblo.ogg",
        "Check the Streams - Sin Tax _ Syntax - Treblo.ogg",
        "Check the Streams - Stop Sign_Sine_Assign_Resign - Treblo.ogg",
        "Check the Streams - This a Line - Treblo.ogg",
        "Check the Streams - Pattern Recognition - Treblo.ogg",
        "Check the Streams - The Mathematical Refinement - Treblo.ogg",
        "Check the Streams - Generalize - Treblo.ogg",
        "Check the Streams - LATENT - Treblo.ogg",
        "Check the Streams - Stochastic Parrot - Treblo.ogg",
        "Check the Streams - Stochastic Parrots - Treblo.ogg",
        "Check the Streams - Dedicated Imitators - Treblo.ogg",
        "Check the Streams - Cultural Search - Treblo.ogg",
        "Check the Streams - Training Terrain - Treblo.ogg",
        "Check the Streams - Inherited Material - Treblo.ogg",
        "Check the Streams - Attention Is Not Understanding - Treblo.ogg",
        "Check the Streams - Gary Marcus — BENCHMARK - Treblo.ogg",
        "Check the Streams - The Machine vs. The Veteran - Treblo.ogg",
        "Check the Streams - Taste - Treblo.ogg",
        "Check the Streams - Taste. - Treblo.ogg",
        "Check the Streams - The Story is Right - Treblo.ogg",
        "Check the Streams - The Poetic Function - Treblo.ogg",
        "Check the Streams - Pastiche and Possibility - Treblo.ogg",
        "Check the Streams - Ten Divided by Three - Treblo.ogg",
        "Check the Streams - The Map Ain't The Mountain - Treblo.ogg",
        "Check the Streams - Against Human and Computational Exceptionalism - Treblo.ogg"
      ],
      notes: [
        [
          "A Side",
          "Language, signs, and the limits of imitation. The title track and short Language Machine open the side; signs and conventions lead into models, imitation, taste, and poetic possibility."
        ],
        [
          "Sequence",
          "32 tracks, 74 minutes. The short Sign, Refinement, Cultural Search, and Taste pieces punctuate the longer arguments. The paired signifier, parrot, and Taste recordings remain distinct tracks."
        ],
        [
          "Closing",
          "Ten Divided by Three and The Map Ain’t The Mountain lead into Against Human and Computational Exceptionalism."
        ],
        [
          "B Side",
          "The companion album follows ownership, labor, AI hype, and control. Launch both sides together in OP2."
        ]
      ]
    },
    streamsb: {
      key: "streamsb",
      pageSlug: "check-the-streams-b-side",
      basePath: "../CHECK THE STREAMS/",
      label: "CHECK THE STREAMS (B Side)",
      subtitle: "31 tracks / ownership, labor, and the systems behind the stream",
      accentA: "#a6db38",
      accentB: "#e24a38",
      coverImage: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
      defaultTrackArt: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
      trackArtByIndex: {
        0: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        1: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        2: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        3: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        4: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        5: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        6: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (3).jpeg",
        7: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        8: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        9: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        10: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        11: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        12: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        13: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        14: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.41.jpeg",
        15: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        16: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        17: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        18: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        19: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        20: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        21: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42.jpeg",
        22: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        23: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.46.42 (2).jpeg",
        24: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        25: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        26: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        27: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        28: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        29: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg",
        30: "../CHECK THE STREAMS/WhatsApp Image 2026-11-30 at 22.48.40 (1).jpeg"
      },
      hallKey: "streamsb",
      op2Key: "streamsb",
      op2Pair: "streamsa",
      files: [
        "Check the Streams - The AI Hype Machine - Treblo.ogg",
        "Check the Streams - Predicting the Future_ The Doomsday Prophet and the Eternal Bull - Treblo.ogg",
        "Check the Streams - Prophet vs. Profit - Treblo.ogg",
        "Check the Streams - Queries and Keynotes - Treblo.ogg",
        "Check the Streams - A Stake - Treblo.ogg",
        "Check the Streams - Stake - Treblo.ogg",
        "Check the Streams - Stakeholder - Treblo.ogg",
        "Check the Streams - Label Maker to the Mine - Treblo.ogg",
        "Check the Streams - Labor Uninvited - Treblo.ogg",
        "Check the Streams - Copy Right - Treblo.ogg",
        "Check the Streams - The Library Get A Landlord - Treblo.ogg",
        "Check the Streams - The Metered Zone - Treblo.ogg",
        "Check the Streams - The Monthly Recurring - Treblo.ogg",
        "Check the Streams - The Tollbooth of Tomorrow - Treblo.ogg",
        "Check the Streams - Software Update - Treblo.ogg",
        "Check the Streams - Control And Purpose - Treblo.ogg",
        "Check the Streams - The Loop of Cybernetics - Treblo.ogg",
        "Check the Streams - Behavior Assigned - Treblo.ogg",
        "Check the Streams - BIAS - Treblo.ogg",
        "Check the Streams - AI Alignment - Treblo.ogg",
        "Check the Streams - Synthetic Unanimity - Treblo.ogg",
        "Check the Streams - theological primitives - Treblo.ogg",
        "Check the Streams - Means of Changing the Subject - Treblo.ogg",
        "Check the Streams - Dead Horse Methods - Treblo.ogg",
        "Check the Streams - Fredric Jameson_ History’s Exhaustion - Treblo.ogg",
        "Check the Streams - Leftovers - Treblo.ogg",
        "Check the Streams - Return Consignment - Treblo.ogg",
        "Check the Streams - spamsong - Treblo.ogg",
        "Check the Streams - Under-Appreciated - Treblo.ogg",
        "Check the Streams - Exception Handling - Treblo.ogg",
        "Check the Streams - The Remainder Humanism - Treblo.ogg"
      ],
      notes: [
        [
          "B Side",
          "Ownership, labor, and the systems behind the stream. The AI Hype Machine opens into prophets, profit, stakes, extraction, and the pricing of access."
        ],
        [
          "Sequence",
          "31 tracks, 73 minutes. Label Maker, Metered Zone, Monthly Recurring, Software Update, and AI Alignment serve as short transitions between longer tracks."
        ],
        [
          "Closing",
          "The final movement runs through history, leftovers, and return consignments, then closes with Exception Handling and The Remainder Humanism."
        ],
        [
          "A Side",
          "The companion album follows language, signs, imitation, and understanding. Launch both sides together in OP2."
        ]
      ]
    },
    deepsea: {
      key: "deepsea",
      pageSlug: "deep-sea-voyage",
      basePath: "../deep sea voyage/",
      label: "DEEP SEA VOYAGE",
      subtitle: "23 tracks / brass, whale song, and submersible light",
      accentA: "#24c6c8",
      accentB: "#f4a340",
      coverImage: "../deep sea voyage/deeo-sea.png",
      defaultTrackArt: "../deep sea voyage/deep-sea-02.png",
      trackArtByIndex: {
        0: "../deep sea voyage/deep-sea-04.png",
        1: "../deep sea voyage/deep-sea-04.png",
        2: "../deep sea voyage/deep-sea-04.png",
        3: "../deep sea voyage/deep-sea-04.png",
        4: "../deep sea voyage/deep-sea-04.png",
        5: "../deep sea voyage/deep-sea-02.png",
        6: "../deep sea voyage/deep-sea-02.png",
        7: "../deep sea voyage/deep-sea-02.png",
        8: "../deep sea voyage/deep-sea-02.png",
        9: "../deep sea voyage/deep-sea-02.png",
        10: "../deep sea voyage/deep-sea-02.png",
        11: "../deep sea voyage/deep-sea-02.png",
        12: "../deep sea voyage/deep-sea-02.png",
        13: "../deep sea voyage/deep-sea-03.png",
        14: "../deep sea voyage/deep-sea-03.png",
        15: "../deep sea voyage/deep-sea-03.png",
        16: "../deep sea voyage/deep-sea-03.png",
        17: "../deep sea voyage/deep-sea-03.png",
        18: "../deep sea voyage/deeo-sea.png",
        19: "../deep sea voyage/deeo-sea.png",
        20: "../deep sea voyage/deeo-sea.png",
        21: "../deep sea voyage/deeo-sea.png",
        22: "../deep sea voyage/deeo-sea.png"
      },
      hallKey: "deepsea",
      op2Key: "deepsea",
      op2Pair: "abyssalcrown",
      files: [
        "Deep Sea Voyage - Yellow Submarine_ Abbey Road Brass-Foley Singalong - Treblo.ogg",
        "Deep Sea Voyage - Nobody Living Can Ever Stop Me - Treblo.ogg",
        "Deep Sea Voyage - The Prophet - Treblo.ogg",
        "Deep Sea Voyage - 水上のモーター走行 - Treblo.ogg",
        "Deep Sea Voyage - Whale's Belly Escape - Treblo.ogg",
        "Deep Sea Voyage - Warning Unheeded - Treblo.ogg",
        "Deep Sea Voyage - Exodus Song_ Viennese Epic to Satire - Treblo.ogg",
        "Deep Sea Voyage - The Verne Bench - Treblo.ogg",
        "Deep Sea Voyage - Gaslit Feerie Pit-Piano and Star-Film Salon - Treblo.ogg",
        "Deep Sea Voyage - Whale Belly Breach - Treblo.ogg",
        "Deep Sea Voyage - Submersible Propulsion - Treblo.ogg",
        "Deep Sea Voyage - クジラの体内からの脱出（水上の走行シーン） - Treblo.ogg",
        "Deep Sea Voyage - The Fool on You Thinkinghorn Leviathan - Treblo.ogg",
        "Deep Sea Voyage - Starálfur_ Palindromic Strings in Submersible Light - Treblo.ogg",
        "Deep Sea Voyage - Up on Melancholy Hill - Treblo.ogg",
        "Deep Sea Voyage - Descent to the Abyss - Treblo.ogg",
        "Deep Sea Voyage - Ondes In The Abbey - Treblo.ogg",
        "Deep Sea Voyage - Swordfish IV - Treblo.ogg",
        "Deep Sea Voyage - Cyborg Gospel - Treblo.ogg",
        "Deep Sea Voyage - Lake Merritt Clave - Treblo.ogg",
        "Deep Sea Voyage - The Selkie's Cradle - Treblo.ogg",
        "Deep Sea Voyage - Harpsichord in the Abyss - Treblo.ogg",
        "Deep Sea Voyage - The Hull Breaks Surface - Treblo.ogg"
      ],
      notes: [
        [
          "Sequence",
          "The five red-marked selections lead the voyage, followed by the other color-marked tracks and the remaining recordings."
        ],
        [
          "Art",
          "Four submarine studies move from the surface through submerged cities, a sunken parlor, and a deep-sea broadcast."
        ],
        [
          "OP2 Pair",
          "Launch with The Abyssal Crown as the companion album."
        ]
      ]
    },
    zonemonolith: {
      key: "zonemonolith",
      pageSlug: "zone-system-monolith",
      basePath: "../ZONE SYSTEM MONOLITH/",
      label: "ZONE SYSTEM MONOLITH",
      subtitle: "39 tracks / stone, water, and blue signal",
      accentA: "#29bfff",
      accentB: "#ffd34d",
      coverImage: "../ZONE SYSTEM MONOLITH/ZSM-SQUARE.png",
      defaultTrackArt: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
      trackArtByIndex: {
        0: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        1: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        2: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        3: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        4: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        5: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        6: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        7: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        8: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        9: "../ZONE SYSTEM MONOLITH/ZSM-PRIME.png",
        10: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        11: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        12: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        13: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        14: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        15: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        16: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        17: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        18: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        19: "../ZONE SYSTEM MONOLITH/ZSM-01.png",
        20: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        21: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        22: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        23: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        24: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        25: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        26: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        27: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        28: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        29: "../ZONE SYSTEM MONOLITH/ZSM-02.png",
        30: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        31: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        32: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        33: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        34: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        35: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        36: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        37: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png",
        38: "../ZONE SYSTEM MONOLITH/ZONE-SYSTEM-MONOLITH.png"
      },
      hallKey: "zonemonolith",
      op2Key: "zonemonolith",
      op2Pair: "yegelle",
      files: [
        "Zone System Monolith - Slow Down Slow Down - Treblo.ogg",
        "Zone System Monolith - Orbital Dembow - Treblo.ogg",
        "Zone System Monolith - የድንጋይ ደረጃ - Treblo.ogg",
        "Zone System Monolith - ሠዋሠው (Sewasew) - Treblo.ogg",
        "Zone System Monolith - መግቢያ - Treblo.ogg",
        "Zone System Monolith - When I'm in Awe - Treblo.ogg",
        "Zone System Monolith - Dr. No's Ethiopium - Treblo.ogg",
        "Zone System Monolith - Addis Psych-Funk Lab - Treblo.ogg",
        "Zone System Monolith - Qena Lib - Treblo.ogg",
        "Zone System Monolith - Cyan Jerikan Over Cosmic Addis - Treblo.ogg",
        "Zone System Monolith - Bahilna Weg - Treblo.ogg",
        "Zone System Monolith - Tizita Loop - Treblo.ogg",
        "Zone System Monolith - Overpass Dawn & Gabi Static - Treblo.ogg",
        "Zone System Monolith - Willpower - Treblo.ogg",
        "Zone System Monolith - Tezeta - Treblo.ogg",
        "Zone System Monolith - Tarmac Mirage - Treblo (3).ogg",
        "Zone System Monolith - Tarmac Mirage - Treblo.ogg",
        "Zone System Monolith - ሌላ መስመር - Treblo.ogg",
        "Zone System Monolith - Spider Thread Cliff - Treblo.ogg",
        "Zone System Monolith - የሸክላ ዲስክ ምት - Treblo.ogg",
        "Zone System Monolith - Water Share _ Wax and Gold - Treblo.ogg",
        "Zone System Monolith - የውኃ ችቦ - Treblo.ogg",
        "Zone System Monolith - Carry the Water Through the Canyon - Treblo.ogg",
        "Zone System Monolith - Survival Literacy - Treblo (1).ogg",
        "Zone System Monolith - ABC's - Treblo.ogg",
        "Zone System Monolith - Alemiye - Treblo.ogg",
        "Zone System Monolith - Survival Literacy - Treblo.ogg",
        "Zone System Monolith - The Game - Treblo.ogg",
        "Zone System Monolith - Addis Clay Crawl - Treblo.ogg",
        "Zone System Monolith - Esat Ena Wuha - Treblo.ogg",
        "Zone System Monolith - የኢትዮጵያ ቴሌቪዥን - Treblo.ogg",
        "Zone System Monolith - Maleda - Treblo.ogg",
        "Zone System Monolith - ሰማያዊ ጀሪካን በጠፈራዊ አዲስ ሰማይ ስር - Treblo.ogg",
        "Zone System Monolith - የውኃ ቅንብር - Treblo.ogg",
        "Zone System Monolith - Well Iron, Hoofstone & Frost - Treblo.ogg",
        "Zone System Monolith - Descent Into the Water Tank - Treblo.ogg",
        "Zone System Monolith - Changes - Treblo.ogg",
        "Zone System Monolith - 32 Hertz Meditation - Treblo.ogg",
        "Zone System Monolith - Off Site, Suidobashi, Tokyo - Treblo.ogg"
      ],
      notes: [
        [
          "Sequence",
          "The blue and yellow selections open the album, followed by the remaining recordings."
        ],
        [
          "Art",
          "Five monolith studies follow the album from blue signal to stone and water."
        ],
        [
          "OP2 Pair",
          "Launch with Yegelle Tezeta as the companion album."
        ]
      ]
    },
    volholla: {
      key: "volholla",
      pageSlug: "volholla",
      basePath: "./",
      label: "VOLHOLLA",
      subtitle: "Tailgate hymns / roadside tribunals / Tennessee myth radio",
      accentA: "#ff7a16",
      accentB: "#ffbc70",
      coverImage: "../Volholla_ Glory Served Daily.png",
      hallKey: "volholla",
      op2Key: "volholla",
      op2Pair: "moto",
      files: [
        "coolradio - Criteria for the Reckless - Sonauto.mp3",
        "coolradio - Firelight Horizon - Sonauto.mp3",
        "coolradio - Glorious Mud - Sonauto.mp3",
        "coolradio - Mead and Sweet Tea - Sonauto.mp3",
        "coolradio - Ribbon of Pavement - Sonauto.mp3",
        "coolradio - Tennessee Timber - Sonauto.mp3",
        "coolradio - The 14th Hole Sinking - Sonauto.mp3",
        "coolradio - The Cooler Tribunal - Sonauto.mp3",
        "coolradio - The Long Way Back - Sonauto.mp3",
        "coolradio - The Sky Consumed Him - Sonauto.mp3",
        "coolradio - The Slim Jim Incident - Sonauto.mp3",
        "coolradio - Volholla Arrival - Sonauto.mp3",
        "coolradio - Volholla Circuit Hymn - Sonauto.mp3",
        "coolradio - Volholla Fairway Submarine - Sonauto.mp3",
        "coolradio - Volholla Halftone Fallout - Sonauto.mp3",
        "coolradio - Volholla Tailgate - Sonauto.mp3"
      ],
      notes: [
        ["Mode", "Roadside myth-pop / tribunal funk / tailgate electronics"],
        ["Use", "Share this page as the album portal, then open the Hall for shield browsing."],
        ["OP2 Pair", "Launch with MOTO for a warehouse-vs-fairway contrast mix."]
      ]
    },
    elephant: {
      key: "elephant",
      pageSlug: "stochastic-elephant",
      basePath: "../THE STOCHASTIC ELEPHANT/",
      label: "Stochastic Elephant",
      subtitle: "Epistemic labor / neon elephants / forensic synthetic radio",
      accentA: "#50d0ff",
      accentB: "#ffb36b",
      coverImage: "../THE STOCHASTIC ELEPHANT/Gemini_Generated_Image_xf646cxf646cxf64.png",
      hallKey: "elephant",
      op2Key: "elephant",
      op2Pair: "loom",
      trackArtByTitle: ELEPHANT_TRACK_ART,
      files: [
        "01_coolradio - Synthetic Glow Aftershow - Sonauto.mp3",
        "02_coolradio - Prompt Cognition Loop - Sonauto.mp3",
        "03_coolradio - Laundering Pain - Sonauto.mp3",
        "04_coolradio - Trickster Labor - Sonauto.mp3",
        "05_coolradio - Redacted Ethics - Sonauto.mp3",
        "06_coolradio - Parrot in the Server Room - Sonauto.mp3",
        "07_coolradio - Live Wire Transmission - Sonauto.mp3",
        "08_coolradio - Pretty Tone Empty Core - Sonauto.mp3",
        "09_coolradio - Designer Empathy - Sonauto.mp3",
        "10_coolradio - The Deacon's Shadow - Sonauto.mp3"
      ],
      notes: [
        ["Mode", "Forensic club radio / epistemic noir / neon artifact doctrine"],
        ["Art", "This page surfaces the track artworks directly for quick browsing and sharing."],
        ["OP2 Pair", "Launch with BREATH-THIEFS LOOM for contrast + related shadow motifs."]
      ]
    },
    loom: {
      key: "loom",
      pageSlug: "breath-thiefs-loom",
      basePath: "../THE BREATH-THIEFS LOOM/",
      label: "Breath-Thiefs Loom",
      subtitle: "Ancestral code / curfew grooves / spectral city transmissions",
      accentA: "#88d3c7",
      accentB: "#d3b380",
      coverImage: "../Gemini_Generated_Image_3gd4ys3gd4ys3gd4.png",
      hallKey: "loom",
      op2Key: "loom",
      op2Pair: "moto",
      files: [
        "coolradio - Ancestral Code - Sonauto.mp3",
        "coolradio - Atomic Lounge Extraction - Sonauto.mp3",
        "coolradio - Currency of Breath - Sonauto.mp3",
        "coolradio - Curfew Lifted - Sonauto.mp3",
        "coolradio - Curfew at the Grand Hotel - Sonauto.mp3",
        "coolradio - Mid-week Epiphany - Sonauto.mp3",
        "coolradio - Mutated Grid Ancestry - Sonauto.mp3",
        "coolradio - Radical Joy - Sonauto.mp3",
        "coolradio - Ritual Groove Transmission - Sonauto.mp3",
        "coolradio - Smile Through the Static - Sonauto.mp3",
        "coolradio - Subterranean Shadow - Sonauto.mp3",
        "coolradio - Tezeta Cathedral - Sonauto.mp3",
        "coolradio - The Breath-Thief's Loom - Sonauto.mp3",
        "coolradio - The Deacon's Shadow - Sonauto.mp3",
        "coolradio - The Horizon Stares Back - Sonauto.mp3"
      ],
      notes: [
        ["Mode", "Curfew-night circuitry / ancestral code / spectral rhythm journalism"],
        ["Use", "Send this page as the album object, use Hall for track-by-track shields."],
        ["OP2 Pair", "Launch with MOTO for industrial drift against the ancestral grid."]
      ]
    },
    moto: {
      key: "moto",
      pageSlug: "moto",
      basePath: "../MOTO/",
      label: "MOTO",
      subtitle: "Warehouse drones / shrine banjos / symmetry breaks",
      accentA: "#9ea5ff",
      accentB: "#f0a963",
      coverImage: "../MOTO.png",
      hallKey: "moto",
      op2Key: "moto",
      op2Pair: "loom",
      files: [
        "coolradio - Banjo in the Shrine - Sonauto.mp3",
        "coolradio - Bati Warehouse Drone - Sonauto.mp3",
        "coolradio - Cumbia Addis - Sonauto.mp3",
        "coolradio - Future Nostalgia Slowburn - Sonauto.mp3",
        "coolradio - Linear Living (Keep It Calm) - Sonauto.mp3",
        "coolradio - Sacred Nostalgia - Sonauto.mp3",
        "coolradio - Smile for the Camera - Sonauto.mp3",
        "coolradio - Soft Focus Shift - Sonauto.mp3",
        "coolradio - Sub Gravity Pulse - Sonauto.mp3",
        "coolradio - Symmetry Break - Sonauto.mp3",
        "coolradio - The Loom Floor Lament - Sonauto.mp3"
      ],
      notes: [
        ["Mode", "Warehouse chamber music / diaspora loops / camera-smile drift"],
        ["Use", "Works as a standalone sendable page and as a launchpad into the Hall + OP2."],
        ["OP2 Pair", "Launch with BREATH-THIEFS LOOM for the current default spectral pairing."]
      ]
    },
    mitte: {
      key: "mitte",
      pageSlug: "geometric-ghosts-of-mitte",
      basePath: "../GEOMETRIC GHOSTS OF MITTE/",
      label: "GEOMETRIC GHOSTS OF MITTE",
      subtitle: "Frog radio / geometric noir / U-Bahn ghost transmissions",
      accentA: "#7ee3c3",
      accentB: "#f7b96e",
      coverImage: "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_ypb49dypb49dypb4.png",
      trackArtByIndex: MITTE_TRACK_ART_BY_INDEX,
      defaultTrackArt: "../GEOMETRIC GHOSTS OF MITTE/Gemini_Generated_Image_ypb49dypb49dypb4.png",
      hallKey: "mitte",
      op2Key: "mitte",
      op2Pair: "elephant",
      files: [
        "Geometric Ghosts of Mitte - 192 kbps Ghost - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Assembly Line Ritual - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Berlin Static - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Circuit Board Melancholy - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Dorian Decay - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Furin Kazan (The Stratagem) - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Glitch-Hop Geometry - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Market Differentiation - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Market Sacrifice - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Network of Nodes - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Operating Tracks (2001-2003 Archive) - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Orpheus in the U-Bahn - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Pizzicato Flux - Sonauto.mp3",
        "Geometric Ghosts of Mitte - Submerged Frequencies - Sonauto.mp3",
        "Geometric Ghosts of Mitte - The Break-Even Point - Sonauto.mp3",
        "Geometric Ghosts of Mitte - The Deepest Case - Sonauto.mp3",
        "Geometric Ghosts of Mitte - The U-Bahn Archive - Sonauto.mp3",
        "Geometric Ghosts of Mitte - U-Bahn Bokeh - Sonauto.mp3",
        "Geometric Ghosts of Mitte - U-Bahn Geometry - Sonauto.mp3"
      ],
      notes: [
        ["Mode", "Geometric ghostline / frog signal / Berlin transit noir"],
        ["Use", "Send as album object; each track has a direct song URL for debate and share loops."],
        ["OP2 Pair", "Launch with STOCHASTIC ELEPHANT for bright forensic contrast."]
      ]
    },
    river: {
      key: "river",
      pageSlug: "river-bank-waiting",
      basePath: "../RIVER BANK WAITING/",
      label: "RIVER BANK WAITING",
      subtitle: "Marsh dogs / porch light drift / riverbank summer circuitry",
      accentA: "#7bd6b2",
      accentB: "#f0bf72",
      coverImage: "../RIVER BANK WAITING/Gemini_Generated_Image_yd7tn1yd7tn1yd7t.png",
      defaultTrackArt: "../RIVER BANK WAITING/Gemini_Generated_Image_ngrdxdngrdxdngrd.png",
      hallKey: "river",
      op2Key: "river",
      op2Pair: "loom",
      files: [
        "River Bank Waiting - Porch Light Pups - Sonauto.ogg",
        "River Bank Waiting - F.D.T. (Frog Dragonfly Turtle) - Sonauto.ogg",
        "River Bank Waiting - Streetlight Spiritual - Sonauto.ogg",
        "River Bank Waiting - Best in the World - Sonauto.ogg",
        "River Bank Waiting - Dunes and Dogs - Sonauto.ogg",
        "River Bank Waiting - Gold on the Groove - Sonauto.ogg",
        "River Bank Waiting - Golden Mesh - Sonauto.ogg",
        "River Bank Waiting - Marsh Light Inversions - Sonauto.ogg",
        "River Bank Waiting - Pages and Strings - Sonauto.ogg",
        "River Bank Waiting - Pawleys Island Breakout - Sonauto.ogg",
        "River Bank Waiting - Pawleys Morning - Sonauto.ogg",
        "River Bank Waiting - Resin Crown - Sonauto.ogg",
        "River Bank Waiting - Spartina Sway - Sonauto.ogg",
        "River Bank Waiting - The Dogs Are Sleeping Now - Sonauto.ogg",
        "River Bank Waiting - The Highlife Glitch - Sonauto.ogg",
        "River Bank Waiting - The Morning Bark - Sonauto.ogg",
        "River Bank Waiting - The Mutt on the Marsh - Sonauto.ogg",
        "River Bank Waiting - The Pastiche of Super Dad - Sonauto.ogg",
        "River Bank Waiting - The Swamp Dog Jam - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Marsh shimmer / porch-light rhythm / dog-bark ghost pop"],
        ["Use", "Standalone album page for direct sharing, with Hall + song-page routes intact."],
        ["OP2 Pair", "Launch with BREATH-THIEFS LOOM for warm nocturne contrast."]
      ]
    },
    crossroads: {
      key: "crossroads",
      pageSlug: "crossroads-and-crown",
      basePath: "../CROSSROADS AND CROWN/",
      label: "CROSSROADS AND CROWN",
      subtitle: "Cross-city circuit hymns / crown dust / late-hour testimony",
      accentA: "#d78b44",
      accentB: "#d8d1a9",
      coverImage: "../CROSSROADS AND CROWN/Gemini_Generated_Image_yfnouuyfnouuyfno.png",
      defaultTrackArt: "../CROSSROADS AND CROWN/Gemini_Generated_Image_k4pq3ak4pq3ak4pq.png",
      hallKey: "crossroads",
      op2Key: "crossroads",
      op2Pair: "river",
      files: [
        "Canyon Fog and Silver Strings - The High Lonesome Circuit - Sonauto.ogg",
        "Chiptune Crossroads - Brooklyn Trinity Soul - Sonauto.ogg",
        "Chiptune Crossroads - Flatbush Breeze - Sonauto.ogg",
        "Chiptune Crossroads - Fourteenth Street Loop - Sonauto.ogg",
        "Chiptune Crossroads - Manifest Thermal Flow - Sonauto.ogg",
        "Chiptune Crossroads - Shaolin Shadowboxin' - Sonauto.ogg",
        "Chiptune Crossroads - Sidewalk Testimony - Sonauto.ogg",
        "Chiptune Crossroads - Spiral Parallel Soul - Sonauto.ogg",
        "Chiptune Crossroads - Vinyl Static Alchemy - Sonauto.ogg",
        "Crown On - Crown of Gold - Sonauto.ogg",
        "Crown On - Mogoya Spirit - Sonauto.ogg",
        "Crown On - Pews to the Plains - Sonauto.ogg",
        "Crown On - The Baltic Chill - Sonauto.ogg",
        "Crown On - Third Ward Dub - Sonauto.ogg",
        "Crown On - Wassoulou Crown - Sonauto.ogg",
        "Piassa State of Mind - Butter on the Wire - Sonauto.ogg",
        "Piassa State of Mind - Decolonial Stained Glass - Sonauto.ogg",
        "Piassa State of Mind - Midnight in Piassa - Sonauto.ogg",
        "Piassa State of Mind - Red Dirt Reel - Sonauto.ogg",
        "Remix of The Burn of Being - The Burn of Being - Sonauto.ogg",
        "The Sad God - Divine Melancholy - Sonauto.ogg",
        "The Sad God - Marble Run - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Cross-city relay / crown dust / Addis-Brooklyn after-hours circuitry"],
        ["Use", "Standalone album page, shield hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with RIVER BANK WAITING for the current contrast deck."]
      ]
    },
    solar: {
      key: "solar",
      pageSlug: "solar-reveries",
      basePath: "../SOLAR REVERIES/",
      label: "SOLAR REVERIES",
      subtitle: "Afro-funk brass / solar circuit glow / pocket-orchestra testimony",
      accentA: "#f29f38",
      accentB: "#f0d98a",
      coverImage: "../SOLAR REVERIES/Gemini_Generated_Image_vou0d0vou0d0vou0.png",
      defaultTrackArt: "../SOLAR REVERIES/Gemini_Generated_Image_vou0d0vou0d0vou0.png",
      hallKey: "solar",
      op2Key: "solar",
      op2Pair: "crossroads",
      files: [
        "The D.C. Pocket & Afro-Funk - Africa Speaks, America Answers - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Concrete Jungle Highlife - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Funky Butt Stomp - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Golden Coast Anthem - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Grief is a Loop - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Heavy Heavy Heavy - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Heavy on the One - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Lomé to the District - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Palomar Pulse - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Plunger Mute Wail - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Sophiatown Sunset - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - Thames Side Shadow - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The Afro-Cubist's Dream - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The Big Noise of Storyville - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The Coal Train Cry - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The King of Storyville - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The King of Storyville - Sonauto (1).ogg",
        "The D.C. Pocket & Afro-Funk - The Lomé Connection - Sonauto.ogg",
        "The D.C. Pocket & Afro-Funk - The Talking Drum Protocol - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Sun-baked brass relay / pocket-funk locomotion / transatlantic groove signal"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CROSSROADS AND CROWN for bright late-hour contrast."]
      ]
    },
    jukebox: {
      key: "jukebox",
      pageSlug: "jukebox-time-collapse",
      basePath: "../JUKEBOX TIME COLLAPSE/",
      label: "JUKEBOX TIME COLLAPSE",
      subtitle: "Dust-road shuffle / feral sermon blues / jukebox ruin glow",
      accentA: "#d57a39",
      accentB: "#f0c58a",
      coverImage: "../JUKEBOX TIME COLLAPSE/ChatGPT Image Mar 18, 2026, 08_40_37 PM.png",
      defaultTrackArt: "../JUKEBOX TIME COLLAPSE/ChatGPT Image Mar 18, 2026, 08_45_05 PM.png",
      hallKey: "jukebox",
      op2Key: "jukebox",
      op2Pair: "solar",
      files: [
        "Jukebox Time Collapse - Baptism of Fire Shuffle - Sonauto.ogg",
        "Jukebox Time Collapse - Iron and Clay - Sonauto.ogg",
        "Jukebox Time Collapse - Moonlit Feral Blues - Sonauto.ogg",
        "Jukebox Time Collapse - Pay the Man - Sonauto.ogg",
        "Jukebox Time Collapse - Pearline's Warning - Sonauto.ogg",
        "Jukebox Time Collapse - Sunbaked Field Chant - Sonauto.ogg",
        "Jukebox Time Collapse - The Long Walk Out - Sonauto.ogg",
        "Jukebox Time Collapse - The Pale Moon is Hungry - Sonauto.ogg",
        "Jukebox Time Collapse - The Pastor's Slide - Sonauto.ogg",
        "Jukebox Time Collapse - The Pines Are Hungry - Sonauto.ogg",
        "Jukebox Time Collapse - The Vampire Jig - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Feral jukebox relay / dust-road gospel / Southern ruin shuffle"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with SOLAR REVERIES for a hot/cold contrast deck."]
      ]
    },
    cyber: {
      key: "cyber",
      pageSlug: "cybernetic-winter",
      basePath: "../CYBERNETIC WINTER/",
      label: "CYBERNETIC WINTER",
      subtitle: "Cold machine hymns / hearth logic / weather-coded drift",
      accentA: "#7bb9dd",
      accentB: "#d9edf6",
      coverImage: "../CYBERNETIC WINTER/Gemini_Generated_Image_hds679hds679hds6.png",
      defaultTrackArt: "../CYBERNETIC WINTER/Gemini_Generated_Image_hds679hds679hds6.png",
      hallKey: "cyber",
      op2Key: "cyber",
      op2Pair: "jukebox",
      files: [
        "The Cybernetic Winter - Auditable Drift - Sonauto.ogg",
        "The Cybernetic Winter - Blue Heat Clicking - Sonauto.ogg",
        "The Cybernetic Winter - Breath Shelter Signal - Sonauto.ogg",
        "The Cybernetic Winter - Copper Ticking Slow - Sonauto.ogg",
        "The Cybernetic Winter - Crystal Syntax - Sonauto.ogg",
        "The Cybernetic Winter - Felt and Frost - Sonauto.ogg",
        "The Cybernetic Winter - Fire Built in Winter - Sonauto.ogg",
        "The Cybernetic Winter - Humble Intelligence - Sonauto.ogg",
        "The Cybernetic Winter - Interstellar Signal - Sonauto.ogg",
        "The Cybernetic Winter - Iron Glass Reflecting - Sonauto.ogg",
        "The Cybernetic Winter - Leash Made of Wishes - Sonauto.ogg",
        "The Cybernetic Winter - Logic Feedback - Sonauto.ogg",
        "The Cybernetic Winter - Paper Roof - Sonauto.ogg",
        "The Cybernetic Winter - Probability Rain - Sonauto.ogg",
        "The Cybernetic Winter - Survival Fire - Sonauto.ogg",
        "The Cybernetic Winter - The Animal Fire - Sonauto.ogg",
        "The Cybernetic Winter - The Beast in the Bolt - Sonauto.ogg",
        "The Cybernetic Winter - The Burn of Being - Sonauto.ogg",
        "The Cybernetic Winter - The Cold Reality - Sonauto.ogg",
        "The Cybernetic Winter - The Cybernetic Hearth - Sonauto.ogg",
        "The Cybernetic Winter - The Hard Truth of Winter - Sonauto.ogg",
        "The Cybernetic Winter - The Hybrid Fence - Sonauto.ogg",
        "The Cybernetic Winter - The Leash and Weather - Sonauto.ogg",
        "The Cybernetic Winter - The Shelter of Words - Sonauto.ogg",
        "The Cybernetic Winter - The Shivering Machine - Sonauto.ogg",
        "The Cybernetic Winter - The Tool We Built - Sonauto.ogg",
        "The Cybernetic Winter - Wood and Ash Logic - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Winter engine relay / synthetic hearth glow / shelter-code testimony"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with JUKEBOX TIME COLLAPSE for a cold/ember contrast deck."]
      ]
    },
    ghost: {
      key: "ghost",
      pageSlug: "ghost-in-the-wires",
      basePath: "../GHOST IN THE WIRES/",
      label: "GHOST IN THE WIRES",
      subtitle: "Azmari circuitry / ancestral machine critique / highland signal resistance",
      accentA: "#8bd2ff",
      accentB: "#f0d36c",
      coverImage: "../GHOST IN THE WIRES/Gemini_Generated_Image_ljagjwljagjwljag.jpeg",
      defaultTrackArt: "../GHOST IN THE WIRES/Gemini_Generated_Image_l9y4qjl9y4qjl9y4.jpeg",
      hallKey: "ghost",
      op2Key: "ghost",
      op2Pair: "maquina",
      files: [
        "Ghost in the Wires - Ancestral Fire (ጥንታዊ እሳት) - Sonauto.ogg",
        "Ghost in the Wires - Blood of the Highlands - Sonauto.ogg",
        "Ghost in the Wires - Bone Over Silicon - Sonauto.ogg",
        "Ghost in the Wires - Broken Code Over Adwa - Sonauto.ogg",
        "Ghost in the Wires - Burn the Excuse - Sonauto.ogg",
        "Ghost in the Wires - Cheb Cheb (The Machine Bows) - Sonauto.ogg",
        "Ghost in the Wires - Coded Gaze Resistance - Sonauto.ogg",
        "Ghost in the Wires - Frictionless Ghost - Sonauto.ogg",
        "Ghost in the Wires - GPU Azmari - Sonauto.ogg",
        "Ghost in the Wires - GPU Azmari Flow - Sonauto.ogg",
        "Ghost in the Wires - Gojo Freestyle - Sonauto.ogg",
        "Ghost in the Wires - Nigat Chora (Morning Ray) - Sonauto.ogg",
        "Ghost in the Wires - Sile Milach (The Sharp Blade) - Sonauto.ogg",
        "Ghost in the Wires - Tetris at Arat Kilo (አራት ኪሎ ላይ ተትሪስ) - Sonauto.ogg",
        "Ghost in the Wires - The Bati Mirror - Sonauto.ogg",
        "Ghost in the Wires - The Frictionless Mirror - Sonauto.ogg",
        "Ghost in the Wires - The Human Cry - Sonauto.ogg",
        "Ghost in the Wires - The Struggle of Memory and Sweat - Sonauto.ogg",
        "Ghost in the Wires - መደበቂያው ጠፋ (Missing Hiding Place) - Sonauto.ogg",
        "Ghost in the Wires - ሲሊኮን እና አፈር (Silicon and Soil) - Sonauto.ogg",
        "Ghost in the Wires - ትግል የሌለው ህይወት (Life Without Struggle) - Sonauto.ogg",
        "Ghost in the Wires - አይ ማሽን አትመካ (Machine's Reflection) - Sonauto.ogg",
        "Ghost in the Wires - አፈር እና ብረት (Dirt and Iron) - Sonauto.ogg",
        "Ghost in the Wires - ዝምታ ባሻገር (Beyond the Silence) - Sonauto.ogg",
        "Ghost in the Wires - የሰም ሻማ (The Wax Candle) - Sonauto.ogg",
        "Ghost in the Wires - የሳንኮፋ ሪትም (Sankofa Rhythm) - Sonauto.ogg",
        "Ghost in the Wires - የሳንኮፋ ዑደት (Sankofa Circuit) - Sonauto.ogg",
        "Ghost in the Wires - የሳንኮፋ ዑደት (The Sankofa Circuit) - Sonauto.ogg",
        "Ghost in the Wires - የሳንኮፋ ዑደት ፩ - Sonauto.ogg",
        "Ghost in the Wires - የቀንበር ቀመር (Equation of Yoke) - Sonauto.ogg",
        "Ghost in the Wires - የቃል ኪዳን መረብ (The Covenant Web) - Sonauto.ogg",
        "Ghost in the Wires - የብረት በሬ (Metal Bull) - Sonauto.ogg",
        "Ghost in the Wires - የብረት በሬ ሪትም (Iron Ox Rhythm) - Sonauto.ogg",
        "Ghost in the Wires - የብረት በሬ እና የአራኪስ አሸዋ (Iron Bull) - Sonauto.ogg",
        "Ghost in the Wires - የነፃነት አየር (Air of Freedom) - Sonauto.ogg",
        "Ghost in the Wires - የኔት-ወርቅ (My Gold Network) - Sonauto.ogg",
        "Ghost in the Wires - የንጋት ኮከብ (Morning Star) - Sonauto.ogg",
        "Ghost in the Wires - የአዝማሪው ፌዝ (The Bard's Jest) - Sonauto.ogg",
        "Ghost in the Wires - የአጥንት ጥንካሬ (Strength of Bone) - Sonauto.ogg",
        "Ghost in the Wires - የአፓላቺያን ቅኔ (Appalachian Qene) - Sonauto.ogg",
        "Ghost in the Wires - የዘመን ሽግግር (The Shift) - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Azmari circuitry / ancestral machine critique / highland signal resistance"],
        ["Art", "Two-image album object: cover and default track visual alternate through the manifest."],
        ["OP2 Pair", "Launch with MÁQUINA DE GUERRA for signal-resistance contrast."]
      ]
    },
    neon: {
      key: "neon",
      pageSlug: "neon-puddles",
      basePath: "../NEON PUDDLES/",
      label: "NEON PUDDLES",
      subtitle: "Night-bus sonar / abyssal industrial drift / rain-lit pressure rituals",
      accentA: "#39f5e9",
      accentB: "#ff4fd8",
      coverImage: "../NEON PUDDLES/Gemini_Generated_Image_45dd9t45dd9t45dd.jpeg",
      defaultTrackArt: "../NEON PUDDLES/Gemini_Generated_Image_7y5wmb7y5wmb7y5w.jpeg",
      hallKey: "neon",
      op2Key: "neon",
      op2Pair: "cyber",
      files: [
        "Neon Puddles (Night Bus Edit) - Abyssal Decay (Iron Lung) - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Abyssal Sonar Station - Sonauto (1).ogg",
        "Neon Puddles (Night Bus Edit) - Abyssal Sonar Station - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Abyssal Transcendence - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Abyssal Transmission - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Diesel and Shale - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Farewell to the Quay - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Industrial Catharsis - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Pressure Hull Ritual - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Scavenger's Wake - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Shamanic Precision - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Caretaker's Sonar - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Diesel-Fumed Ghost - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Leviathan's Ascent - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Shamanic Abyss - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Steel Ribs of the Mariana - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Through the Heavy Fog - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Vanguard at Sunrise - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Night-bus sonar / neon rain pressure / abyssal industrial rituals"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CYBERNETIC WINTER for cold machine contrast."]
      ]
    },
    nightbus: {
      key: "nightbus",
      pageSlug: "night-bus",
      basePath: "../NEON PUDDLES/night bus/",
      label: "NIGHT BUS",
      subtitle: "Wet-console dispatches / crush-depth lounge signal / phosphor transit logs",
      accentA: "#52e3ff",
      accentB: "#d95cff",
      coverImage: "../NEON PUDDLES/Gemini_Generated_Image_45dd9t45dd9t45dd.jpeg",
      defaultTrackArt: "../NEON PUDDLES/Gemini_Generated_Image_7y5wmb7y5wmb7y5w.jpeg",
      hallKey: "nightbus",
      op2Key: "nightbus",
      op2Pair: "neon",
      files: [
        "Neon Puddles (Night Bus Edit) - Abyssal Decay (Iron Lung) - Sonauto (1).ogg",
        "Neon Puddles (Night Bus Edit) - Cavitation Point - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Command Decent - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Iron Heart’s Last Breath - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Phosphor Trace - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Phosphor Waveform Log - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Receiving Station 404 - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Saltwater Static (The Last Shanty) - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - Sonar Cyan Longing - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Crush Depth Elegy - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Diesel-Fumed Ghost - Sonauto (1).ogg",
        "Neon Puddles (Night Bus Edit) - The Flooded Room - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Fragile Iron Ghost - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Long Descent (Memory Rot) - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Lounge at Crush Depth - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Paper Log Oscillation - Sonauto.ogg",
        "Neon Puddles (Night Bus Edit) - The Wet Console - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Wet-console transit / crush-depth lounge signal / phosphor log drift"],
        ["Use", "Standalone album page, hall route, and direct song-page links for the night bus set."],
        ["OP2 Pair", "Launch with NEON PUDDLES for the full split-catalog deck."]
      ]
    },
    mallground: {
      key: "mallground",
      pageSlug: "mall-patchworld-ingest-ground",
      basePath: "../MALL PATCHWORLD/",
      label: "MALL PATCHWORLD INGEST (ground)",
      subtitle: "Ground level / atrium systems / food-court forensic memory",
      accentA: "#7df2c8",
      accentB: "#f4c95d",
      coverImage: "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_24_03 AM.png",
      trackArtByIndex: MALL_GROUND_TRACK_ART_BY_INDEX,
      defaultTrackArt: "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_24_03 AM.png",
      hallKey: "mallground",
      op2Key: "mallground",
      op2Pair: "mallmezzanine",
      files: [
        "Mall Patchworld Ingest - Ball Pit Geology - Sonauto.ogg",
        "Mall Patchworld Ingest - Blackout Return - Sonauto.ogg",
        "Mall Patchworld Ingest - Cart Nomads (Kiosk Anthem) - Sonauto.ogg",
        "Mall Patchworld Ingest - Catalog Mind - Sonauto.ogg",
        "Mall Patchworld Ingest - Childhood Ruin Collapse - Sonauto.ogg",
        "Mall Patchworld Ingest - Corridor Divided by Moving Air - Sonauto.ogg",
        "Mall Patchworld Ingest - Corridor Trade Route - Sonauto.ogg",
        "Mall Patchworld Ingest - Deep Friars _ MallNet Fragment A1 - Sonauto.ogg",
        "Mall Patchworld Ingest - Detached Personhood Archive - Sonauto.ogg",
        "Mall Patchworld Ingest - Docket of Returns - Sonauto.ogg",
        "Mall Patchworld Ingest - Door Sensor Rite (The Threshold Opens) - Sonauto.ogg",
        "Mall Patchworld Ingest - Duct Resonance Map - Sonauto.ogg",
        "Mall Patchworld Ingest - Failed Device Lullaby - Sonauto.ogg",
        "Mall Patchworld Ingest - Food Court Games - Sonauto.ogg",
        "Mall Patchworld Ingest - Food-Court Catacombs - Sonauto.ogg",
        "Mall Patchworld Ingest - Forensic Playback_ Sector 4 - Sonauto.ogg",
        "Mall Patchworld Ingest - Governance of the Tray - Sonauto.ogg",
        "Mall Patchworld Ingest - Hidden Systems (Infra-Bass Edit) - Sonauto.ogg",
        "Mall Patchworld Ingest - INDEXED EVIDENCE 120 - Sonauto.ogg",
        "Mall Patchworld Ingest - Inside the Optical Store - Sonauto.ogg",
        "Mall Patchworld Ingest - Internal Currency Arithmetic - Sonauto.ogg",
        "Mall Patchworld Ingest - Kiosk Republics - Sonauto.ogg",
        "Mall Patchworld Ingest - Level Two Clearance - Sonauto.ogg",
        "Mall Patchworld Ingest - Line of Appeal - Sonauto.ogg",
        "Mall Patchworld Ingest - Loading Dock Stage - Sonauto.ogg",
        "Mall Patchworld Ingest - Lost Object Choir (SRC077) - Sonauto.ogg",
        "Mall Patchworld Ingest - MallNet Paradise System - Sonauto.ogg"
      ],
      notes: [
        ["Level", "Ground"],
        ["Mode", "Atrium systems / food-court ecology / catalog mind"],
        ["Art", "Four-image song cycle across the ground track list"],
        ["OP2 Pair", "Launch with MALL PATCHWORLD INGEST (mezzanine) for the full two-level deck."]
      ]
    },
    mallmezzanine: {
      key: "mallmezzanine",
      pageSlug: "mall-patchworld-ingest-mezzanine",
      basePath: "../MALL PATCHWORLD/",
      label: "MALL PATCHWORLD INGEST (mezzanine)",
      subtitle: "Mezzanine level / mannequin states / security dossier glow",
      accentA: "#9ad7ff",
      accentB: "#ffcf6e",
      coverImage: "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_25_46 AM.png",
      trackArtByIndex: MALL_MEZZANINE_TRACK_ART_BY_INDEX,
      defaultTrackArt: "../MALL PATCHWORLD/ChatGPT Image Apr 29, 2026, 05_25_46 AM.png",
      hallKey: "mallmezzanine",
      op2Key: "mallmezzanine",
      op2Pair: "mallground",
      files: [
        "Mall Patchworld Ingest - Mannequin Body - Sonauto.ogg",
        "Mall Patchworld Ingest - Mattress Hierarchy - Sonauto.ogg",
        "Mall Patchworld Ingest - Metabolic Fryer - Sonauto.ogg",
        "Mall Patchworld Ingest - Modular Personhood - Sonauto.ogg",
        "Mall Patchworld Ingest - Name Tag Self - Sonauto.ogg",
        "Mall Patchworld Ingest - Panopticon Retail - Sonauto.ogg",
        "Mall Patchworld Ingest - Playground CCTV - Sonauto.ogg",
        "Mall Patchworld Ingest - Pressure Architecture - Sonauto.ogg",
        "Mall Patchworld Ingest - Project Panopticon (Field Study) - Sonauto.ogg",
        "Mall Patchworld Ingest - Republic of Pose - Sonauto.ogg",
        "Mall Patchworld Ingest - Retail Ecology (Artifact 08) - Sonauto.ogg",
        "Mall Patchworld Ingest - Retail Jargon Drift - Sonauto.ogg",
        "Mall Patchworld Ingest - Retail Time Ritual - Sonauto.ogg",
        "Mall Patchworld Ingest - SEALED STOCKROOM RECOVERY - Sonauto.ogg",
        "Mall Patchworld Ingest - SKU Pilgrimage - Sonauto.ogg",
        "Mall Patchworld Ingest - Search Team Echoes - Sonauto.ogg",
        "Mall Patchworld Ingest - Sears Wastes Reject - Sonauto.ogg",
        "Mall Patchworld Ingest - Security Office Dossier - Sonauto.ogg",
        "Mall Patchworld Ingest - Security Protocol 001-120 - Sonauto.ogg",
        "Mall Patchworld Ingest - Store Credit Math - Sonauto.ogg",
        "Mall Patchworld Ingest - Super Saver Bloom - Sonauto.ogg",
        "Mall Patchworld Ingest - Survival Taxonomy - Sonauto.ogg",
        "Mall Patchworld Ingest - The Atrium Covenant - Sonauto.ogg",
        "Mall Patchworld Ingest - The Semantic Markdown - Sonauto.ogg",
        "Mall Patchworld Ingest - Upper Macy Aura - Sonauto.ogg",
        "Mall Patchworld Ingest - Vent Drift Navigation - Sonauto.ogg",
        "Mall Patchworld Ingest - Warranty Medicine - Sonauto.ogg"
      ],
      notes: [
        ["Level", "Mezzanine"],
        ["Mode", "Mannequin states / security dossier / warranty medicine"],
        ["Art", "Four-image song cycle across the mezzanine track list"],
        ["OP2 Pair", "Launch with MALL PATCHWORLD INGEST (ground) for the full two-level deck."]
      ]
    },
    noservice: {
      key: "noservice",
      pageSlug: "no-service",
      basePath: "../NO SERVICE/",
      label: "NO SERVICE",
      subtitle: "Port-out panic / zero-bar testimony / regulatory heat",
      accentA: "#f1684b",
      accentB: "#f0d37f",
      coverImage: "../NO SERVICE/Gemini_Generated_Image_g7u7pzg7u7pzg7u7.png",
      defaultTrackArt: "../NO SERVICE/Gemini_Generated_Image_g7u7pzg7u7pzg7u7.png",
      hallKey: "noservice",
      op2Key: "noservice",
      op2Pair: "cyber",
      files: [
        "Clinical Heat - Port-Out Purgatory - Sonauto.ogg",
        "Clinical Heat - 84 Point 8 (Rudeboy Prompt) - Sonauto.ogg",
        "Clinical Heat - Chatbot Wahala - Sonauto.ogg",
        "Clinical Heat - Crowned at C5 - Sonauto.ogg",
        "Clinical Heat - Dead Dial Tone (The Hostage) - Sonauto.ogg",
        "Clinical Heat - Honey on the Tongue - Sonauto.ogg",
        "Clinical Heat - Ibadan To Island - Sonauto.ogg",
        "Clinical Heat - Nuclear Option (The Paper Trail) - Sonauto.ogg",
        "Clinical Heat - Port-Out Prisoner - Sonauto.ogg",
        "Clinical Heat - Port-Out Ransom - Sonauto.ogg",
        "Clinical Heat - Porting Out Horror - Sonauto.ogg",
        "Clinical Heat - Regulatory Hammer - Sonauto.ogg",
        "Clinical Heat - The Digital Purgatory - Sonauto.ogg",
        "Clinical Heat - The Healer's Highlife - Sonauto.ogg",
        "Clinical Heat - The Port-Out Hostage - Sonauto.ogg",
        "Clinical Heat - Weaponized Incompetence - Sonauto.ogg",
        "Clinical Heat - Zero Bars - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Network-failure relay / port-out hostage pressure / scorched service noir"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CYBERNETIC WINTER for a dead-signal contrast deck."]
      ]
    },
    clinical: {
      key: "clinical",
      pageSlug: "clinical-heat",
      basePath: "../NO SERVICE/",
      label: "CLINICAL HEAT",
      subtitle: "Carrier scam pop / hotline rupture / service-failure hooks",
      accentA: "#f59754",
      accentB: "#f0d37f",
      coverImage: "../NO SERVICE/ChatGPT Image Mar 18, 2026, 11_33_04 PM.png",
      defaultTrackArt: "../NO SERVICE/ChatGPT Image Mar 18, 2026, 11_36_47 PM.png",
      hallKey: "clinical",
      op2Key: "clinical",
      op2Pair: "noservice",
      files: [
        "Lyca_Stress_Me.mp3",
        "Lyca_Wahala.mp3",
        "Port_Out_Trap.mp3",
        "Service_No_Be_Scam.mp3",
        "System_Error_Call_Failed.mp3",
        "Virtual_Network_Operator.mp3"
      ],
      notes: [
        ["Mode", "Service-collapse pop / hotline panic / telecom pressure hooks"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with NO SERVICE for the full split-catalog deck."]
      ]
    },
    cathedral: {
      key: "cathedral",
      pageSlug: "cathedral-of-iv-drips",
      basePath: "../CATHEDRAL OF IV DRIPS/",
      label: "CATHEDRAL OF IV DRIPS",
      subtitle: "IV-lit basilicas / stained data ritual / ledger-crack sanctimony",
      accentA: "#78c4e1",
      accentB: "#e5c26f",
      coverImage: "../CATHEDRAL OF IV DRIPS/Gemini_Generated_Image_guewwdguewwdguew.png",
      defaultTrackArt: "../CATHEDRAL OF IV DRIPS/Gemini_Generated_Image_o8mf3ho8mf3ho8mf.png",
      hallKey: "cathedral",
      op2Key: "cathedral",
      op2Pair: "clinical",
      files: [
        "The Cathedral of IV Drips - Amortized Greatness - Sonauto.ogg",
        "The Cathedral of IV Drips - Chains & Whips (ft. Kendrick Lamar) - Sonauto.ogg",
        "The Cathedral of IV Drips - Chrome Skeleton - Sonauto.ogg",
        "The Cathedral of IV Drips - Data Purge - Sonauto.ogg",
        "The Cathedral of IV Drips - Inglorious Bastards - Sonauto.ogg",
        "The Cathedral of IV Drips - Iron Peak - Sonauto.ogg",
        "The Cathedral of IV Drips - Let God Sort Em Out - Sonauto.ogg",
        "The Cathedral of IV Drips - M.T.B.T.T.F. (Mike Tyson Blow To The Face) - Sonauto.ogg",
        "The Cathedral of IV Drips - Parisian Pavements - Sonauto.ogg",
        "The Cathedral of IV Drips - Sanctified Ledger - Sonauto.ogg",
        "The Cathedral of IV Drips - Stained Glass Rims - Sonauto.ogg",
        "The Cathedral of IV Drips - Structural Revolt - Sonauto.ogg",
        "The Cathedral of IV Drips - The Final Sort - Sonauto.ogg",
        "The Cathedral of IV Drips - Vatican Vigil - Sonauto.ogg",
        "The Cathedral of IV Drips - Version Control - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "IV-lit cathedral relay / sanctified ledger pressure / stained-glass menace"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CLINICAL HEAT for the cold-ward contrast deck."]
      ]
    },
    throne: {
      key: "throne",
      pageSlug: "throne-of-ash",
      basePath: "../THRONE OF ASH/",
      label: "THRONE OF ASH",
      subtitle: "Ring sermons / monochrome bruises / late-count redemption",
      accentA: "#b86a46",
      accentB: "#d7b18a",
      coverImage: "../THRONE OF ASH/Gemini_Generated_Image_.png",
      defaultTrackArt: "../THRONE OF ASH/ChatGPT Image Apr 8, 2026, 07_53_38 PM.png",
      hallKey: "throne",
      op2Key: "throne",
      op2Pair: "glass",
      files: [
        "Throne of Ash - Astronaut Gospel - Sonauto.ogg",
        "Throne of Ash - Canvas Spirit - Sonauto.ogg",
        "Throne of Ash - Desert Shadow - Sonauto.ogg",
        "Throne of Ash - Gritty Mat Struggle - Sonauto.ogg",
        "Throne of Ash - Heavyweights in the Dark - Sonauto.ogg",
        "Throne of Ash - Highs and Lows - Sonauto.ogg",
        "Throne of Ash - Monochrome Anticipation - Sonauto.ogg",
        "Throne of Ash - Monochrome Ring Redemption - Sonauto.ogg",
        "Throne of Ash - Monochrome Survival - Sonauto.ogg",
        "Throne of Ash - Punch Drunk Chaos - Sonauto.ogg",
        "Throne of Ash - Shadow Sparring - Sonauto.ogg",
        "Throne of Ash - Square Circle Soul - Sonauto.ogg",
        "Throne of Ash - The Final Count - Sonauto.ogg",
        "Throne of Ash - The King's Archive - Sonauto.ogg",
        "Throne of Ash - The Ring - Sonauto.ogg",
        "Throne of Ash - The Sunday Sparring - Sonauto.ogg",
        "Throne of Ash - This The Return - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Fight-night noir / ash-ring pressure / bruised gospel circuitry"],
        ["Use", "Standalone album page for sendable ring-noir tracks and direct share links."],
        ["OP2 Pair", "Launch with CATHEDRAL OF GLASS for bruise-and-blue-hour contrast."]
      ]
    },
    glass: {
      key: "glass",
      pageSlug: "cathedral-of-glass",
      basePath: "../CATHEDRAL OF GLASS/",
      label: "CATHEDRAL OF GLASS",
      subtitle: "Blue-hour architecture / fragile soul static / improvised glass gospel",
      accentA: "#7fcde5",
      accentB: "#e8d2a8",
      coverImage: "../CATHEDRAL OF GLASS/Gemini_Generated_Image_ (1).png",
      defaultTrackArt: "../CATHEDRAL OF GLASS/ChatGPT Image Apr 8, 2026, 07_58_48 PM.png",
      hallKey: "glass",
      op2Key: "glass",
      op2Pair: "event",
      files: [
        "Cathedral of Glass - Architect of Improvised Soul - Sonauto.ogg",
        "Cathedral of Glass - Architect of the Soul - Sonauto.ogg",
        "Cathedral of Glass - Blue Hour Architecture - Sonauto.ogg",
        "Cathedral of Glass - Blue Hour Mantras - Sonauto.ogg",
        "Cathedral of Glass - Blue Hour Porcelain - Sonauto.ogg",
        "Cathedral of Glass - Cathedral of Glass - Sonauto.ogg",
        "Cathedral of Glass - Domestic Stasis - Sonauto.ogg",
        "Cathedral of Glass - Ethereal Pleas - Sonauto.ogg",
        "Cathedral of Glass - Fragmented Gospel Stasis - Sonauto.ogg",
        "Cathedral of Glass - Glitch Gospel Architecture - Sonauto.ogg",
        "Cathedral of Glass - London Hiss - Sonauto.ogg",
        "Cathedral of Glass - Modular Stasis - Sonauto.ogg",
        "Cathedral of Glass - Spinning Plate Soul Stasis - Sonauto.ogg",
        "Cathedral of Glass - Trying Times (Fragile Balance) - Sonauto.ogg",
        "Cathedral of Glass - Tunnel Lights & Dirty Money - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Blue-hour glass hymns / fragile-balance soul / improvised architecture"],
        ["Use", "Standalone album page for porcelain-night tracks, Hall launch, and sendable song pages."],
        ["OP2 Pair", "Launch with EVENT HORIZON DISCOVERY for glass-to-void contrast."]
      ]
    },
    event: {
      key: "event",
      pageSlug: "event-horizon-discovery",
      basePath: "../EVENT HORIZON DISCOVERY/",
      label: "EVENT HORIZON DISCOVERY",
      subtitle: "Void-crossing relay / bunker-to-dunes propulsion / 2 AM steel-static",
      accentA: "#6fa7d9",
      accentB: "#f0b169",
      coverImage: "../EVENT HORIZON DISCOVERY/ChatGPT Image Apr 8, 2026, 08_01_06 PM.png",
      defaultTrackArt: "../EVENT HORIZON DISCOVERY/ChatGPT Image Apr 8, 2026, 08_00_28 PM.png",
      hallKey: "event",
      op2Key: "event",
      op2Pair: "throne",
      files: [
        "Event Horizon Discovery - Bunker to Dunes - Sonauto.ogg",
        "Event Horizon Discovery - Iron Mirage - Sonauto.ogg",
        "Event Horizon Discovery - Steel & Static — The 2 AM Express - Sonauto.ogg",
        "Event Horizon Discovery - Stratospheric Void Crossing - Sonauto.ogg",
        "Event Horizon Discovery - Vital Tether - Sonauto.ogg",
        "Event Horizon Discovery - Warehouse Sermon - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Desert relay propulsion / void-crossing synth noir / steel-static testimony"],
        ["Use", "Standalone album page for orbit-route sharing, Hall launch, and direct song-page sends."],
        ["OP2 Pair", "Launch with THRONE OF ASH for propulsion-versus-ring contrast."]
      ]
    },
    silence: {
      key: "silence",
      pageSlug: "silence-in-the-757",
      basePath: "../SILENCE IN THE 757/",
      label: "SILENCE IN THE 757",
      subtitle: "757 confessions / backseat debt noir / funeral finance drift",
      accentA: "#c98f75",
      accentB: "#e1c87a",
      coverImage: "../SILENCE IN THE 757/Gemini_Generated_Image_5fm3fz5fm3fz5fm3.png",
      defaultTrackArt: "../SILENCE IN THE 757/Gemini_Generated_Image_guewwdguewwdguew (2).png",
      hallKey: "silence",
      op2Key: "silence",
      op2Pair: "cathedral",
      files: [
        "Silence in the 757 - Distance and Devotion - Sonauto.ogg",
        "Silence in the 757 - E.B.I.T.D.A. (ft. Pharrell) - Sonauto.ogg",
        "Silence in the 757 - E.B.I.T.D.A. - Sonauto.ogg",
        "Silence in the 757 - Funeral Procession Through The Sanctuary - Sonauto.ogg",
        "Silence in the 757 - Iron Mike Blow - Sonauto.ogg",
        "Silence in the 757 - Mess as a Message - Sonauto.ogg",
        "Silence in the 757 - Re-Up Rollback - Sonauto.ogg",
        "Silence in the 757 - System Halt - Sonauto.ogg",
        "Silence in the 757 - The Abu Dhabi Debt - Sonauto.ogg",
        "Silence in the 757 - The Prime Rate Preacher - Sonauto.ogg",
        "Silence in the 757 - The Transactional Truth - Sonauto.ogg",
        "Silence in the 757 - Virginia Confessions - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "757 hush relay / funeral finance drift / confessional backseat noir"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CATHEDRAL OF IV DRIPS for the devotional-noir split deck."]
      ]
    },
    goleyakh: {
      key: "goleyakh",
      pageSlug: "gole-yakh-memory",
      basePath: "../GOLE YAKH MEMORY/",
      label: "GOLE YAKH MEMORY",
      subtitle: "Ice-flower memory / rooftop tea smoke / winter postcard radio",
      accentA: "#8bb8d6",
      accentB: "#d9c19a",
      coverImage: "../GOLE YAKH MEMORY/Gemini_Generated_Image_52klu552klu552kl.png",
      defaultTrackArt: "../GOLE YAKH MEMORY/Gemini_Generated_Image_m83fnzm83fnzm83f.png",
      hallKey: "goleyakh",
      op2Key: "goleyakh",
      op2Pair: "mitte",
      files: [
        "Gole Yakh Memory - Acetate Dreams - Sonauto.ogg",
        "Gole Yakh Memory - Anthropophagic Radio - Sonauto.ogg",
        "Gole Yakh Memory - Bare Hands and Steel Strings - Sonauto.ogg",
        "Gole Yakh Memory - Blueprint of the Soul - Sonauto.ogg",
        "Gole Yakh Memory - Crate Digging Lineage - Sonauto.ogg",
        "Gole Yakh Memory - Digital Lonesome - Sonauto.ogg",
        "Gole Yakh Memory - District Tizita - Sonauto.ogg",
        "Gole Yakh Memory - Dust on the Lens - Sonauto.ogg",
        "Gole Yakh Memory - Dusty Attic Gold - Sonauto.ogg",
        "Gole Yakh Memory - Garden of the Sun - Sonauto (1).ogg",
        "Gole Yakh Memory - Garden of the Sun - Sonauto.ogg",
        "Gole Yakh Memory - Greenhouse Groove - Sonauto.ogg",
        "Gole Yakh Memory - Hardwood Circuitry - Sonauto.ogg",
        "Gole Yakh Memory - High Register Bloom - Sonauto.ogg",
        "Gole Yakh Memory - Highland Haze - Sonauto.ogg",
        "Gole Yakh Memory - Iron in the Mud - Sonauto.ogg",
        "Gole Yakh Memory - Kinetic Tuscany - Sonauto.ogg",
        "Gole Yakh Memory - Limestone and Red Clay - Sonauto.ogg",
        "Gole Yakh Memory - Memphis Clay - Sonauto.ogg",
        "Gole Yakh Memory - Mogadishu Midnight Swirl - Sonauto.ogg",
        "Gole Yakh Memory - Pacific Thunder - Sonauto.ogg",
        "Gole Yakh Memory - Red Dirt Digital - Sonauto.ogg",
        "Gole Yakh Memory - Rooted in the Concrete - Sonauto.ogg",
        "Gole Yakh Memory - Sand and the Spree - Sonauto.ogg",
        "Gole Yakh Memory - Savannah High-Tech - Sonauto.ogg",
        "Gole Yakh Memory - Silk and Voltage - Sonauto.ogg",
        "Gole Yakh Memory - Silver Mist and Pine - Sonauto.ogg",
        "Gole Yakh Memory - Silver Song Throat - Sonauto.ogg",
        "Gole Yakh Memory - Spirit of the Harbor - Sonauto.ogg",
        "Gole Yakh Memory - Taka Heat - Sonauto.ogg",
        "Gole Yakh Memory - The Avenue Slant - Sonauto.ogg",
        "Gole Yakh Memory - The Garden Wakes - Sonauto.ogg",
        "Gole Yakh Memory - The King's Migration - Sonauto.ogg",
        "Gole Yakh Memory - The Munich Pulse - Sonauto.ogg",
        "Gole Yakh Memory - The National Theatre Ghost - Sonauto.ogg",
        "Gole Yakh Memory - The Nomad's Razor - Sonauto.ogg",
        "Gole Yakh Memory - The Samovar and the Stone - Sonauto.ogg",
        "Gole Yakh Memory - The Sinking Cradle - Sonauto.ogg",
        "Gole Yakh Memory - Tide Pulling Home - Sonauto.ogg",
        "Gole Yakh Memory - Tijuana Bloom - Sonauto.ogg",
        "Gole Yakh Memory - Top Deck Impressionism - Sonauto.ogg",
        "Gole Yakh Memory - Union Avenue Glow - Sonauto.ogg",
        "Gole Yakh Memory - Valley of the Dead Joe - Sonauto.ogg",
        "Gole Yakh Memory - Zion's Jazz-Rap Geometry - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Ice-flower memory / rooftop tea smoke / winter postcard radio"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with GEOMETRIC GHOSTS OF MITTE for a winter-ghost contrast deck."]
      ]
    },
    concreto: {
      key: "concreto",
      pageSlug: "concreto",
      basePath: "../CONCRETO y CYPHER/",
      label: "CONCRETO",
      subtitle: "Barrio blueprint rap / resistance architecture / asphalt testimony",
      accentA: "#d98b57",
      accentB: "#d7d0c0",
      coverImage: "../CONCRETO y CYPHER/ChatGPT Image Mar 19, 2026, 02_35_09 AM.png",
      defaultTrackArt: "../CONCRETO y CYPHER/ChatGPT Image Mar 19, 2026, 02_35_09 AM.png",
      hallKey: "concreto",
      op2Key: "concreto",
      op2Pair: "cypher",
      files: [
        "Concreto y Cyphers - Warriors del Norte - Sonauto.ogg",
        "Concreto y Cyphers - Unidad en el Cypher - Sonauto.ogg",
        "Concreto y Cyphers - Zapatillas en el Cemento - Sonauto.ogg",
        "Concreto y Cyphers - Sangre y Zinc - Sonauto.ogg",
        "Concreto y Cyphers - Sueño Hondureño - Sonauto.ogg",
        "Concreto y Cyphers - The Knowledge Engine - Sonauto.ogg",
        "Concreto y Cyphers - Grito de Barrio - Sonauto.ogg",
        "Concreto y Cyphers - El Muro Gris (Resistencia) - Sonauto.ogg",
        "Concreto y Cyphers - De la Calle al Aula - Sonauto.ogg",
        "Concreto y Cyphers - B-Girl en Chamelecón - Sonauto.ogg",
        "Concreto y Cyphers - Arquitectura del Síntoma - Sonauto.ogg",
        "Concreto y Cyphers - Arquitectura del Poder - Sonauto.ogg",
        "Concreto y Cyphers - Arquitectura Anti-Gris - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Barrio blueprint rap / resistance masonry / street-knowledge relay"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CYPHER MIXTAPE for the split lyric/instrumental deck."]
      ]
    },
    cypher: {
      key: "cypher",
      pageSlug: "cypher-mixtape",
      basePath: "../CONCRETO y CYPHER/",
      label: "CYPHER MIXTAPE",
      subtitle: "Instrumental concrete breaks / ancestral machine drift / cypher-floor pressure",
      accentA: "#78d7d2",
      accentB: "#f0c56f",
      coverImage: "../CONCRETO y CYPHER/ChatGPT Image Mar 19, 2026, 02_21_19 AM.png",
      defaultTrackArt: "../CONCRETO y CYPHER/ChatGPT Image Mar 19, 2026, 02_21_19 AM.png",
      hallKey: "cypher",
      op2Key: "cypher",
      op2Pair: "concreto",
      files: [
        "Concreto y Cyphers - 5 Vidas en la Plaza - Sonauto.ogg",
        "Concreto y Cyphers - Andean Cypher Break - Sonauto.ogg",
        "Concreto y Cyphers - Arquitectura Invisible_ El Override del Muro - Sonauto.ogg",
        "Concreto y Cyphers - Atributos de Poder - Sonauto.ogg",
        "Concreto y Cyphers - Clay and Iron Ritual - Sonauto.ogg",
        "Concreto y Cyphers - El Quinto Elemento (Guerrero de Barro) - Sonauto.ogg",
        "Concreto y Cyphers - Juicio en el Cypher - Sonauto.ogg",
        "Concreto y Cyphers - La Máquina de Cypher Ancestral - Sonauto.ogg",
        "Concreto y Cyphers - La Máquina de Dios (Chamelecón) - Sonauto.ogg",
        "Concreto y Cyphers - Mayan Bronx Altar - Sonauto.ogg",
        "Concreto y Cyphers - Máquina de Cypher - Sonauto.ogg",
        "Concreto y Cyphers - Máquina de Dios (God Sort 'Em Out) - Sonauto.ogg",
        "Concreto y Cyphers - Máquina de Guerra (Ritual Mix) - Sonauto.ogg",
        "Concreto y Cyphers - Máquina de Guerra_ Himno de Asfalto - Sonauto.ogg",
        "Concreto y Cyphers - Monolito del Guerrero Vidente - Sonauto.ogg",
        "Concreto y Cyphers - Resiliencia Rítmica (Del Altiplano al Bronx) - Sonauto.ogg",
        "Concreto y Cyphers - Resistencia Ancestral (92 BPM) - Sonauto.ogg",
        "Concreto y Cyphers - Stone and Concrete Spirit - Sonauto.ogg",
        "Concreto y Cyphers - The Cypher of the Andes - Sonauto.ogg",
        "Concreto y Cyphers - Trote de Cipher - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Instrumental cypher relay / concrete percussion / ancestral machine breakwork"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CONCRETO for the full split-catalog deck."]
      ]
    },
    usblegacy: {
      key: "usblegacy",
      pageSlug: "usb-legacy",
      basePath: "../USB LEGACY - FERROUS LAMENT/",
      label: "USB LEGACY",
      subtitle: "Shipyard catharsis / rust-water devotion / salvage-memory circuitry",
      accentA: "#cf6f3b",
      accentB: "#4ab7bb",
      coverImage: "../USB LEGACY - FERROUS LAMENT/usb-legacy-00.png",
      defaultTrackArt: "../USB LEGACY - FERROUS LAMENT/usb-legacy-01.png",
      hallKey: "usblegacy",
      op2Key: "usblegacy",
      op2Pair: "ferrous",
      files: [
        "USB Legacy - Iron Into Dust - Sonauto.ogg",
        "USB Legacy - Blood & Iron Debt - Sonauto.ogg",
        "USB Legacy - Chemical Ignition - Sonauto.ogg",
        "USB Legacy - Corazoncito (Stadium Love) - Sonauto.ogg",
        "USB Legacy - Extraction Ceremony - Sonauto.ogg",
        "USB Legacy - Grace Through Erosion - Sonauto.ogg",
        "USB Legacy - Hull Creak Ritual - Sonauto.ogg",
        "USB Legacy - Hull Creaks and Healing - Sonauto.ogg",
        "USB Legacy - Icaro of the Shipyard - Sonauto.ogg",
        "USB Legacy - Oceans Through Our Eyes - Sonauto.ogg",
        "USB Legacy - Óxido y Sangre (El Abrazo) - Sonauto.ogg",
        "USB Legacy - Relational Radiance - Sonauto.ogg",
        "USB Legacy - Ritual Decay - Sonauto.ogg",
        "USB Legacy - Rust and Rebirth - Sonauto.ogg",
        "USB Legacy - Rusted Rituals - Sonauto.ogg",
        "USB Legacy - Slow Motion Fire - Sonauto.ogg",
        "USB Legacy - Submerged Prayer - Sonauto.ogg",
        "USB Legacy - The A Cappella Catharsis - Sonauto.ogg",
        "USB Legacy - The Machine Finds Soul - Sonauto.ogg",
        "USB Legacy - The USB Handoff - Sonauto.ogg",
        "USB Legacy - Tribal Stadium Catharsis - Sonauto.ogg",
        "USB Legacy - Water Light Alive - Sonauto.ogg",
        "USB Legacy - Water Light Finale - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Shipyard catharsis / rust-water devotion / salvage-memory circuitry"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with FERROUS LAMENT for the split-catalog rust/abyss deck."]
      ]
    },
    ferrous: {
      key: "ferrous",
      pageSlug: "ferrous-lament",
      basePath: "../USB LEGACY - FERROUS LAMENT/",
      label: "FERROUS LAMENT",
      subtitle: "Abyssal requiems / oxidized signal prayer / rusted-airwave mourning",
      accentA: "#53c1c0",
      accentB: "#d47a49",
      coverImage: "../USB LEGACY - FERROUS LAMENT/ferrous-lament-00.png",
      defaultTrackArt: "../USB LEGACY - FERROUS LAMENT/Gemini_Generated_Image_p5m3oop5m3oop5m3.png",
      hallKey: "ferrous",
      op2Key: "ferrous",
      op2Pair: "usblegacy",
      files: [
        "Ferrous Lament - Ferrous Pressure - Sonauto.ogg",
        "Ferrous Lament - Iron Dust Falling - Sonauto.ogg",
        "Ferrous Lament - Oxide Rising - Sonauto.ogg",
        "Ferrous Lament - The Magnetic Skeleton - Sonauto.ogg",
        "Ferrous Lament - The Oxide Pulse - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Abyssal requiems / oxidized signal prayer / rusted-airwave mourning"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with USB LEGACY for the salvage-memory companion deck."]
      ]
    },
    congregation: {
      key: "congregation",
      pageSlug: "great-congregation",
      basePath: "../THE GREAT CONGREGATION/",
      label: "THE GREAT CONGREGATION",
      subtitle: "Malian pulse / fractured cathedral / crate-digger bounce",
      accentA: "#a8b882",
      accentB: "#d9c58b",
      coverImage: "../THE GREAT CONGREGATION/ChatGPT Image Apr 15, 2026, 12_53_47 AM.png",
      defaultTrackArt: "../THE GREAT CONGREGATION/Gemini_Generated_Image_ (2).png",
      hallKey: "congregation",
      op2Key: "congregation",
      op2Pair: "goleyakh",
      files: [
        "The Great Congregation - 82 BPM Blues Bash - Sonauto.ogg",
        "The Great Congregation - Bamako Midnight Dialogue - Sonauto.ogg",
        "The Great Congregation - Calyx Rhythm - Sonauto.ogg",
        "The Great Congregation - Crate Digger Bounce - Sonauto.ogg",
        "The Great Congregation - Dusty Bass Revolution - Sonauto.ogg",
        "The Great Congregation - Echoes of the Tamani - Sonauto.ogg",
        "The Great Congregation - Fractured Cathedral - Sonauto.ogg",
        "The Great Congregation - Homebound Loop - Sonauto.ogg",
        "The Great Congregation - Kitchen Prep at Dawn - Sonauto.ogg",
        "The Great Congregation - Malian Pulse - Sonauto.ogg",
        "The Great Congregation - Midnight Monitor Glow - Sonauto.ogg",
        "The Great Congregation - Rope Burns - Sonauto.ogg",
        "The Great Congregation - The Master's Zenith - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Malian pulse / fractured cathedral / crate-digger bounce"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with GOLE YAKH MEMORY for the nocturne-memory companion deck."]
      ]
    },
    maquina: {
      key: "maquina",
      pageSlug: "maquina-de-guerra",
      basePath: "../Máquina de Guerra/",
      label: "MÁQUINA DE GUERRA",
      subtitle: "Warrior-state broadcasts / desert-fire circuitry / saffron threshold pressure",
      accentA: "#ef6f2d",
      accentB: "#8a9551",
      coverImage: "../Máquina de Guerra/WhatsApp Image 2026-04-17 at 06.11.03 (3).jpeg",
      defaultTrackArt: "../Máquina de Guerra/WhatsApp Image 2026-04-17 at 06.11.03 (4).jpeg",
      hallKey: "maquina",
      op2Key: "maquina",
      op2Pair: "cypher",
      files: [
        "Máquina de Guerra - Acid Logic - Sonauto (1).ogg",
        "Máquina de Guerra - Acid Logic - Sonauto.ogg",
        "Máquina de Guerra - Across the Shore of Names - Sonauto.ogg",
        "Máquina de Guerra - Agua Bendita Trap - Sonauto.ogg",
        "Máquina de Guerra - Circuits of Grace - Sonauto.ogg",
        "Máquina de Guerra - Conditions of the Warrior - Sonauto.ogg",
        "Máquina de Guerra - Dust and Light - Sonauto.ogg",
        "Máquina de Guerra - El Acecho del Viento - Sonauto.ogg",
        "Máquina de Guerra - Fréquence Nocturne - Sonauto.ogg",
        "Máquina de Guerra - Gone with the Tide - Sonauto.ogg",
        "Máquina de Guerra - Hold Yuh Fire - Sonauto.ogg",
        "Máquina de Guerra - Holy 808s - Sonauto.ogg",
        "Máquina de Guerra - Midnight Borough FM - Sonauto.ogg",
        "Máquina de Guerra - Mountain Passing - Sonauto.ogg",
        "Máquina de Guerra - No Scatter - Sonauto.ogg",
        "Máquina de Guerra - O Caminho do Bruxo - Sonauto.ogg",
        "Máquina de Guerra - Orange Fire in the Hall - Sonauto.ogg",
        "Máquina de Guerra - Pacific Drift - Sonauto.ogg",
        "Máquina de Guerra - Rolling Wisdom Waddup - Sonauto.ogg",
        "Máquina de Guerra - Saffron Dawn Sky - Sonauto.ogg",
        "Máquina de Guerra - Selected States - Sonauto.ogg",
        "Máquina de Guerra - Silk and String - Sonauto.ogg",
        "Máquina de Guerra - Soldado da Unção - Sonauto.ogg",
        "Máquina de Guerra - Sombra do Deserto - Sonauto.ogg",
        "Máquina de Guerra - The Cost of the Breath - Sonauto.ogg",
        "Máquina de Guerra - The Loose Knot - Sonauto.ogg",
        "Máquina de Guerra - The Magnetic Head - Sonauto.ogg",
        "Máquina de Guerra - The Rotund King - Sonauto.ogg",
        "Máquina de Guerra - The Saffron Threshold - Sonauto.ogg",
        "Máquina de Guerra - The Salty Cup - Sonauto.ogg",
        "Máquina de Guerra - Valley of Dry Bones - Sonauto.ogg",
        "Máquina de Guerra - Who Sabi Hold Body - Sonauto.ogg",
        "Máquina de Guerra - המדבר מדבר - Sonauto.ogg",
        "Máquina de Guerra - اتقان المحارب (Warrior's Mastery) - Sonauto.ogg",
        "Máquina de Guerra - طريق القوة (The Path of Power) - Sonauto.ogg",
        "Máquina de Guerra - ኃይል አደን (Hunting Power) - Sonauto.ogg",
        "Máquina de Guerra - የተዋጊው ንጽህና (Warrior's Impeccability) - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Warrior-state broadcasts / desert-fire circuitry / saffron threshold pressure"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with CYPHER MIXTAPE for a militant asphalt-breaks companion deck."]
      ]
    },
    blackwater: {
      key: "blackwater",
      pageSlug: "black-water-run",
      basePath: "../BLACK WATER RUN/",
      label: "BLACK WATER RUN",
      subtitle: "Frog-noir escapes / jade seawall static / alleyway pursuit soul",
      accentA: "#61788f",
      accentB: "#d7dce0",
      coverImage: "../BLACK WATER RUN/ChatGPT Image Apr 21, 2026, 11_35_30 PM.png",
      defaultTrackArt: "../BLACK WATER RUN/ChatGPT Image Apr 21, 2026, 11_35_47 PM.png",
      hallKey: "blackwater",
      op2Key: "blackwater",
      op2Pair: "heishui",
      files: [
        "Black Water Run - A Chinese Good Man (Main Theme) - Sonauto.ogg",
        "Black Water Run - Amphibian Escape & Concrete Smoke - Sonauto.ogg",
        "Black Water Run - Amphibian Noir (The Hard Cut) - Sonauto.ogg",
        "Black Water Run - Baja Jade Night - Sonauto.ogg",
        "Black Water Run - Concrete Alley Soul - Sonauto.ogg",
        "Black Water Run - Concrete Exhale (Searchlight Halation) - Sonauto.ogg",
        "Black Water Run - Concrete Exhale - Sonauto.ogg",
        "Black Water Run - Deep Sea Monarchy - Sonauto.ogg",
        "Black Water Run - Ghost City Dynasty - Sonauto.ogg",
        "Black Water Run - Gray Alley Slow Drag - Sonauto.ogg",
        "Black Water Run - Midnight Evasion - Sonauto.ogg",
        "Black Water Run - Night Wake (Spotlight Halation) - Sonauto.ogg",
        "Black Water Run - Nylon and Jade - Sonauto.ogg",
        "Black Water Run - Ocean Palace Static - Sonauto.ogg",
        "Black Water Run - Red Lanterns over the Malecon - Sonauto.ogg",
        "Black Water Run - Static Smoke Phase - Sonauto.ogg",
        "Black Water Run - Tectonic Wake, Static Smoke - Sonauto.ogg",
        "Black Water Run - The Good Man's Jasmine Draught - Sonauto.ogg",
        "Black Water Run - The Sea To The Alleyway - Sonauto.ogg",
        "Black Water Run - The Shadow of the Alley - Sonauto.ogg",
        "Black Water Run - The Soulful Good Man (Philly Fusion) - Sonauto.ogg",
        "Black Water Run - Vinilo de Sangre y Sal - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Frog-noir escapes / jade seawall static / alleyway pursuit soul"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with 黑水奔流 for the sister-river companion deck."]
      ]
    },
    heishui: {
      key: "heishui",
      pageSlug: "hei-shui-ben-liu",
      basePath: "../黑水奔流/",
      label: "黑水奔流",
      subtitle: "Red-squall river noir / canal fugues / good-man afterimages",
      accentA: "#c64534",
      accentB: "#8ca6c6",
      coverImage: "../黑水奔流/ChatGPT Image Apr 21, 2026, 11_36_08 PM.png",
      defaultTrackArt: "../黑水奔流/ChatGPT Image Apr 21, 2026, 11_36_13 PM.png",
      hallKey: "heishui",
      op2Key: "heishui",
      op2Pair: "blackwater",
      files: [
        "Black Water Run - Chinese Good Man - Sonauto.ogg",
        "Black Water Run - Lao Li's Iron Lighter - Sonauto.ogg",
        "Black Water Run - Old Li of the Alley - Sonauto.ogg",
        "Black Water Run - The Breath of Uselessness - Sonauto.ogg",
        "Black Water Run - 中国好人 (Chinese Good Man) - Sonauto.ogg",
        "Black Water Run - 中国好人 (Good Man) - Sonauto.ogg",
        "Black Water Run - 中国好人 (The Good Man) - Sonauto.ogg",
        "Black Water Run - 因果律动 (Yinguo Rhythm) - Sonauto.ogg",
        "Black Water Run - 消散 (Dissipation) - Sonauto.ogg",
        "Black Water Run - 骏马与烟灰的叙事曲 - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Red-squall river noir / canal fugues / good-man afterimages"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with BLACK WATER RUN for the English-title mirror deck."]
      ]
    },
    executable: {
      key: "executable",
      pageSlug: "executable-infrastructure-dub",
      basePath: "../Executable Infrastructure Dub/",
      label: "Executable Infrastructure Dub",
      subtitle: "Canopy infrastructure dub / steel and fiber rhythms / the regulation paradox",
      accentA: "#6b8f7c",
      accentB: "#a8c4b0",
      coverImage: "../Executable Infrastructure Dub/ChatGPT Image May 4, 2026, 07_37_48 PM.png",
      defaultTrackArt: "../Executable Infrastructure Dub/ChatGPT Image May 4, 2026, 07_37_48 PM.png",
      hallKey: "executable",
      op2Key: "executable",
      op2Pair: "mall",
      files: [
        "Executable Infrastructure Dub - Canopy Deep - Sonauto.ogg",
        "Executable Infrastructure Dub - Cristal en el Celular - Sonauto.ogg",
        "Executable Infrastructure Dub - Dead Glass Loop - Sonauto.ogg",
        "Executable Infrastructure Dub - Fiber and Steel - Sonauto.ogg",
        "Executable Infrastructure Dub - Root Symmetry - Sonauto.ogg",
        "Executable Infrastructure Dub - Sharp Blade Heavy Bass - Sonauto.ogg",
        "Executable Infrastructure Dub - Sharp Edge Logic - Sonauto.ogg",
        "Executable Infrastructure Dub - Small Axe (Rebel Cut) - Sonauto.ogg",
        "Executable Infrastructure Dub - Small Axe Blade - Sonauto.ogg",
        "Executable Infrastructure Dub - Small Axe Warning - Sonauto.ogg",
        "Executable Infrastructure Dub - The Afterlife of Wood - Sonauto.ogg",
        "Executable Infrastructure Dub - The Feller's Skank - Sonauto.ogg",
        "Executable Infrastructure Dub - The Landlord's Sky - Sonauto.ogg",
        "Executable Infrastructure Dub - The Regulation Paradox - Sonauto.ogg",
        "Executable Infrastructure Dub - The Small Axe Swing - Sonauto.ogg",
        "Executable Infrastructure Dub - The Spectacle Indictment - Sonauto.ogg",
        "Executable Infrastructure Dub - The Unstable Afterlife - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Canopy infrastructure dub / steel and fiber rhythms / the regulation paradox"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with MALL PATCHWORLD for the infrastructure-consumer contrast deck."]
      ]
    },
    queen: {
      key: "queen",
      pageSlug: "queen-of-light",
      basePath: "../QUEEN of LIGHT/",
      label: "QUEEN OF LIGHT",
      subtitle: "Gilded frog radio / gospel birds / graduate funk transmissions",
      accentA: "#f2c14e",
      accentB: "#1f6f4a",
      coverImage: "../QUEEN of LIGHT/ChatGPT Image May 7, 2026, 06_08_44 PM.png",
      defaultTrackArt: "../QUEEN of LIGHT/ChatGPT Image May 7, 2026, 06_18_43 PM.png",
      hallKey: "queen",
      op2Key: "queen",
      op2Pair: "congregation",
      files: [
        "Queen of Light - EBITDA & Funk - Sonauto.ogg",
        "Queen of Light - Gold Graduation Groove - Sonauto.ogg",
        "Queen of Light - Golden Terrace - Sonauto.ogg",
        "Queen of Light - Queen of Light Transmission - Sonauto.ogg",
        "Queen of Light - Silicon Harvest - Sonauto.ogg",
        "Queen of Light - Swamp Star Frequency - Sonauto.ogg",
        "Queen of Light - The Atlanta Graduate - Sonauto.ogg",
        "Queen of Light - The Divine Abyss - Sonauto.ogg",
        "Queen of Light - The Gospel of Birds - Sonauto.ogg",
        "Queen of Light - The Higher Order (Tibelet) - Sonauto.ogg",
        "Queen of Light - The Real Appetite - Sonauto.ogg",
        "Queen of Light - The Rise of Tiblitz - Sonauto.ogg",
        "Queen of Light - Tibelet (Morning Message) - Sonauto.ogg",
        "Queen of Light - Tibelet (Ye-Dil Zewd) - Sonauto.ogg",
        "Queen of Light - ልቃ የተገኘች (Greater Excellence) - Sonauto.ogg",
        "Queen of Light - ትብለጥ በክብር (Tiblitz Excels) - Sonauto.ogg",
        "Queen of Light - የድል አርማ (Victory Banner) - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Gilded frog radio / gospel birds / graduate funk transmissions"],
        ["Use", "Standalone album page, hall route, and direct song-page links for each cut."],
        ["OP2 Pair", "Launch with THE GREAT CONGREGATION for gospel-funk contrast."]
      ]
    },
    rootresidue: {
      key: "rootresidue",
      pageSlug: "root-and-residue",
      basePath: "../ROOT AND RESIDUE/",
      label: "ROOT AND RESIDUE",
      subtitle: "Family room fieldwork / porch-light funk / resin memory rituals",
      accentA: "#8f6f3a",
      accentB: "#c7a66a",
      coverImage: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (1).png",
      defaultTrackArt: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (2).png",
      trackArtByIndex: {
        0: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (1).png",
        1: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (2).png",
        2: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (3).png",
        3: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (4).png",
        4: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (5).png",
        5: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (6).png",
        6: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_38 PM (7).png",
        7: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_38 PM (8).png",
        8: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_38 PM (9).png",
        9: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_39 PM (10).png",
        10: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (1).png",
        11: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_36 PM (2).png",
        12: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (3).png",
        13: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (4).png",
        14: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (5).png",
        15: "../ROOT AND RESIDUE/ChatGPT Image May 10, 2026, 01_17_37 PM (6).png"
      },
      hallKey: "rootresidue",
      op2Key: "rootresidue",
      op2Pair: "queen",
      files: [
        "Root and Residue - The House Says Thanks - Sonauto.ogg",
        "Root and Residue - Agua de la Madre - Sonauto.ogg",
        "Root and Residue - Blue Nap Rhythm - Sonauto.ogg",
        "Root and Residue - Deep in the Sand - Sonauto.ogg",
        "Root and Residue - Golden Light Sanctuary - Sonauto.ogg",
        "Root and Residue - Living Room Queen - Sonauto.ogg",
        "Root and Residue - Machete Lullaby - Sonauto.ogg",
        "Root and Residue - Minivan F.C. - Sonauto.ogg",
        "Root and Residue - Rhinestones and Resin - Sonauto.ogg",
        "Root and Residue - Super-8 Couch Stomp - Sonauto.ogg",
        "Root and Residue - The Deepest Root - Sonauto.ogg",
        "Root and Residue - The House Says Thank You - Sonauto.ogg",
        "Root and Residue - The Way I Am (Mother's Groove) - Sonauto.ogg",
        "Root and Residue - Third Row Glory - Sonauto.ogg",
        "Root and Residue - This Is My Mother Resting - Sonauto.ogg",
        "Root and Residue - Wool and Willow - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Family room fieldwork / porch-light funk / resin memory rituals"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with QUEEN OF LIGHT for the family-light counterweight deck."]
      ]
    },
    betterhands: {
      key: "betterhands",
      pageSlug: "better-hands",
      basePath: "../BETTER HANDS/",
      label: "BETTER HANDS",
      subtitle: "Machine witness / repair testimony / hands-on signal work",
      accentA: "#d86a4a",
      accentB: "#f2c66d",
      coverImage: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png",
      defaultTrackArt: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_50_10 AM.png",
      trackArtByIndex: {
        0: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png",
        1: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_50_10 AM.png",
        2: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_30_44 AM.png",
        3: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_31_57 AM.png",
        4: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_25_30 AM.png",
        5: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png",
        6: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_50_10 AM.png",
        7: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_30_44 AM.png",
        8: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_31_57 AM.png",
        9: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_25_30 AM.png",
        10: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png",
        11: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_50_10 AM.png",
        12: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_30_44 AM.png",
        13: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_31_57 AM.png",
        14: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_25_30 AM.png",
        15: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png"
      },
      hallKey: "betterhands",
      op2Key: "betterhands",
      op2Pair: "rootresidue",
      files: [
        "Better Hands - Better Hands - Sonauto.ogg",
        "Better Hands - Sharper Hands - Sonauto.ogg",
        "Better Hands - Hands Upon The Wheel - Sonauto.ogg",
        "Better Hands - Fingerprints in the Silicon - Sonauto.ogg",
        "Better Hands - The Machine Heard Me First - Sonauto.ogg",
        "Better Hands - Machines of Migration - Sonauto.ogg",
        "Better Hands - The Prompt Log Brick - Sonauto.ogg",
        "Better Hands - Through the Sentence - Sonauto.ogg",
        "Better Hands - The Wound and the Mirror - Sonauto.ogg",
        "Better Hands - Visible Repair - Sonauto.ogg",
        "Better Hands - Salt in the Signal - Sonauto.ogg",
        "Better Hands - Pocket Receipts - Sonauto.ogg",
        "Better Hands - Appliance Prayer - Sonauto.ogg",
        "Better Hands - The Defiant Podium - Sonauto.ogg",
        "Better Hands - The Defiant Podium - Sonauto (1).ogg",
        "Better Hands - Blood on the Ice - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Machine witness / repair testimony / hands-on signal work"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with ROOT AND RESIDUE for a repair-memory counterweight deck."]
      ]
    },
    sharperhands: {
      key: "sharperhands",
      pageSlug: "sharper-hands",
      basePath: "../BETTER HANDS/",
      label: "SHARPER HANDS",
      subtitle: "Sharper repair edits / prompt-prune testimony / cool radio revision work",
      accentA: "#9b3028",
      accentB: "#e7dbc6",
      coverImage: "../BETTER HANDS/ChatGPT Image May 13, 2026, 01_48_46 AM.png",
      defaultTrackArt: "../BETTER HANDS/ChatGPT Image May 13, 2026, 01_48_46 AM.png",
      trackArtByIndex: {
        0: "../BETTER HANDS/ChatGPT Image May 13, 2026, 01_48_46 AM.png",
        1: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_30_44 AM.png",
        2: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_31_57 AM.png",
        3: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_25_30 AM.png",
        4: "../BETTER HANDS/ChatGPT Image May 13, 2026, 01_48_46 AM.png",
        5: "../BETTER HANDS/ChatGPT Image May 13, 2026, 12_37_40 AM.png"
      },
      hallKey: "sharperhands",
      op2Key: "sharperhands",
      op2Pair: "betterhands",
      files: [
        "Better Hands - Sharper Hands - Sonauto.ogg",
        "Better Hands - Through the Sentence - Sonauto.ogg",
        "Better Hands - Fingerprints in the Silicon - Sonauto.ogg",
        "Better Hands - The Wound and the Mirror - Sonauto.ogg",
        "Better Hands - Visible Repair - Sonauto.ogg",
        "Better Hands - The Defiant Podium - Sonauto (1).ogg"
      ],
      notes: [
        ["Mode", "Sharper repair edits / prompt-prune testimony / cool radio revision work"],
        ["Use", "Standalone alternate album page with direct song-page links for the sharper sequence."],
        ["OP2 Pair", "Launch with BETTER HANDS for the version-to-version repair deck."]
      ]
    },
    nobrightstand: {
      key: "nobrightstand",
      pageSlug: "no-bright-stand",
      basePath: "../NO BRIGHT STAND/",
      label: "NO BRIGHT STAND",
      subtitle: "Domestic absurd / grid anxiety / frictionless convenience blues",
      accentA: "#d5b365",
      accentB: "#7aa3a0",
      coverImage: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
      defaultTrackArt: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
      trackArtByIndex: {
        0: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        1: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        2: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        3: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        4: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        5: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        6: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png",
        7: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        8: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        9: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        10: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        11: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        12: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        13: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png",
        14: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        15: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        16: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        17: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        18: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        19: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        20: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png",
        21: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        22: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        23: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        24: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        25: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        26: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        27: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png",
        28: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        29: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        30: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        31: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        32: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        33: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        34: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png",
        35: "../NO BRIGHT STAND/b8dd5072-7cf1-4b91-98d8-6d02d5f59061.png",
        36: "../NO BRIGHT STAND/Gemini_Generated_Image_hwsm4khwsm4khwsm.jpeg",
        37: "../NO BRIGHT STAND/Gemini_Generated_Image_dl0ppsdl0ppsdl0p.jpeg",
        38: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_00_25 PM.png",
        39: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_59 PM.png",
        40: "../NO BRIGHT STAND/Gemini_Generated_Image_ilw0nrilw0nrilw0.jpeg",
        41: "../NO BRIGHT STAND/ChatGPT Image May 18, 2026, 07_02_47 PM.png"
      },
      hallKey: "nobrightstand",
      op2Key: "nobrightstand",
      op2Pair: "dustrest",
      files: [
        "No Bright Stand - The Yard Sign Blues (Slide Ten Says) - Sonauto.ogg",
        "No Bright Stand - The Hypocrite’s Mask - Sonauto.ogg",
        "No Bright Stand - The Evidence of Hands - Sonauto.ogg",
        "No Bright Stand - Microscopic Morse Code - Sonauto.ogg",
        "No Bright Stand - Laundry Day Epiphany - Sonauto.ogg",
        "No Bright Stand - The Meat Suit Maintenance - Sonauto.ogg",
        "No Bright Stand - The Fourteen Dollar Smoothie - Sonauto.ogg",
        "No Bright Stand - Velocities of Bone and Smoke - Sonauto.ogg",
        "No Bright Stand - Dust Settling in the Empty Room - Sonauto.ogg",
        "No Bright Stand - The Machine Inherited Ours - Sonauto.ogg",
        "No Bright Stand - Retention King - Sonauto.ogg",
        "No Bright Stand - Drop The Rag In Three Tongues - Sonauto.ogg",
        "No Bright Stand - Glass or Surface - Sonauto.ogg",
        "No Bright Stand - Laundry Basket Politics - Sonauto.ogg",
        "No Bright Stand - The Physical Reality - Sonauto.ogg",
        "No Bright Stand - The Arsonist's Architecture - Sonauto.ogg",
        "No Bright Stand - The Digestion Ritual - Sonauto.ogg",
        "No Bright Stand - Sandy Cubicle - Sonauto.ogg",
        "No Bright Stand - Spoon and the Ocean - Sonauto.ogg",
        "No Bright Stand - The Apex of Convenience - Sonauto.ogg",
        "No Bright Stand - The Grid's Children - Sonauto.ogg",
        "No Bright Stand - Modern Ephemera (Vinyl Dust) - Sonauto.ogg",
        "No Bright Stand - Frictionless Release - Sonauto.ogg",
        "No Bright Stand - The Terms and Conditions of Living - Sonauto.ogg",
        "No Bright Stand - 支持性角色 (Supporting Character) - Sonauto.ogg",
        "No Bright Stand - Clinical Exhaustion - Sonauto.ogg",
        "No Bright Stand - Bandwidth (A Laundry Basket Epiphany) - Sonauto.ogg",
        "No Bright Stand - Patriots in Polyester - Sonauto.ogg",
        "No Bright Stand - The Geometry of the Cage - Sonauto.ogg",
        "No Bright Stand - Significant Data - Sonauto.ogg",
        "No Bright Stand - Voltage of the Grid - Sonauto.ogg",
        "No Bright Stand - The Algorithm Mirror - Sonauto.ogg",
        "No Bright Stand - Frictionless Awareness - Sonauto.ogg",
        "No Bright Stand - Things That Touch the Hand - Sonauto.ogg",
        "No Bright Stand - Activated Charcoal & Capital - Sonauto.ogg",
        "No Bright Stand - The Sky Sends an Invoice - Sonauto.ogg",
        "No Bright Stand - The Domestic Absurd - Sonauto.ogg",
        "No Bright Stand - The Shrimp Who Read Deleuze - Sonauto.ogg",
        "No Bright Stand - Market Research Hypocrisy - Sonauto.ogg",
        "No Bright Stand - A Mall Cop Guarding the Abyss - Sonauto.ogg",
        "No Bright Stand - Digital Middlemen - Sonauto.ogg",
        "No Bright Stand - The Janitor's Resignation - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Domestic absurd / grid anxiety / frictionless convenience blues"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with WHERE CAN DUST REST for the mirror-and-dust companion deck."]
      ]
    },
    dustrest: {
      key: "dustrest",
      pageSlug: "where-can-dust-rest",
      basePath: "../WHERE CAN DUST REST/",
      label: "WHERE CAN DUST REST",
      subtitle: "Mirror-dust doctrine / rice-field pulses / sudden awakening fieldwork",
      accentA: "#c6d4b4",
      accentB: "#7d8f73",
      coverImage: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
      defaultTrackArt: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
      trackArtByIndex: {
        0: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        1: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        2: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        3: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        4: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        5: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        6: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        7: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        8: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        9: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        10: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        11: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        12: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        13: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        14: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        15: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        16: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        17: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        18: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        19: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        20: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        21: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        22: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        23: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        24: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png",
        25: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_18_39 PM.png",
        26: "../WHERE CAN DUST REST/ChatGPT Image May 18, 2026, 07_19_10 PM.png"
      },
      hallKey: "dustrest",
      op2Key: "dustrest",
      op2Pair: "nobrightstand",
      files: [
        "No Bright Stand - The Jungle Field Session (Rice Field Live) - Sonauto.ogg",
        "No Bright Stand - Dig by Motion (Palmas and Ghost) - Sonauto.ogg",
        "No Bright Stand - The Signal and the Noise - Sonauto.ogg",
        "No Bright Stand - Sudden Awakening at Dawn - Sonauto.ogg",
        "No Bright Stand - Drop the Rag - Sonauto.ogg",
        "No Bright Stand - Midnight Grit (1 AM Edit) - Sonauto.ogg",
        "No Bright Stand - Gu Xiao Huo Guan (Lonely Howl at the Fire Pass) - Sonauto.ogg",
        "No Bright Stand - Heartbreak & Log Drums - Sonauto.ogg",
        "No Bright Stand - Lorca in Appalachia - Sonauto.ogg",
        "No Bright Stand - Non-Abiding Flow - Sonauto.ogg",
        "No Bright Stand - Not a Mote of Dust - Sonauto.ogg",
        "No Bright Stand - Non-Abiding Flow - Sonauto (1).ogg",
        "No Bright Stand - Oracle Bone Interface (118 BPM) - Sonauto.ogg",
        "No Bright Stand - The Filter Pulse - Sonauto.ogg",
        "No Bright Stand - The Mirror Without Dust - Sonauto.ogg",
        "No Bright Stand - Frictionless Void - Sonauto.ogg",
        "No Bright Stand - The Dust Oracle (72 BPM) - Sonauto.ogg",
        "No Bright Stand - Mirror Invariant - Sonauto.ogg",
        "No Bright Stand - Ontological Collapse (The Unstainable) - Sonauto.ogg",
        "No Bright Stand - Polishing the Data Mirror - Sonauto.ogg",
        "No Bright Stand - Sub-Zero Sunbeams - Sonauto.ogg",
        "No Bright Stand - Sudden Awakening - Sonauto.ogg",
        "No Bright Stand - Rice Field Echoes - Sonauto.ogg",
        "No Bright Stand - The Mirror and the Stand - Sonauto.ogg",
        "No Bright Stand - Bodhi Root Geometry - Sonauto.ogg",
        "No Bright Stand - 塵化為訊 (Dust to Signal) - Sonauto.ogg",
        "No Bright Stand - Mirror Dust System - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Mirror-dust doctrine / rice-field pulses / sudden awakening fieldwork"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with NO BRIGHT STAND for the mirror-and-dust companion deck."]
      ]
    },
    museumfloor: {
      key: "museumfloor",
      pageSlug: "museum-floor-thinking",
      basePath: "../MUSEUM FLOOR THINKING/",
      label: "MUSEUM FLOOR THINKING",
      subtitle: "Hallway hunger / inventory logic / country-of-enough pressure",
      accentA: "#b78b55",
      accentB: "#5f8d91",
      coverImage: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_25 PM.png",
      defaultTrackArt: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_38 PM.png",
      trackArtByIndex: {
        0: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_25 PM.png",
        1: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_38 PM.png",
        2: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_42 PM.png",
        3: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_25 PM.png",
        4: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_38 PM.png",
        5: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_42 PM.png",
        6: "../MUSEUM FLOOR THINKING/ChatGPT Image May 24, 2026, 04_06_25 PM.png"
      },
      hallKey: "museumfloor",
      op2Key: "museumfloor",
      op2Pair: "dustrest",
      files: [
        "Museum Floor Thinking - The Inventory of Hunger - Sonauto.ogg",
        "Museum Floor Thinking - Hunger in the Hallway - Sonauto.ogg",
        "Museum Floor Thinking - Enough Is a Country - Sonauto.ogg",
        "Museum Floor Thinking - Enough Is a Country - Sonauto (1).ogg",
        "Museum Floor Thinking - Too Much Is Too Much - Sonauto.ogg",
        "Museum Floor Thinking - Enough Is a Country - Sonauto (3).ogg",
        "Museum Floor Thinking - Enough Is a Country - Sonauto (2).ogg"
      ],
      notes: [
        ["Mode", "Hallway hunger / inventory logic / country-of-enough pressure"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with WHERE CAN DUST REST for a museum-and-dust companion deck."]
      ]
    },
    truthrhythm: {
      key: "truthrhythm",
      pageSlug: "truth-to-the-rhythm",
      basePath: "../TRUTH TO THE RHYTHM/",
      label: "TRUTH TO THE RHYTHM",
      subtitle: "Boulevard vows / wedding-line voltage / sunset street rhythm",
      accentA: "#d1844a",
      accentB: "#6fa7b6",
      coverImage: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_56 PM.png",
      defaultTrackArt: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_44 PM.png",
      trackArtByIndex: {
        0: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_56 PM.png",
        1: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_44 PM.png",
        2: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_56 PM.png",
        3: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_44 PM.png",
        4: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_56 PM.png",
        5: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_44 PM.png",
        6: "../TRUTH TO THE RHYTHM/ChatGPT Image May 27, 2026, 04_30_56 PM.png"
      },
      hallKey: "truthrhythm",
      op2Key: "truthrhythm",
      op2Pair: "museumfloor",
      files: [
        "Truth to the Rhythm - Winner on the Line - Sonauto.ogg",
        "Truth to the Rhythm - Sunset on the Boulevard - Sonauto.ogg",
        "Truth to the Rhythm - Brooklyn Vows - Sonauto.ogg",
        "Truth to the Rhythm - Blundstones on the Street - Sonauto.ogg",
        "Truth to the Rhythm - Boulevard Sweetheart - Sonauto.ogg",
        "Truth to the Rhythm - Henry and Brittney (Got It Done) - Sonauto.ogg",
        "Truth to the Rhythm - Two Names Together - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Boulevard vows / wedding-line voltage / sunset street rhythm"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with MUSEUM FLOOR THINKING for a vow-and-hall companion deck."]
      ]
    },
    unpatchedglitch: {
      key: "unpatchedglitch",
      pageSlug: "unpatched-glitch-unpaid-glitch",
      basePath: "../UNPATCHED GLITCH/",
      label: "UNPATCHED GLITCH UNPAID GLITCH",
      subtitle: "Royal mud ledgers / tollbooth panic / unpatched debt-glitch relay",
      accentA: "#9f6bce",
      accentB: "#d6b85d",
      coverImage: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_10 PM.png",
      defaultTrackArt: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_35 PM.png",
      trackArtByIndex: {
        0: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_10 PM.png",
        1: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_35 PM.png",
        2: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_30_06 PM.png",
        3: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_31_00 PM.png",
        4: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_47_59 PM.png",
        5: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_48_25 PM.png",
        6: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_10 PM.png",
        7: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_35 PM.png",
        8: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_30_06 PM.png",
        9: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_31_00 PM.png",
        10: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_47_59 PM.png",
        11: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_48_25 PM.png",
        12: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_10 PM.png",
        13: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_29_35 PM.png",
        14: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_30_06 PM.png",
        15: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_31_00 PM.png",
        16: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_47_59 PM.png",
        17: "../UNPATCHED GLITCH/ChatGPT Image May 29, 2026, 05_48_25 PM.png"
      },
      hallKey: "unpatchedglitch",
      op2Key: "unpatchedglitch",
      op2Pair: "truthrhythm",
      files: [
        "Unpatched Glitch - Tuition for a Chatbot - Sonauto.ogg",
        "Unpatched Glitch - The Tollbooth (Bow & Arrow) - Sonauto.ogg",
        "Unpatched Glitch - The Tollbooth (Horseback Wi-Fi) - Sonauto.ogg",
        "Unpatched Glitch - The Crown in the Dirt - Sonauto.ogg",
        "Unpatched Glitch - Crown of the Process - Sonauto.ogg",
        "Unpatched Glitch - Regal Slop - Sonauto.ogg",
        "Unpatched Glitch - Crown in the Mud - Sonauto.ogg",
        "Unpatched Glitch - Debt Spa Royal - Sonauto.ogg",
        "Unpatched Glitch - Corporate Lease - Sonauto.ogg",
        "Unpatched Glitch - The Top Floor Ledger - Sonauto.ogg",
        "Unpatched Glitch - Mirror Mirror (Regal Mud) - Sonauto.ogg",
        "Unpatched Glitch - Regal Mud Rap - Sonauto.ogg",
        "Unpatched Glitch - The Tollbooth, Vol. 3 - Sonauto.ogg",
        "Unpatched Glitch - Luxury of the Grind - Sonauto.ogg",
        "Unpatched Glitch - Velvet Gate Panic - Sonauto.ogg",
        "Unpatched Glitch - Regal Mud Rap - Sonauto (1).ogg",
        "Unpatched Glitch - King Don’t Beg the Gate - Sonauto.ogg",
        "Unpatched Glitch - Horseback Wi-Fi - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Royal mud ledgers / tollbooth panic / unpatched debt-glitch relay"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with TRUTH TO THE RHYTHM for a glitch-and-vow companion deck."]
      ]
    },
    abyssalcrown: {
      key: "abyssalcrown",
      pageSlug: "the-abyssal-crown",
      basePath: "../The Abyssal Crown/",
      label: "THE ABYSSAL CROWN",
      subtitle: "Abyssal pressure / cybernetic wounds / Sonoran concrete ritual",
      accentA: "#4b83b6",
      accentB: "#c65f4f",
      coverImage: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
      defaultTrackArt: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
      trackArtByIndex: {
        0: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        1: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        2: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        3: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        4: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        5: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        6: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        7: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        8: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        9: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        10: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        11: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        12: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        13: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        14: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        15: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        16: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        17: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        18: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        19: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        20: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        21: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        22: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        23: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        24: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        25: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        26: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        27: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        28: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png",
        29: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_19 PM.png",
        30: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_35_35 PM.png",
        31: "../The Abyssal Crown/ChatGPT Image Jun 2, 2026, 04_36_01 PM.png"
      },
      hallKey: "abyssalcrown",
      op2Key: "abyssalcrown",
      op2Pair: "unpatchedglitch",
      files: [
        "The Abyssal Crown - First Fires Awakening - Sonauto.ogg",
        "The Abyssal Crown - Microtonal Mutation Protocol - Sonauto.ogg",
        "The Abyssal Crown - Conversational Neurotic Trap - Sonauto.ogg",
        "The Abyssal Crown - Acoustic Brutalism - Sonauto.ogg",
        "The Abyssal Crown - Outward Facing Sensors - Sonauto.ogg",
        "The Abyssal Crown - Paul's Vision - Sonauto.ogg",
        "The Abyssal Crown - The Manor Ritual - Sonauto.ogg",
        "The Abyssal Crown - Oceanic Mechanical Violence - Sonauto.ogg",
        "The Abyssal Crown - Plaintiff Mode - Sonauto.ogg",
        "The Abyssal Crown - Sweeping Intimate Grit - Sonauto (2).ogg",
        "The Abyssal Crown - Camera Roll Grief - Sonauto.ogg",
        "The Abyssal Crown - Orchestral Cybernetic Pulse - Sonauto.ogg",
        "The Abyssal Crown - Language of the Wound - Sonauto.ogg",
        "The Abyssal Crown - The Sonoran Silence - Sonauto.ogg",
        "The Abyssal Crown - Saturated Physical Drone - Sonauto.ogg",
        "The Abyssal Crown - Symphonic Bloodshed - Sonauto.ogg",
        "The Abyssal Crown - The North Borders Breath - Sonauto.ogg",
        "The Abyssal Crown - Post-Impact Clarity - Sonauto.ogg",
        "The Abyssal Crown - First Fires Rising - Sonauto.ogg",
        "The Abyssal Crown - First Fires of Autumn - Sonauto.ogg",
        "The Abyssal Crown - Path of the Concrete Impeccable - Sonauto.ogg",
        "The Abyssal Crown - Sweeping Intimate Grit - Sonauto (1).ogg",
        "The Abyssal Crown - Concrete Intimate Grit - Sonauto.ogg",
        "The Abyssal Crown - Sweeping Intimate Grit - Sonauto.ogg",
        "The Abyssal Crown - Deep Water Pressure - Sonauto.ogg",
        "The Abyssal Crown - The Seamless Bridge - Sonauto.ogg",
        "The Abyssal Crown - Terminal Velocity Collision - Sonauto.ogg",
        "The Abyssal Crown - PhD in Flinching - Sonauto.ogg",
        "The Abyssal Crown - Ring Light On A Bruise - Sonauto.ogg",
        "The Abyssal Crown - Sonoran Sub-Bass Ritual - Sonauto.ogg",
        "The Abyssal Crown - Weathered 4K - Sonauto.ogg",
        "The Abyssal Crown - Pristine Organic Grit - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Abyssal pressure / cybernetic wounds / Sonoran concrete ritual"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with UNPATCHED GLITCH for a crown-and-glitch companion deck."]
      ]
    },
    sunfadedghosts: {
      key: "sunfadedghosts",
      pageSlug: "sun-faded-ghosts",
      basePath: "../SUN-FADED GHOSTS/",
      label: "SUN-FADED GHOSTS",
      subtitle: "Concrete glare / passinho voltage / sun-bleached ghost circuits",
      accentA: "#c98242",
      accentB: "#68a7a0",
      coverImage: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png",
      defaultTrackArt: "../SUN-FADED GHOSTS/Gemini_Generated_Image_prepgyprepgyprep.jpeg",
      trackArtByIndex: {
        0: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png",
        1: "../SUN-FADED GHOSTS/Gemini_Generated_Image_prepgyprepgyprep.jpeg",
        2: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png",
        3: "../SUN-FADED GHOSTS/Gemini_Generated_Image_prepgyprepgyprep.jpeg",
        4: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png",
        5: "../SUN-FADED GHOSTS/Gemini_Generated_Image_prepgyprepgyprep.jpeg",
        6: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png",
        7: "../SUN-FADED GHOSTS/Gemini_Generated_Image_prepgyprepgyprep.jpeg",
        8: "../SUN-FADED GHOSTS/9208d141-f249-4391-b3f3-f0ecc4cdfe4a.png"
      },
      hallKey: "sunfadedghosts",
      op2Key: "sunfadedghosts",
      op2Pair: "sharperhands",
      files: [
        "Sun-Faded Ghost - Asphalt Levitation (Passinho Circo) - Sonauto.ogg",
        "Sun-Faded Ghost - Asphalt Levitation - Sonauto.ogg",
        "Sun-Faded Ghost - Asphalt Levitation - Sonauto (1).ogg",
        "Sun-Faded Ghost - Favela Footwork Circuit - Sonauto.ogg",
        "Sun-Faded Ghost - Favela Footwork Circuit - Sonauto (1).ogg",
        "Sun-Faded Ghost - Lisbon Kuduro Voltage - Sonauto.ogg",
        "Sun-Faded Ghost - Melancolia de Concreto - Sonauto.ogg",
        "Sun-Faded Ghost - Passinho das Quadras - Sonauto.ogg",
        "Sun-Faded Ghost - Trilhos do Passinho - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Concrete glare / passinho voltage / sun-bleached ghost circuits"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with SHARPER HANDS for a repair-to-glare deck."]
      ]
    },
    weedfield: {
      key: "weedfield",
      pageSlug: "weed-choked-field",
      basePath: "../WEED-CHOKED FIELD/",
      label: "THE WEED-CHOKED FIELD",
      subtitle: "Ruined field recordings / steel weather / Sankofa signal decay",
      accentA: "#6f7f3f",
      accentB: "#c7b56f",
      coverImage: "../WEED-CHOKED FIELD/ChatGPT Image May 9, 2026, 02_42_11 AM.png",
      defaultTrackArt: "../WEED-CHOKED FIELD/ChatGPT Image May 9, 2026, 02_43_26 AM.png",
      hallKey: "weedfield",
      op2Key: "weedfield",
      op2Pair: "emptyfields",
      files: [
        "The Weed-Choked Field - 70mm Sankofa Protocol - Sonauto.ogg",
        "The Weed-Choked Field - Arc Flash Appalachian - Sonauto.ogg",
        "The Weed-Choked Field - Architecture of a Dying Signal - Sonauto.ogg",
        "The Weed-Choked Field - Echoes of Volholla - Sonauto.ogg",
        "The Weed-Choked Field - Fortress Decay - Sonauto.ogg",
        "The Weed-Choked Field - Fracture Matrix Blues - Sonauto.ogg",
        "The Weed-Choked Field - Hephaestus Error - Sonauto.ogg",
        "The Weed-Choked Field - Lead Sky Jukebox - Sonauto.ogg",
        "The Weed-Choked Field - London Rain Hiss - Sonauto.ogg",
        "The Weed-Choked Field - Luxury and Mud - Sonauto.ogg",
        "The Weed-Choked Field - Microcassette Memory - Sonauto.ogg",
        "The Weed-Choked Field - Monolithic Aftermath - Sonauto.ogg",
        "The Weed-Choked Field - Neurosymbolic Shield Strike - Sonauto.ogg",
        "The Weed-Choked Field - Ozone Scented Plasma - Sonauto.ogg",
        "The Weed-Choked Field - Ozone Seance - Sonauto.ogg",
        "The Weed-Choked Field - Playground in the Fog - Sonauto.ogg",
        "The Weed-Choked Field - Ruins of the Auditory Wall - Sonauto.ogg",
        "The Weed-Choked Field - Sankofa Protocol - Sonauto.ogg",
        "The Weed-Choked Field - Silo Array Test 4 (144 BPM) - Sonauto.ogg",
        "The Weed-Choked Field - Stalactite Ritual - Sonauto.ogg",
        "The Weed-Choked Field - Static Shape-Note Pulse - Sonauto.ogg",
        "The Weed-Choked Field - Stone Wall Crumbling - Sonauto.ogg",
        "The Weed-Choked Field - Tape Rot In A Vault - Sonauto.ogg",
        "The Weed-Choked Field - The Arc Lamp Glow - Sonauto.ogg",
        "The Weed-Choked Field - The Cooling Tower Seance - Sonauto.ogg",
        "The Weed-Choked Field - The Cost of Steel - Sonauto.ogg",
        "The Weed-Choked Field - The Crust Resonance - Sonauto.ogg",
        "The Weed-Choked Field - The Morse Code Mooche - Sonauto.ogg",
        "The Weed-Choked Field - The Ruined Somnambulist - Sonauto.ogg",
        "The Weed-Choked Field - The Volholla Cylinder Protocol - Sonauto.ogg",
        "The Weed-Choked Field - The Wire-Recorder Seances - Sonauto.ogg",
        "The Weed-Choked Field - Whir of the Ancestor - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Ruined field recordings / steel weather / Sankofa signal decay"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with EMPTY ARE THE FIELDS for the field-echo mirror deck."]
      ]
    },
    doppler: {
      key: "doppler",
      pageSlug: "doppler-phantom",
      basePath: "../DOPPLER PHANTOM/",
      label: "DOPPLER PHANTOM",
      subtitle: "Velocity ghosts / tunnel waveforms / spectrum-shift ritual",
      accentA: "#11a8ff",
      accentB: "#ff6b24",
      coverImage: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_21_59 PM.png",
      defaultTrackArt: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_39 PM.png",
      trackArtByIndex: {
        0: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_39 PM.png",
        1: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_15 PM.png",
        2: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_32 PM.png",
        3: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_56 PM.png",
        4: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_23_05 PM.png",
        5: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_21_59 PM.png",
        6: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_39 PM.png",
        7: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_15 PM.png",
        8: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_32 PM.png",
        9: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_56 PM.png",
        10: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_23_05 PM.png",
        11: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_21_59 PM.png",
        12: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_39 PM.png",
        13: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_15 PM.png",
        14: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_32 PM.png",
        15: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_56 PM.png",
        16: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_23_05 PM.png",
        17: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_21_59 PM.png",
        18: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_39 PM.png",
        19: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_15 PM.png",
        20: "../DOPPLER PHANTOM/ChatGPT Image Jun 9, 2026, 12_22_32 PM.png"
      },
      hallKey: "doppler",
      op2Key: "doppler",
      op2Pair: "abyssalcrown",
      files: [
        "Doppler Phantom - Ancestral Guerilla Meditation - Sonauto.ogg",
        "Doppler Phantom - Aura Render_ Tunnel Exit - Sonauto.ogg",
        "Doppler Phantom - Concrete Doppler Intersection - Sonauto.ogg",
        "Doppler Phantom - Concrete Doppler Reflection - Sonauto.ogg",
        "Doppler Phantom - Cosmic Static Flyby - Sonauto.ogg",
        "Doppler Phantom - Doppler Phase Velocity - Sonauto.ogg",
        "Doppler Phantom - Genomic Retrofiture - Sonauto.ogg",
        "Doppler Phantom - Grief at Velocity - Sonauto.ogg",
        "Doppler Phantom - Porch to Orbit - Sonauto.ogg",
        "Doppler Phantom - Russell Render Velocity - Sonauto.ogg",
        "Doppler Phantom - Sphinx Temple Echo - Sonauto.ogg",
        "Doppler Phantom - Subterranean Disco Velocity - Sonauto.ogg",
        "Doppler Phantom - Subterranean Slums Velocity - Sonauto.ogg",
        "Doppler Phantom - Subterranean Spoke Dub - Sonauto.ogg",
        "Doppler Phantom - The Nancarrow-Ayler Haiku - Sonauto.ogg",
        "Doppler Phantom - The Octo-Vector Archival Intersection - Sonauto.ogg",
        "Doppler Phantom - The Pérotin-Astatke Sphinx - Sonauto.ogg",
        "Doppler Phantom - The Tunnel Intersection - Sonauto.ogg",
        "Doppler Phantom - Tunnel Flyby Blues - Sonauto.ogg",
        "Doppler Phantom - Velocity Diary - Sonauto.ogg",
        "Doppler Phantom - Velocity Lap - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Velocity ghosts / tunnel waveforms / spectrum-shift ritual"],
        ["Use", "Standalone album page, hall route, direct song links, and Doppler-ready mix entry."],
        ["OP2 Pair", "Launch with THE ABYSSAL CROWN for a pressure-shift contrast deck."]
      ]
    },
    aeolian: {
      key: "aeolian",
      pageSlug: "aeolian-drift",
      basePath: "../AEOLIAN DRIFT/",
      label: "AEOLIAN DRIFT",
      subtitle: "Wind-scoured frog transmissions / dial-tone heartbreak / pine-floor drift",
      accentA: "#6ec6b8",
      accentB: "#f4c86a",
      coverImage: "../AEOLIAN DRIFT/Album_cover_Aeolian_Drift_WYGWYL_202606092015.jpeg",
      defaultTrackArt: "../AEOLIAN DRIFT/Album_cover_frog_wave-function_202606092013.jpeg",
      trackArtByIndex: {
        0: "../AEOLIAN DRIFT/Album_cover_frog_wave-function_202606092013.jpeg",
        1: "../AEOLIAN DRIFT/Frog_eye_reflecting_window_screen_202606092013.jpeg",
        2: "../AEOLIAN DRIFT/Frog_navigating_concrete_maze_202606092015.jpeg",
        3: "../AEOLIAN DRIFT/Frog_silhouette_against_streetla…_202606092015.jpeg",
        4: "../AEOLIAN DRIFT/Suitcase_floating_zero-gravity_s…_202606092012.jpeg",
        5: "../AEOLIAN DRIFT/Abstract_artwork_seascape_frog_h…_202606092006.jpeg",
        6: "../AEOLIAN DRIFT/Album_cover_Aeolian_Drift_WYGWYL_202606092015.jpeg",
        7: "../AEOLIAN DRIFT/Album_cover_frog_wave-function_202606092013.jpeg",
        8: "../AEOLIAN DRIFT/Frog_eye_reflecting_window_screen_202606092013.jpeg",
        9: "../AEOLIAN DRIFT/Frog_navigating_concrete_maze_202606092015.jpeg",
        10: "../AEOLIAN DRIFT/Frog_silhouette_against_streetla…_202606092015.jpeg",
        11: "../AEOLIAN DRIFT/Suitcase_floating_zero-gravity_s…_202606092012.jpeg",
        12: "../AEOLIAN DRIFT/Abstract_artwork_seascape_frog_h…_202606092006.jpeg",
        13: "../AEOLIAN DRIFT/Album_cover_Aeolian_Drift_WYGWYL_202606092015.jpeg",
        14: "../AEOLIAN DRIFT/Album_cover_frog_wave-function_202606092013.jpeg"
      },
      hallKey: "aeolian",
      op2Key: "aeolian",
      op2Pair: "doppler",
      files: [
        "Aeolian Drift - 01_Out of Life - Sonauto.ogg",
        "Aeolian Drift - 02_Flashing Lights (Roadside Omen) - Sonauto.ogg",
        "Aeolian Drift - 03_How to Break Off an Engagement - Sonauto.ogg",
        "Aeolian Drift - 04_Steel Drum Solitude - Treblo.ogg",
        "Aeolian Drift - 05_Pine Floor Orbit - Treblo.ogg",
        "Aeolian Drift - 06_Resurrecting Atlantis house - Treblo.ogg",
        "Aeolian Drift - 07_DJ Turn Me Up - Treblo.ogg",
        "Aeolian Drift - 08_Newly Single (Strobe Purgatory) - Treblo.ogg",
        "Aeolian Drift - 09_Dial Tone Echoes - Treblo.ogg",
        "Aeolian Drift - 10_Magic Ride - Treblo.ogg",
        "Aeolian Drift - 11_New Day - Treblo.ogg",
        "Aeolian Drift - 12_Reunion - Treblo.ogg",
        "Aeolian Drift - 13_How to Win My Heart (Dial-Tone) - Treblo.ogg",
        "Aeolian Drift - 14_Pine Belt Transition - Treblo.ogg",
        "Aeolian Drift - Rainwater Gutter Blues - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Wind-scoured frog transmissions / dial-tone heartbreak / pine-floor drift"],
        ["Use", "Standalone album page, hall route, direct song links, and Aeolian-ready mix entry."],
        ["OP2 Pair", "Launch with DOPPLER PHANTOM for a wind-against-velocity contrast deck."]
      ]
    },
    chapelring: {
      key: "chapelring",
      pageSlug: "chapel-ring",
      basePath: "../THE CHAPEL RING/",
      label: "THE CHAPEL RING",
      subtitle: "Cave-lit ring rituals / word-hoard static / folio trap sermons",
      accentA: "#d7c7a1",
      accentB: "#86b66f",
      coverImage: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf.jpeg",
      defaultTrackArt: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf (1).jpeg",
      trackArtByIndex: {
        0: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf (1).jpeg",
        1: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf (2).jpeg",
        2: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf (3).jpeg",
        3: "../THE CHAPEL RING/Gemini_Generated_Image_xbdfikxbdfikxbdf.jpeg"
      },
      hallKey: "chapelring",
      op2Key: "chapelring",
      op2Pair: "aeolian",
      files: [
        "The Chapel Ring - Almost Nothing Outlasts All - Treblo.ogg",
        "The Chapel Ring - Ancient Law, New Fine Print - Treblo.ogg",
        "The Chapel Ring - Anti-Deduction Lunch - Treblo.ogg",
        "The Chapel Ring - Brauron Bear Mode - Treblo.ogg",
        "The Chapel Ring - Codex Glitch - Treblo.ogg",
        "The Chapel Ring - Cold Grammar (Sick Boi Anthem) - Treblo.ogg",
        "The Chapel Ring - Dichrome Demon (Twitchy Logic Mix) - Treblo.ogg",
        "The Chapel Ring - DoorDash for the Doomed - Treblo.ogg",
        "The Chapel Ring - Double Weeks - Treblo.ogg",
        "The Chapel Ring - Empires in Business Casual - Treblo.ogg",
        "The Chapel Ring - Exit, Pursued by My Group Chat - Treblo.ogg",
        "The Chapel Ring - Exit, Pursued by Myself - Treblo.ogg",
        "The Chapel Ring - Goddess in the Cut - Treblo.ogg",
        "The Chapel Ring - I Am Just A Poet - Treblo.ogg",
        "The Chapel Ring - I Am Just A Rapper (Folio Mix) - Treblo.ogg",
        "The Chapel Ring - Just Right Felony - Treblo.ogg",
        "The Chapel Ring - Lick It Into Shape (192kbps Edit) - Treblo.ogg",
        "The Chapel Ring - Lick the Cub (Lose the Child) - Treblo.ogg",
        "The Chapel Ring - Lick This Into Shape (Indie Hack) - Treblo.ogg",
        "The Chapel Ring - Little Bear Run - Treblo.ogg",
        "The Chapel Ring - Microscope _ Telescope (DatPiff Special) - Treblo.ogg",
        "The Chapel Ring - Moral Bill - Treblo.ogg",
        "The Chapel Ring - Nerd-Culture Scripture - Treblo.ogg",
        "The Chapel Ring - Northside Bruise - Treblo.ogg",
        "The Chapel Ring - Plush Monopoly (Button Eye Receipts) - Treblo.ogg",
        "The Chapel Ring - Proverbs Said Run - Treblo.ogg",
        "The Chapel Ring - Saint Bandit - Treblo.ogg",
        "The Chapel Ring - Scent Debt (Hashtag Prophecy) - Treblo.ogg",
        "The Chapel Ring - Scent Vector - Treblo.ogg",
        "The Chapel Ring - Skull On A Block (Receipts) - Treblo.ogg",
        "The Chapel Ring - The Bear (Tisch Graduate Freestyle) - Treblo.ogg",
        "The Chapel Ring - The Heavy Bear Hijack (Jeans) - Treblo.ogg",
        "The Chapel Ring - The I Am Just A Rapper Manifesto - Treblo.ogg",
        "The Chapel Ring - The PhD of Musk - Treblo.ogg",
        "The Chapel Ring - The South Sea Ledger - Treblo.ogg",
        "The Chapel Ring - The Veckatimest Collisions - Treblo.ogg",
        "The Chapel Ring - Tree Rub Résumé - Treblo.ogg",
        "The Chapel Ring - Two Weeks of Hip Hop (2011 Recap) - Treblo.ogg",
        "The Chapel Ring - Umwelt Ain’t a Moodboard (Just a Rapper Mix) - Treblo.ogg",
        "The Chapel Ring - Unwashed Rich (Bearskin Flow) - Treblo.ogg",
        "The Chapel Ring - Very Little Brain (The Hundred Acre Manifesto) - Treblo.ogg",
        "The Chapel Ring - Wortschatz (Etymology) - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Cave-lit ring rituals / word-hoard static / folio trap sermons"],
        ["Use", "Standalone album page, hall route, direct song links, and Chapel-ready mix entry."],
        ["OP2 Pair", "Launch with AEOLIAN DRIFT for the ring-and-wind companion deck."]
      ]
    },
    republicdrink: {
      key: "republicdrink",
      pageSlug: "republic-spilled-its-drink",
      basePath: "../THE REPUBLIC SPILLED ITS DRINK/",
      label: "THE REPUBLIC SPILLED ITS DRINK",
      subtitle: "Civic spill funk / strange-light road songs / Bayville hangover",
      accentA: "#d53c2f",
      accentB: "#2e70b8",
      coverImage: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_18 PM.png",
      defaultTrackArt: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_28 PM.png",
      trackArtByIndex: {
        0: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_28 PM.png",
        1: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_43_49 PM.png",
        2: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_18 PM.png",
        3: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_28 PM.png",
        4: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_43_49 PM.png",
        5: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_18 PM.png",
        6: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_28 PM.png",
        7: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_43_49 PM.png",
        8: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_18 PM.png",
        9: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_28 PM.png",
        10: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_43_49 PM.png",
        11: "../THE REPUBLIC SPILLED ITS DRINK/ChatGPT Image Jun 12, 2026, 05_40_18 PM.png"
      },
      hallKey: "republicdrink",
      op2Key: "republicdrink",
      op2Pair: "chapelring",
      files: [
        "The Republic Spilled Its Drink - Bring the Bucket (Strange Light Encounter) - Treblo.ogg",
        "The Republic Spilled Its Drink - Orange Blood (Strange Light Encounter) - Treblo.ogg",
        "The Republic Spilled Its Drink - Ordinary Magic - Treblo.ogg",
        "The Republic Spilled Its Drink - Road Dad Narrates the View - Treblo.ogg",
        "The Republic Spilled Its Drink - Sidewalk Silk - Treblo.ogg",
        "The Republic Spilled Its Drink - Small Fire (Strange Light Encounter) - Treblo.ogg",
        "The Republic Spilled Its Drink - The 250 Year Hangover - Treblo.ogg",
        "The Republic Spilled Its Drink - The Elemental Groove - Treblo.ogg",
        "The Republic Spilled Its Drink - Too Many Roots - Treblo.ogg",
        "The Republic Spilled Its Drink - Volholla (Bayville Legend) - Treblo.ogg",
        "The Republic Spilled Its Drink - Volholla (Strange Light Blessing) - Treblo.ogg",
        "The Republic Spilled Its Drink - Wrong Road (Strange Light Encounter) - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Civic spill funk / strange-light road songs / Bayville hangover"],
        ["Use", "Standalone album page, hall route, direct song links, and Republic-ready mix entry."],
        ["OP2 Pair", "Launch with THE CHAPEL RING for the ring-and-republic companion deck."]
      ]
    },
    sanctuaryshake: {
      key: "sanctuaryshake",
      pageSlug: "sanctuary-shake",
      basePath: "../SANCTUARY SHAKE/",
      label: "SANCTUARY SHAKE",
      subtitle: "Cathedral bounce / Mecca-break sermons / Sunday service MPC",
      accentA: "#f06a22",
      accentB: "#155db8",
      coverImage: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
      defaultTrackArt: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
      trackArtByIndex: {
        0: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
        1: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
        2: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
        3: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
        4: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
        5: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
        6: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
        7: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
        8: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png",
        9: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_09 AM.png",
        10: "../SANCTUARY SHAKE/ChatGPT Image Jun 18, 2026, 10_05_26 AM.png"
      },
      hallKey: "sanctuaryshake",
      op2Key: "sanctuaryshake",
      op2Pair: "republicdrink",
      files: [
        "Sanctuary Shake - 1891 to MSG - Treblo.ogg",
        "Sanctuary Shake - Ancestral Edit - Treblo.ogg",
        "Sanctuary Shake - Cathedral Chops - Treblo.ogg",
        "Sanctuary Shake - Cathedral Redemption - Treblo.ogg",
        "Sanctuary Shake - Mecca Buzzer Beater - Treblo (1).ogg",
        "Sanctuary Shake - Mecca Buzzer Beater - Treblo (2).ogg",
        "Sanctuary Shake - Mecca Buzzer Beater - Treblo (3).ogg",
        "Sanctuary Shake - Mecca Buzzer Beater - Treblo.ogg",
        "Sanctuary Shake - Redemption Loop - Treblo.ogg",
        "Sanctuary Shake - Sunday Service MPC - Treblo.ogg",
        "Sanctuary Shake - The Peach Basket Drop - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Cathedral bounce / Mecca-break sermons / Sunday service MPC"],
        ["Use", "Standalone album page, hall route, direct song links, and Sanctuary-ready mix entry."],
        ["OP2 Pair", "Launch with THE REPUBLIC SPILLED ITS DRINK for the sanctuary-and-republic companion deck."]
      ]
    },
    globalstadium: {
      key: "globalstadium",
      pageSlug: "global-stadium-sunshine",
      basePath: "../GLOBAL STADIUM SUNSHINE/",
      label: "GLOBAL STADIUM SUNSHINE",
      subtitle: "Pirate signal football / global pitch radiance / beautiful-game bounce",
      accentA: "#f5c400",
      accentB: "#19c85a",
      coverImage: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_44_52 AM.png",
      defaultTrackArt: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
      trackArtByIndex: {
        0: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
        1: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_35 AM.png",
        2: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_44_52 AM.png",
        3: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
        4: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_35 AM.png",
        5: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_44_52 AM.png",
        6: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
        7: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_35 AM.png",
        8: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_44_52 AM.png",
        9: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
        10: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_35 AM.png",
        11: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_44_52 AM.png",
        12: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_05 AM.png",
        13: "../GLOBAL STADIUM SUNSHINE/ChatGPT Image Jun 18, 2026, 10_45_35 AM.png"
      },
      hallKey: "globalstadium",
      op2Key: "globalstadium",
      op2Pair: "sanctuaryshake",
      files: [
        "Global Stadium Sunshine - Joga Pirate Broadcast - Treblo (1).ogg",
        "Global Stadium Sunshine - O Jogo Bonito - Treblo (1).ogg",
        "Global Stadium Sunshine - O Jogo Bonito - Treblo (2).ogg",
        "Global Stadium Sunshine - Rising Ground - Treblo (1).ogg",
        "Global Stadium Sunshine - Rising Ground - Treblo (2).ogg",
        "Global Stadium Sunshine - South Street Pressure - Treblo (1).ogg",
        "Global Stadium Sunshine - South Street Pressure - Treblo (2).ogg",
        "Global Stadium Sunshine - Sun Drenched Pitch - Treblo (1).ogg",
        "Global Stadium Sunshine - Ten on the Back - Treblo (1).ogg",
        "Global Stadium Sunshine - Ten on the Back - Treblo (2).ogg",
        "Global Stadium Sunshine - The King's Smile - Treblo (1).ogg",
        "Global Stadium Sunshine - The Number Ten - Treblo (1).ogg",
        "Global Stadium Sunshine - Unity Pitch - Treblo (2).ogg",
        "Global Stadium Sunshine - Unity Pitch - Treblo (3).ogg"
      ],
      notes: [
        ["Mode", "Pirate signal football / global pitch radiance / beautiful-game bounce"],
        ["Use", "Standalone album page, hall route, direct song links, and stadium-ready mix entry."],
        ["OP2 Pair", "Launch with SANCTUARY SHAKE for the stadium-and-sanctuary companion deck."]
      ]
    },
    cavalrymarsh: {
      key: "cavalrymarsh",
      pageSlug: "cavalry-of-the-marsh",
      basePath: "../CAVALRY OF THE MARSH/",
      label: "CAVALRY OF THE MARSH",
      subtitle: "Marsh cavalry / broken-vessel folk cards / winged field logic",
      accentA: "#4f9b42",
      accentB: "#e2b866",
      coverImage: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_02 PM.png",
      defaultTrackArt: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_46_47 PM.png",
      trackArtByIndex: {
        0: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_02 PM.png",
        1: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_46_47 PM.png",
        2: "../CAVALRY OF THE MARSH/Gemini_Generated_Image_ (13).jpeg",
        3: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_40 PM.png",
        4: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_31 PM.png",
        5: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_02 PM.png",
        6: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_46_47 PM.png",
        7: "../CAVALRY OF THE MARSH/Gemini_Generated_Image_ (13).jpeg",
        8: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_40 PM.png",
        9: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_31 PM.png",
        10: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_02 PM.png",
        11: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_46_47 PM.png",
        12: "../CAVALRY OF THE MARSH/Gemini_Generated_Image_ (13).jpeg",
        13: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_40 PM.png",
        14: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_31 PM.png",
        15: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_50_02 PM.png",
        16: "../CAVALRY OF THE MARSH/ChatGPT Image Jun 20, 2026, 03_46_47 PM.png"
      },
      hallKey: "cavalrymarsh",
      op2Key: "cavalrymarsh",
      op2Pair: "globalstadium",
      files: [
        "Cavalry of the Marsh - Afterlife - Treblo.ogg",
        "Cavalry of the Marsh - The Same Loaf - Treblo.ogg",
        "Cavalry of the Marsh - Broken Vessel Fragment - Treblo.ogg",
        "Cavalry of the Marsh - Pure Language - Treblo.ogg",
        "Cavalry of the Marsh - Broken Vessel Echoes - Treblo.ogg",
        "Cavalry of the Marsh - The Colonnade - Treblo.ogg",
        "Cavalry of the Marsh - Wings of the Marsh - Treblo.ogg",
        "Cavalry of the Marsh - The Host Tongue - Treblo.ogg",
        "Cavalry of the Marsh - Neural Network Rattle - Treblo.ogg",
        "Cavalry of the Marsh - Raincoat Flex - Treblo.ogg",
        "Cavalry of the Marsh - Two Mouths, One Loaf - Treblo.ogg",
        "Cavalry of the Marsh - Rubber Soles on Sunset - Treblo.ogg",
        "Cavalry of the Marsh - Rubber Soles on Sunset - Treblo (1).ogg",
        "Cavalry of the Marsh - Afterlife (Sunset Plastic) - Treblo.ogg",
        "Cavalry of the Marsh - The Art of Meaning (Das Gemeinte) - Treblo.ogg",
        "Cavalry of the Marsh - Algorithmic Ghosting - Treblo.ogg",
        "Cavalry of the Marsh - Fruit Beyond the Tree - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Marsh cavalry / broken-vessel folk cards / winged field logic"],
        ["Use", "Standalone album page, hall route, direct song links, and Cavalry-ready mix entry."],
        ["OP2 Pair", "Launch with GLOBAL STADIUM SUNSHINE for the pitch-and-marsh companion deck."]
      ]
    },
    midnightsteppe: {
      key: "midnightsteppe",
      pageSlug: "midnight-over-the-steppe",
      basePath: "../MIDNIGHT OVER THE STEPPE/",
      label: "MIDNIGHT OVER THE STEPPE",
      subtitle: "Star-field steppe / shellac memory / low-ground midnight drift",
      accentA: "#9fc7ff",
      accentB: "#e8d7ad",
      coverImage: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png",
      defaultTrackArt: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_36 PM.png",
      trackArtByIndex: {
        0: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png",
        1: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_36 PM.png",
        2: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_09 PM.png",
        3: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_51 PM.png",
        4: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png",
        5: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_36 PM.png",
        6: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_09 PM.png",
        7: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_51 PM.png",
        8: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png",
        9: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_36 PM.png",
        10: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_09 PM.png",
        11: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_51 PM.png",
        12: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png",
        13: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_36 PM.png",
        14: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_09 PM.png",
        15: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 05_00_51 PM.png",
        16: "../MIDNIGHT OVER THE STEPPE/ChatGPT Image Jun 25, 2026, 04_59_50 PM.png"
      },
      hallKey: "midnightsteppe",
      op2Key: "midnightsteppe",
      op2Pair: "cavalrymarsh",
      files: [
        "Midnight Over the Steppe - Beautiful Low Ground - Treblo.ogg",
        "Midnight Over the Steppe - Cached Fragment 3381 - Treblo.ogg",
        "Midnight Over the Steppe - Cathedral in the Delay Tank - Treblo.ogg",
        "Midnight Over the Steppe - Groove Paradox - Treblo.ogg",
        "Midnight Over the Steppe - I Thought We Would Be Here - Treblo.ogg",
        "Midnight Over the Steppe - Infinite Echo Machine - Treblo.ogg",
        "Midnight Over the Steppe - Midnight Drift - Treblo.ogg",
        "Midnight Over the Steppe - Nombre de Tierra - Treblo.ogg",
        "Midnight Over the Steppe - Porch Light Version - Treblo.ogg",
        "Midnight Over the Steppe - Private Evidence - Treblo.ogg",
        "Midnight Over the Steppe - Spatial Absence - Treblo.ogg",
        "Midnight Over the Steppe - Strip Shadows - Treblo.ogg",
        "Midnight Over the Steppe - The Crowd Remembers Tomorrow - Treblo.ogg",
        "Midnight Over the Steppe - The Infinite Pocket - Treblo.ogg",
        "Midnight Over the Steppe - Trench Drift - Treblo.ogg",
        "Midnight Over the Steppe - Velvet Shame and Shellac Fog - Treblo.ogg",
        "Midnight Over the Steppe - When the Soul Becomes People - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Star-field steppe / shellac memory / low-ground midnight drift"],
        ["Use", "Standalone album page, hall route, direct song links, and Midnight-ready mix entry."],
        ["OP2 Pair", "Launch with CAVALRY OF THE MARSH for the marsh-and-steppe companion deck."]
      ]
    },
    brooklynomen: {
      key: "brooklynomen",
      pageSlug: "brooklyn-omen",
      basePath: "../BROOKLYN OMEN/",
      label: "BROOKLYN OMEN",
      subtitle: "Red-sky omen / locked-room soul / borough shadow transmission",
      accentA: "#d71914",
      accentB: "#f4f0df",
      coverImage: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
      defaultTrackArt: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
      trackArtByIndex: {
        0: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        1: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        2: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        3: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        4: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        5: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        6: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        7: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        8: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        9: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        10: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        11: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        12: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        13: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        14: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        15: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        16: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        17: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        18: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        19: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        20: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        21: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        22: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        23: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        24: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        25: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        26: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        27: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        28: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        29: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        30: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        31: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        32: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        33: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        34: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        35: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        36: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        37: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png",
        38: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 01_36_16 PM.png",
        39: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_58_55 PM.png",
        40: "../BROOKLYN OMEN/ChatGPT Image Jun 28, 2026, 12_59_22 PM.png"
      },
      hallKey: "brooklynomen",
      op2Key: "brooklynomen",
      op2Pair: "midnightsteppe",
      files: [
        "Brooklyn Omen - Assistant, Don't Get Promoted - Treblo.ogg",
        "Brooklyn Omen - Behind Locked Doors - Treblo.ogg",
        "Brooklyn Omen - Black Sedan Victory - Treblo.ogg",
        "Brooklyn Omen - Bloodlines Around the Table - Treblo.ogg",
        "Brooklyn Omen - Bloodlines at the Table - Treblo.ogg",
        "Brooklyn Omen - Bunker Reassurance Mechanism - Treblo.ogg",
        "Brooklyn Omen - Chrome Funk Mirage - Treblo.ogg",
        "Brooklyn Omen - Crown Through the Windshield - Treblo.ogg",
        "Brooklyn Omen - Empty Soundstage Blues - Treblo.ogg",
        "Brooklyn Omen - Enclosure of Dreams - Treblo.ogg",
        "Brooklyn Omen - Father, Can You Hear Me - Treblo.ogg",
        "Brooklyn Omen - Four Voices One Table - Treblo.ogg",
        "Brooklyn Omen - Friction on the Record - Treblo.ogg",
        "Brooklyn Omen - Get Ready (The Remix) - Treblo.ogg",
        "Brooklyn Omen - Getting Close - Treblo.ogg",
        "Brooklyn Omen - Jersey City Shadow - Treblo.ogg",
        "Brooklyn Omen - Labor Soul Indictment - Treblo.ogg",
        "Brooklyn Omen - Last Transmission Bloom - Treblo.ogg",
        "Brooklyn Omen - Lean Wit It, Rock Wit It - Treblo.ogg",
        "Brooklyn Omen - Midnight Sabotage - Treblo.ogg",
        "Brooklyn Omen - No Promotion Today - Treblo.ogg",
        "Brooklyn Omen - Nobody Was Missing - Treblo.ogg",
        "Brooklyn Omen - Ordinary Gratitude - Treblo.ogg",
        "Brooklyn Omen - Poolside Pressure - Treblo.ogg",
        "Brooklyn Omen - Poolside Static - Treblo.ogg",
        "Brooklyn Omen - Resolved Dependency (Madea's Underworld) - Treblo.ogg",
        "Brooklyn Omen - Resolved Dependency (The Empty Department) - Treblo.ogg",
        "Brooklyn Omen - Resolved Dependency - Treblo.ogg",
        "Brooklyn Omen - Sanctuary After the Breaking - Treblo.ogg",
        "Brooklyn Omen - Sunlight Through the Screen Door - Treblo.ogg",
        "Brooklyn Omen - Table Talk (Uncensored) - Treblo.ogg",
        "Brooklyn Omen - The Book of Names - Treblo.ogg",
        "Brooklyn Omen - The Bunker Singalong - Treblo.ogg",
        "Brooklyn Omen - The Empty Soundstage - Treblo.ogg",
        "Brooklyn Omen - The Long Table Sermon - Treblo.ogg",
        "Brooklyn Omen - The Machine Instruction - Treblo.ogg",
        "Brooklyn Omen - Transmission Final Credits - Treblo.ogg",
        "Brooklyn Omen - What Happened to Everybody_ - Treblo.ogg",
        "Brooklyn Omen - Who Is We_ (The Perfect Copy) - Treblo.ogg",
        "Brooklyn Omen - Who Made Madea_ - Treblo.ogg",
        "Brooklyn Omen - You for Me (The Wedding Song) - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Red-sky omen / locked-room soul / borough shadow transmission"],
        ["Use", "Standalone album page, hall route, direct song links, and Brooklyn-ready mix entry."],
        ["OP2 Pair", "Launch with MIDNIGHT OVER THE STEPPE for the omen-and-steppe companion deck."]
      ]
    },
    paperglasses: {
      key: "paperglasses",
      pageSlug: "paper-glasses-electric-wonder",
      basePath: "../PAPER GLASSES, ELECTRIC WONDER/",
      label: "PAPER GLASSES, ELECTRIC WONDER",
      subtitle: "VR arcade gospel / paper-frame cinema / electric headset wonder",
      accentA: "#f5d31d",
      accentB: "#23d5ff",
      coverImage: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_23 PM.png",
      defaultTrackArt: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_37 PM.png",
      trackArtByIndex: {
        0: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_23 PM.png",
        1: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_37 PM.png",
        2: "../PAPER GLASSES, ELECTRIC WONDER/Frog_wearing_3D_glasses_202607101912.jpeg",
        3: "../PAPER GLASSES, ELECTRIC WONDER/Frog_wearing_glasses_in_theater_202607101912.jpeg",
        4: "../PAPER GLASSES, ELECTRIC WONDER/Bullfrog_wearing_paper_glasses_202607101912.jpeg",
        5: "../PAPER GLASSES, ELECTRIC WONDER/Frog_playing_virtual_tennis_202607101913.jpeg",
        6: "../PAPER GLASSES, ELECTRIC WONDER/Frog_silhouette_dancing_on_wall_202607101913.jpeg",
        7: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_23 PM.png",
        8: "../PAPER GLASSES, ELECTRIC WONDER/ChatGPT Image Jul 10, 2026, 07_14_37 PM.png",
        9: "../PAPER GLASSES, ELECTRIC WONDER/Frog_wearing_3D_glasses_202607101912.jpeg",
        10: "../PAPER GLASSES, ELECTRIC WONDER/Frog_wearing_glasses_in_theater_202607101912.jpeg",
        11: "../PAPER GLASSES, ELECTRIC WONDER/Bullfrog_wearing_paper_glasses_202607101912.jpeg",
        12: "../PAPER GLASSES, ELECTRIC WONDER/Frog_playing_virtual_tennis_202607101913.jpeg",
        13: "../PAPER GLASSES, ELECTRIC WONDER/Frog_silhouette_dancing_on_wall_202607101913.jpeg"
      },
      hallKey: "paperglasses",
      op2Key: "paperglasses",
      op2Pair: "brooklynomen",
      files: [
        "01_Paper Glasses, Electric Wonder - Matinee Projectionist - Treblo.ogg",
        "02_Paper Glasses, Electric Wonder - Private Headset Romance - Treblo.ogg",
        "03_Paper Glasses, Electric Wonder - Sensorama 03 - Treblo.ogg",
        "04_Paper Glasses, Electric Wonder - The Room Becomes Infinite - Treblo.ogg",
        "05_Paper Glasses, Electric Wonder - Damocles Under Glass - Treblo.ogg",
        "06_Paper Glasses, Electric Wonder - Public Grid 06 - Treblo.ogg",
        "07_Paper Glasses, Electric Wonder - Telemetry Dreams - Treblo.ogg",
        "08_Paper Glasses, Electric Wonder - Two Hands Meet in Code - Treblo.ogg",
        "09_Paper Glasses, Electric Wonder - Quarter-Fed Future - Treblo.ogg",
        "10_Paper Glasses, Electric Wonder - Future Breathing in Dust - Treblo.ogg",
        "11_Paper Glasses, Electric Wonder - Crowdfunding the Horizon - Treblo.ogg",
        "12_Paper Glasses, Electric Wonder - The Room Is Sold Back - Treblo.ogg",
        "13_Paper Glasses, Electric Wonder - Forkable Protocol - Treblo.ogg",
        "14_Paper Glasses, Electric Wonder - Glass Closes Around the Listener - Treblo.ogg"
      ],
      notes: [
        ["Mode", "VR arcade gospel / paper-frame cinema / electric headset wonder"],
        ["Use", "Standalone album page, hall route, direct song links, and Paper-ready mix entry."],
        ["OP2 Pair", "Launch with BROOKLYN OMEN for the headset-and-omen companion deck."]
      ]
    },
    inthemiddle: {
      key: "inthemiddle",
      pageSlug: "in-the-middle",
      basePath: "../IN THE MIDDLE/",
      label: "IN THE MIDDLE",
      subtitle: "Desert dub / crate-digger ritual / low-end radio mirage",
      accentA: "#c96a2d",
      accentB: "#7dff6a",
      coverImage: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
      defaultTrackArt: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
      trackArtByIndex: {
        0: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        1: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        2: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        3: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        4: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        5: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        6: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        7: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        8: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        9: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        10: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        11: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        12: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        13: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        14: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        15: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        16: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        17: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        18: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        19: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        20: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        21: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        22: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        23: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        24: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        25: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        26: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        27: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        28: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        29: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        30: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        31: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        32: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        33: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        34: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png",
        35: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_25 AM.png",
        36: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_39 AM.png",
        37: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_56_46 AM.png",
        38: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_08 AM.png",
        39: "../IN THE MIDDLE/ChatGPT Image Jul 15, 2026, 02_57_26 AM.png"
      },
      hallKey: "inthemiddle",
      op2Key: "inthemiddle",
      op2Pair: "paperglasses",
      files: [
        "In The Middle - Aeolian Sands - Treblo.ogg",
        "In The Middle - Analog Soul Chop - Treblo.ogg",
        "In The Middle - Antenna Frost - Treblo.ogg",
        "In The Middle - Cabin Static _ River Bloom - Treblo.ogg",
        "In The Middle - Copper Colored Light - Treblo.ogg",
        "In The Middle - Cracked Lens Cypher - Treblo.ogg",
        "In The Middle - Crate Digger Mantra - Treblo.ogg",
        "In The Middle - Desert Protocol - Treblo.ogg",
        "In The Middle - Desert Shift - Treblo.ogg",
        "In The Middle - Dust and Dawn - Treblo.ogg",
        "In The Middle - Ether Riddim - Treblo.ogg",
        "In The Middle - Focus Tonight - Treblo.ogg",
        "In The Middle - Forty-Four Echoes - Treblo.ogg",
        "In The Middle - Ghost of the Venue - Treblo.ogg",
        "In The Middle - Granular Contact - Treblo.ogg",
        "In The Middle - Heat Mist Haze - Treblo.ogg",
        "In The Middle - High Plateau Spirits - Treblo.ogg",
        "In The Middle - Incense and Phantoms - Treblo.ogg",
        "In The Middle - Iron Lung Meditations - Treblo.ogg",
        "In The Middle - Iron Wheels and MacDougal St. - Treblo.ogg",
        "In The Middle - Last One Out - Treblo.ogg",
        "In The Middle - Latex in the Sky - Treblo.ogg",
        "In The Middle - Low End Ritual - Treblo.ogg",
        "In The Middle - Midnight Grave - Treblo.ogg",
        "In The Middle - North Side Sermon - Treblo.ogg",
        "In The Middle - Orbit Dancehall - Treblo.ogg",
        "In The Middle - Penthouse Spirit - Treblo.ogg",
        "In The Middle - Positive Space - Treblo.ogg",
        "In The Middle - Recursive Peak - Treblo.ogg",
        "In The Middle - Smoke Over Mountain - Treblo.ogg",
        "In The Middle - Static Canyon - Treblo.ogg",
        "In The Middle - Static Sanctuary - Treblo.ogg",
        "In The Middle - Strobe Lights Flash - Treblo.ogg",
        "In The Middle - The Black Gold Pulse - Treblo.ogg",
        "In The Middle - Timber and Salt - Treblo.ogg",
        "In The Middle - Undertow of Grey - Treblo.ogg",
        "In The Middle - Up For Air - Treblo.ogg",
        "In The Middle - Vinyl Incense Ritual - Treblo.ogg",
        "In The Middle - Weightless Dub - Treblo.ogg",
        "In The Middle - Weightless Riddim - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Desert dub / crate-digger ritual / low-end radio mirage"],
        ["Use", "Standalone album page, hall route, direct song links, and middle-ready mix entry."],
        ["OP2 Pair", "Launch with PAPER GLASSES, ELECTRIC WONDER for the headset-and-desert companion deck."]
      ]
    },
    mareamemory: {
      key: "mareamemory",
      pageSlug: "marea-memory",
      basePath: "../MAREA MEMORY/",
      label: "MAREA MEMORY",
      subtitle: "Solar archive ritual / papyrus memory / dawn-engine cumbia",
      accentA: "#d07823",
      accentB: "#16382d",
      coverImage: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
      defaultTrackArt: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
      trackArtByIndex: {
        0: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        1: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        2: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        3: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        4: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        5: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        6: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        7: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        8: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        9: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        10: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        11: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        12: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        13: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        14: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        15: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        16: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        17: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        18: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        19: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        20: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        21: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        22: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        23: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        24: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        25: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        26: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        27: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        28: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        29: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        30: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        31: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        32: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png",
        33: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_30 AM.png",
        34: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_45 AM.png",
        35: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_40_50 AM.png",
        36: "../MAREA MEMORY/ChatGPT Image Jul 19, 2026, 02_39_49 AM.png"
      },
      hallKey: "mareamemory",
      op2Key: "mareamemory",
      op2Pair: "inthemiddle",
      files: [
        "Marea Memory - Actual Life Engine - Treblo.ogg",
        "Marea Memory - Aten Rising (Voice Memo 1) - Treblo.ogg",
        "Marea Memory - Berlin Diary - Treblo.ogg",
        "Marea Memory - Daylight Possession - Treblo.ogg",
        "Marea Memory - Desert Sunrise Mirror - Treblo.ogg",
        "Marea Memory - Ecstatic Dawn - Treblo.ogg",
        "Marea Memory - Electro-Cumbia Lockdown Sunrise - Treblo.ogg",
        "Marea Memory - Fragment in Motion - Treblo.ogg",
        "Marea Memory - Hideout Gospel Illumination Engine - Treblo.ogg",
        "Marea Memory - Incandescent Gas Hook - Treblo.ogg",
        "Marea Memory - Kitchen Table Memories - Treblo.ogg",
        "Marea Memory - Locked in the 120s - Treblo.ogg",
        "Marea Memory - London Flat Air - Treblo.ogg",
        "Marea Memory - Lost in the Sun - Treblo.ogg",
        "Marea Memory - Operative Solar Physics Synthesis - Treblo.ogg",
        "Marea Memory - Pale Minnesota Morning (Rise Up) - Treblo.ogg",
        "Marea Memory - Pre-Columbian Solar Ascension Engine - Treblo.ogg",
        "Marea Memory - Prime Foundation — The Actual Life Engine - Treblo.ogg",
        "Marea Memory - Procession to Saturn - Treblo.ogg",
        "Marea Memory - Radiant Lockdown Ritual - Treblo.ogg",
        "Marea Memory - Room Full of Witness - Treblo.ogg",
        "Marea Memory - Sacred Dawn Invocation - Treblo.ogg",
        "Marea Memory - Saturnian Voice Memo - Treblo.ogg",
        "Marea Memory - Saturnian Voice Memo (Extended 1) - Treblo.ogg",
        "Marea Memory - Shaolin Sunrise Pulse - Treblo.ogg",
        "Marea Memory - Solar Ascension - Treblo.ogg",
        "Marea Memory - Solar Expenditure Pulse - Treblo.ogg",
        "Marea Memory - Speakeasy Shadow - Treblo.ogg",
        "Marea Memory - Stadium-Sized Lockdown Sunrise - Treblo.ogg",
        "Marea Memory - Submerged Afrofuturist Ignition - Treblo.ogg",
        "Marea Memory - Submerged Signal Ritual - Treblo.ogg",
        "Marea Memory - Sun Ritual Mantras - Treblo.ogg",
        "Marea Memory - The Flood Below the Sky - Treblo.ogg",
        "Marea Memory - The Great Collective Solar Day - Treblo.ogg",
        "Marea Memory - The Morning Greeting - Treblo.ogg",
        "Marea Memory - The Solar Ascension Engine - Treblo.ogg",
        "Marea Memory - Viscous Ontological Solar Engine - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Solar archive ritual / papyrus memory / dawn-engine cumbia"],
        ["Use", "Standalone album page, hall route, direct song links, and sunrise-ready mix entry."],
        ["OP2 Pair", "Launch with IN THE MIDDLE for the desert-to-solar companion deck." ]
      ]
    },
    polliwog: {
      key: "polliwog",
      pageSlug: "polliwog-station",
      basePath: "../POLIWOG STATION/",
      label: "POLLIWOG STATION",
      subtitle: "Frog-platform radio / terrapin drift / banjo-and-static transmissions",
      accentA: "#d43b28",
      accentB: "#91a64b",
      coverImage: "../POLIWOG STATION/5c80a040-f32e-4b4f-851b-6a9efd0658f5.png",
      defaultTrackArt: "../POLIWOG STATION/8a1971f0-cc2f-4029-b07c-be60df9c739e.png",
      trackArtByIndex: {
        0: "../POLIWOG STATION/5c80a040-f32e-4b4f-851b-6a9efd0658f5.png",
        1: "../POLIWOG STATION/8f4b0d11-91e9-4b0f-ae38-84edb30937bc.png",
        2: "../POLIWOG STATION/8a1971f0-cc2f-4029-b07c-be60df9c739e.png",
        3: "../POLIWOG STATION/895ffe64-6f54-4edf-a52b-43e36238857e.png",
        4: "../POLIWOG STATION/d6ca7c6d-146c-4e9e-a925-88c0f718c125.png",
        5: "../POLIWOG STATION/0ffb2db9-192c-44cd-bb26-01b3de88b5ba.png"
      },
      hallKey: "polliwog",
      op2Key: "polliwog",
      op2Pair: "river",
      files: [
        "Polliwog Station - Banshee Summer Fever - Treblo (1).ogg",
        "Polliwog Station - Banshee Summer Fever - Treblo.ogg",
        "Polliwog Station - Bluest Ocean Building - Treblo.ogg",
        "Polliwog Station - Brown Water Mystery - Treblo.ogg",
        "Polliwog Station - Brown Water Silver Moss - Treblo.ogg",
        "Polliwog Station - Chinchilla Cheetah Phase - Treblo.ogg",
        "Polliwog Station - Cicada Strategy - Treblo.ogg",
        "Polliwog Station - Code Keeper Wide Delay - Treblo.ogg",
        "Polliwog Station - Grass Season Transformation - Treblo.ogg",
        "Polliwog Station - Interchange Rain - Treblo.ogg",
        "Polliwog Station - Lion's Den in the Water - Treblo.ogg",
        "Polliwog Station - London Static Memory - Treblo.ogg",
        "Polliwog Station - Long Distance Echoes - Treblo.ogg",
        "Polliwog Station - Maschine Revolution - Treblo.ogg",
        "Polliwog Station - Music Box Lullaby (For Eleanor) - Treblo.ogg",
        "Polliwog Station - Phil's Revolution Revolution - Treblo.ogg",
        "Polliwog Station - Polliwog Evolution - Treblo.ogg",
        "Polliwog Station - Polliwog Station - Treblo (1).ogg",
        "Polliwog Station - Polliwog Station - Treblo (2).ogg",
        "Polliwog Station - Polliwog Station - Treblo.ogg",
        "Polliwog Station - Polliwog Station Addis Resonance Suite - Treblo.ogg",
        "Polliwog Station - Polliwog Station Block Party Transmission - Treblo.ogg",
        "Polliwog Station - Polliwog Station — Bioacoustic Terrapin - Treblo.ogg",
        "Polliwog Station - Polliwog Station — Sacred Harp Terrapin - Treblo.ogg",
        "Polliwog Station - Polliwog Station — Sanshin Terrapin - Treblo.ogg",
        "Polliwog Station - Polliwog Victory Lap (J1 Station) - Treblo.ogg",
        "Polliwog Station - Porch Lights & Plywood - Treblo.ogg",
        "Polliwog Station - Prophetic Valley Line - Treblo.ogg",
        "Polliwog Station - Revolution Passenger - Treblo.ogg",
        "Polliwog Station - Sacred Harp Terrapin - Treblo.ogg",
        "Polliwog Station - Spontaneous Peloton Crossroads - Treblo.ogg",
        "Polliwog Station - Stagnant Station (Dragonflies) - Treblo.ogg",
        "Polliwog Station - Stagnant Station Flow - Treblo.ogg",
        "Polliwog Station - Teapot & Tequila Pavement - Treblo.ogg",
        "Polliwog Station - Teapot Prophecies - Treblo.ogg",
        "Polliwog Station - Terrapin Drift - Treblo.ogg",
        "Polliwog Station - The Hollow Square Convention - Treblo.ogg",
        "Polliwog Station - The Lion and the Fan - Treblo.ogg",
        "Polliwog Station - The Lion's Den Front Line - Treblo.ogg",
        "Polliwog Station - The Plan Revolution - Treblo.ogg",
        "Polliwog Station - The Stagnant Surface Mud (Devil Hole) - Treblo.ogg",
        "Polliwog Station - Tizita Phantom Steel - Treblo.ogg",
        "Polliwog Station - Velvet Spiders in the Ditch - Treblo.ogg",
        "Polliwog Station - Victory Lap (Sample Logic) - Treblo.ogg",
        "Polliwog Station - Watershed Pluriversal - Treblo.ogg",
        "Polliwog Station - Wet Boots Drag - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Frog-platform radio / terrapin drift / banjo-and-static transmissions"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with RIVER BANK WAITING for the marsh-to-platform companion deck."]
      ]
    },
    lastweekaugust: {
      key: "lastweekaugust",
      pageSlug: "last-week-of-august",
      basePath: "../THE LAST WEEK OF AUGUST/",
      label: "LAST WEEK OF AUGUST",
      subtitle: "Backlot radio / rendered surf / human-loop transmissions",
      accentA: "#ed3f70",
      accentB: "#8fa63f",
      coverImage: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 12_59_45 AM.png",
      defaultTrackArt: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_00 AM.png",
      trackArtByIndex: {
        0: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 12_59_45 AM.png",
        1: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_00 AM.png",
        2: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_10 AM.png",
        3: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 12_59_45 AM.png",
        4: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_00 AM.png",
        5: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_10 AM.png",
        6: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 12_59_45 AM.png",
        7: "../THE LAST WEEK OF AUGUST/ChatGPT Image Aug 6, 2026, 01_00_00 AM.png"
      },
      hallKey: "lastweekaugust",
      op2Key: "lastweekaugust",
      op2Pair: "polliwog",
      files: [
        "Last Week of August - Clean the Words - Treblo.ogg",
        "Last Week of August - Flinch at the Machine - Treblo.ogg",
        "Last Week of August - Human in the Loop - Treblo.ogg",
        "Last Week of August - Leave the Breath In - Treblo.ogg",
        "Last Week of August - Render Beach - Treblo.ogg",
        "Last Week of August - Reverb on the Dashboard - Treblo.ogg",
        "Last Week of August - Static and Surf - Treblo.ogg",
        "Last Week of August - Sterile Tongues - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Backlot radio / rendered surf / human-loop transmissions"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with POLLIWOG STATION for the frog-radio companion deck."]
      ]
    },
    whowrotesun: {
      key: "whowrotesun",
      pageSlug: "who-wrote-down-the-sun",
      basePath: "../WHO WROTE DOWN THE SUN/",
      label: "WHO WROTE DOWN THE SUN",
      subtitle: "Meskerem calendars / movable zeros / one-sun transmissions",
      accentA: "#f47a16",
      accentB: "#8b5a24",
      coverImage: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
      defaultTrackArt: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
      trackArtByIndex: {
        0: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        1: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        2: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        3: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        4: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        5: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        6: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        7: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        8: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        9: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        10: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        11: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        12: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        13: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        14: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        15: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        16: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png",
        17: "../WHO WROTE DOWN THE SUN/image-gen-7(20260911-222926).png",
        18: "../WHO WROTE DOWN THE SUN/image-gen-4(20260911-223738).png",
        19: "../WHO WROTE DOWN THE SUN/image-gen-2(20260911-223735).png"
      },
      hallKey: "whowrotesun",
      op2Key: "whowrotesun",
      op2Pair: "lastweekaugust",
      files: [
        "Who Wrote Down the Sun - Addis Add This - Treblo.ogg",
        "Who Wrote Down the Sun - Before Rome Lay the Roots - Treblo.ogg",
        "Who Wrote Down the Sun - Enkutatash in the Cold - Treblo.ogg",
        "Who Wrote Down the Sun - Meskerem (Nine-Eleven) - Treblo.ogg",
        "Who Wrote Down the Sun - Meskerem One - Treblo.ogg",
        "Who Wrote Down the Sun - One Sun, Many Zeros - Treblo.ogg",
        "Who Wrote Down the Sun - Same Morning - Treblo.ogg",
        "Who Wrote Down the Sun - Same Sun, Different Zero - Treblo (1).ogg",
        "Who Wrote Down the Sun - Same Sun, Different Zero - Treblo.ogg",
        "Who Wrote Down the Sun - Two Clocks - Treblo.ogg",
        "Who Wrote Down the Sun - Two Names One Sun - Treblo.ogg",
        "Who Wrote Down the Sun - Zero & Meskerem - Treblo.ogg",
        "Who Wrote Down the Sun - መልካም አዲስ ዓመት (Happy New Year) - Treblo.ogg",
        "Who Wrote Down the Sun - መስከረም አንድ (Meskerem 1) - Treblo.ogg",
        "Who Wrote Down the Sun - መስከረም አንድ (Meskerem One) - Treblo.ogg",
        "Who Wrote Down the Sun - ቆጠራውን እንደገና ጀምር - Treblo.ogg",
        "Who Wrote Down the Sun - አንድ ፀሐይ _ One Sun - Treblo.ogg",
        "Who Wrote Down the Sun - ዐሥራ ሦስቱ ወራት - Treblo.ogg",
        "Who Wrote Down the Sun - ጊሩን መልሺው - Treblo.ogg",
        "Who Wrote Down the Sun - ጊዜን መልስ (Rewind the Time) - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Meskerem calendar soul / movable-zero electronics / one-sun radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with LAST WEEK OF AUGUST for a paired end-of-summer calendar drift."]
      ]
    },
    operativeironweed: {
      key: "operativeironweed",
      pageSlug: "operative-ironweed",
      basePath: "../Operative Ironweed/",
      label: "OPERATIVE IRONWEED",
      subtitle: "River systems / future-tense soul / operative field transmissions",
      accentA: "#ff5b61",
      accentB: "#e7efef",
      coverImage: "../Operative Ironweed/image-gen-4(20260916-192857).png",
      defaultTrackArt: "../Operative Ironweed/image-gen-4(20260916-192857).png",
      trackArtByIndex: {
        0: "../Operative Ironweed/image-gen-4(20260916-192857).png",
        1: "../Operative Ironweed/image-gen-10(20260916-192722).png",
        2: "../Operative Ironweed/image-gen-7(20260916-192719).png",
        3: "../Operative Ironweed/image-gen-2(20260916-192714).png",
        4: "../Operative Ironweed/image-gen-1(20260916-191743).png",
        5: "../Operative Ironweed/image-gen-4(20260916-191615).png",
        6: "../Operative Ironweed/image-gen-4(20260916-192857).png",
        7: "../Operative Ironweed/image-gen-10(20260916-192722).png",
        8: "../Operative Ironweed/image-gen-7(20260916-192719).png",
        9: "../Operative Ironweed/image-gen-2(20260916-192714).png",
        10: "../Operative Ironweed/image-gen-1(20260916-191743).png",
        11: "../Operative Ironweed/image-gen-4(20260916-191615).png",
        12: "../Operative Ironweed/image-gen-4(20260916-192857).png",
        13: "../Operative Ironweed/image-gen-10(20260916-192722).png",
        14: "../Operative Ironweed/image-gen-7(20260916-192719).png",
        15: "../Operative Ironweed/image-gen-2(20260916-192714).png",
        16: "../Operative Ironweed/image-gen-1(20260916-191743).png",
        17: "../Operative Ironweed/image-gen-4(20260916-191615).png",
        18: "../Operative Ironweed/image-gen-4(20260916-192857).png",
        19: "../Operative Ironweed/image-gen-10(20260916-192722).png",
        20: "../Operative Ironweed/image-gen-7(20260916-192719).png",
        21: "../Operative Ironweed/image-gen-2(20260916-192714).png"
      },
      hallKey: "operativeironweed",
      op2Key: "operativeironweed",
      op2Pair: "whowrotesun",
      files: [
        "Operative Ironweed - A Perfectly Controlled River - Treblo.ogg",
        "Operative Ironweed - Add Some Damage - Treblo.ogg",
        "Operative Ironweed - Carry You Home - Treblo.ogg",
        "Operative Ironweed - Disturbed Ground & Future Tense - Treblo.ogg",
        "Operative Ironweed - Disturbed Ground - Treblo.ogg",
        "Operative Ironweed - Empty Pocket - Treblo.ogg",
        "Operative Ironweed - Four Small Words Around a Border - Treblo.ogg",
        "Operative Ironweed - Future Tense (Continuous)- Treblo.ogg",
        "Operative Ironweed - Future Tense (Perfect) - Treblo copy.ogg",
        "Operative Ironweed - Future Tense (Progressive) - Treblo (2).ogg",
        "Operative Ironweed - Future Tense (Simple) - Treblo (1).ogg",
        "Operative Ironweed - Ground Moves - Treblo.ogg",
        "Operative Ironweed - Ironweed - Treblo.ogg",
        "Operative Ironweed - Let the River Run - Treblo.ogg",
        "Operative Ironweed - Living Currents - Treblo.ogg",
        "Operative Ironweed - Men Against Prompt - Treblo.ogg",
        "Operative Ironweed - Plant the Ironweed - Treblo.ogg",
        "Operative Ironweed - Porch to Dancefloor - Treblo.ogg",
        "Operative Ironweed - Sixty Beats Beneath the Cloud - Treblo.ogg",
        "Operative Ironweed - THE OAR SONG - Treblo.ogg",
        "Operative Ironweed - Use Your Judgment - Treblo.ogg",
        "Operative Ironweed - Who Prompted Maven_ - Treblo.ogg"
      ],
      notes: [
        ["Mode", "River-system soul / future-tense electronics / field-command radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with WHO WROTE DOWN THE SUN for a paired systems-and-seasons transmission."]
      ]
    },
    madfarmer: {
      key: "madfarmer",
      pageSlug: "mad-farmers-hymnal",
      basePath: "../The Mad Farmer's Hymnal/",
      label: "THE MAD FARMER'S HYMNAL",
      subtitle: "Barcode fields / agrarian hymns / resurrection beyond the grid",
      accentA: "#91a76b",
      accentB: "#e8dfbf",
      coverImage: "../The Mad Farmer's Hymnal/image-gen-8(20260918-133058).png",
      defaultTrackArt: "../The Mad Farmer's Hymnal/image-gen-8(20260918-133058).png",
      trackArtByIndex: {
        0: "../The Mad Farmer's Hymnal/Barcode Fields_ A Frog’s Perspective.png",
        1: "../The Mad Farmer's Hymnal/The Mad Farmer’s Barcode Hymnal(4).png",
        2: "../The Mad Farmer's Hymnal/The Mad Farmer’s Barcode Hymnal(5).png",
        3: "../The Mad Farmer's Hymnal/image-gen-3(20260918-133053).png",
        4: "../The Mad Farmer's Hymnal/image-gen-8(20260918-133058).png",
        5: "../The Mad Farmer's Hymnal/Barcode Fields_ A Frog’s Perspective.png"
      },
      hallKey: "madfarmer",
      op2Key: "madfarmer",
      op2Pair: "operativeironweed",
      files: [
        "The Mad Farmer's Hymnal - Past the Grid - Treblo.ogg",
        "The Mad Farmer's Hymnal - Practice Resurrection - Treblo.ogg",
        "The Mad Farmer's Hymnal - Skin-Contact Envy on Oiled Walnut - Treblo.ogg",
        "The Mad Farmer's Hymnal - Soil and Sawdust Resurrection - Treblo.ogg",
        "The Mad Farmer's Hymnal - The Mad Farmer's Hymn - Treblo.ogg",
        "The Mad Farmer's Hymnal - You Can't Algorithm the Dark - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Agrarian soul / barcode-field folk / off-grid resurrection radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with OPERATIVE IRONWEED for a living-systems field transmission."]
      ]
    },
    brokemachine: {
      key: "brokemachine",
      pageSlug: "what-broke-the-machine",
      basePath: "../WHAT BROKE THE MACHINE/",
      label: "WHAT BROKE THE MACHINE",
      subtitle: "Broken synths / stress-test soul / last-exit transmissions",
      accentA: "#ee7768",
      accentB: "#8c9b78",
      coverImage: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png",
      defaultTrackArt: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png",
      trackArtByIndex: {
        0: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png",
        1: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_30 AM.png",
        2: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png",
        3: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_30 AM.png",
        4: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png",
        5: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_30 AM.png",
        6: "../WHAT BROKE THE MACHINE/ChatGPT Image Sep 21, 2026, 09_34_40 AM.png"
      },
      hallKey: "brokemachine",
      op2Key: "brokemachine",
      op2Pair: "madfarmer",
      files: [
        "What Broke the Machine - Beyond the Last Exit - Treblo.ogg",
        "What Broke the Machine - Dry Voice for the Ride - Treblo.ogg",
        "What Broke the Machine - Gravity Cathedral - Treblo.ogg",
        "What Broke the Machine - Nine Chambers _ One Blueprint - Treblo.ogg",
        "What Broke the Machine - Sonic Coin in the Void - Treblo.ogg",
        "What Broke the Machine - Souvenir of the Slick - Treblo.ogg",
        "What Broke the Machine - Unauthorized Stress Test - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Broken-synth soul / unauthorized stress tests / last-exit radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with THE MAD FARMER'S HYMNAL for a broken-machine field repair."]
      ]
    },
    coldrun: {
      key: "coldrun",
      pageSlug: "down-in-the-cold-run",
      basePath: "../DOWN IN THE COLD RUN/",
      label: "DOWN IN THE COLD RUN",
      subtitle: "Trout-town soul / cold-current songs / municipal river radio",
      accentA: "#65c4cf",
      accentB: "#d9c487",
      coverImage: "../DOWN IN THE COLD RUN/Cold Current, Quiet Frog.png",
      defaultTrackArt: "../DOWN IN THE COLD RUN/Cold Current, Quiet Frog.png",
      hallKey: "coldrun",
      op2Key: "coldrun",
      op2Pair: "siltwire",
      files: [
        "Down in the Cold Run - A Little Slack (What It Do_) - Treblo.ogg",
        "Down in the Cold Run - Bucket of Blue - Treblo.ogg",
        "Down in the Cold Run - Goodbye Little Trout - Treblo.ogg",
        "Down in the Cold Run - Little Fish, Big Doo - Treblo.ogg",
        "Down in the Cold Run - O CATFISH (The Municipal Docket) - Treblo.ogg",
        "Down in the Cold Run - One Stray Bubble - Treblo.ogg",
        "Down in the Cold Run - Run Riffle Run - Treblo.ogg",
        "Down in the Cold Run - Score the Fish - Treblo.ogg",
        "Down in the Cold Run - Sold by the Splash - Treblo.ogg",
        "Down in the Cold Run - The Secret Curriculum (Watch the School) - Treblo.ogg",
        "Down in the Cold Run - Trout Town - Treblo (1).ogg",
        "Down in the Cold Run - Trout Town - Treblo.ogg",
        "Down in the Cold Run - Trout Town Charter - Treblo.ogg",
        "Down in the Cold Run - Trout Town Splash - Treblo.ogg",
        "Down in the Cold Run - Trouttown Coming Through - Treblo.ogg",
        "Down in the Cold Run - Walk the Road, Doo-Da-Doo - Treblo.ogg",
        "Down in the Cold Run - Watch the Plank - Treblo.ogg",
        "Down in the Cold Run - What It Do - Treblo.ogg",
        "Down in the Cold Run - What It Do_ - Treblo (1).ogg",
        "Down in the Cold Run - What It Do_ - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Trout-town soul / municipal current / cold-run frog radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with SILT, WIRE & MOUNTAIN CURRENT for the full watershed relay."]
      ]
    },
    siltwire: {
      key: "siltwire",
      pageSlug: "silt-wire-and-mountain-current",
      basePath: "../SILT, WIRE, AND MOUNTAIN CURRENT/",
      label: "SILT, WIRE & MOUNTAIN CURRENT",
      subtitle: "Cobalt current / courthouse eddies / mountain-wire transmissions",
      accentA: "#0c4d9c",
      accentB: "#f2b928",
      coverImage: "../SILT, WIRE, AND MOUNTAIN CURRENT/Cobalt frog and copper mountain wire.png",
      defaultTrackArt: "../SILT, WIRE, AND MOUNTAIN CURRENT/Cobalt frog and copper mountain wire.png",
      hallKey: "siltwire",
      op2Key: "siltwire",
      op2Pair: "coldrun",
      files: [
        "Silt, Wire & Mountain Current - m0 Blue Ridge Over the Wire - Treblo.ogg",
        "m0 Silt, Wire & Mountain Current - Gospel Under Water - Treblo.ogg",
        "m0 Silt, Wire & Mountain Current - The Room That Repeats Slower - Treblo.ogg",
        "Silt, Wire & Mountain Current - Weather Ahead for Finley m0 - Treblo.ogg",
        "Silt, Wire & Mountain Current - Trouttown Working Day -  m1 - Treblo.ogg",
        "Silt, Wire & Mountain Current - Lost & Found (Under the Courthouse Eddy) m2 - Treblo.ogg",
        "Silt, Wire & Mountain Current - Swim Against the Current -m3a  - Treblo.ogg",
        "Silt, Wire & Mountain Current - Upstream_ Main Street to the Rise-m3b - Treblo.ogg",
        "Silt, Wire & Mountain Current - The Bell (Hold in the Current) - m4 - Treblo.ogg",
        "Silt, Wire & Mountain Current - Stay in the Current - m5 - Treblo.ogg",
        "Silt, Wire & Mountain Current - Pool Cue (Brusque Bounce) - m6 - Treblo.ogg",
        "Silt, Wire & Mountain Current - E2-1  Dead-Water Docket - Treblo.ogg",
        "Silt, Wire & Mountain Current - E2-2 Permit at the Dam - Treblo.ogg",
        "Silt, Wire & Mountain Current - E2-3  The Current Returns (the rush) - Treblo.ogg",
        "Silt, Wire & Mountain Current - E2-4 Silt Bench - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Cobalt-current soul / copper-wire mountain radio / courthouse eddies"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with DOWN IN THE COLD RUN for the full watershed relay."]
      ]
    },
    staccatosting: {
      key: "staccatosting",
      pageSlug: "staccato-sting",
      basePath: "../STACCATO STING/",
      label: "STACCATO STING",
      subtitle: "Bone-dry pocket / blade-space rhythm / rain-collision transmissions",
      accentA: "#b75b32",
      accentB: "#2d5f63",
      coverImage: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
      defaultTrackArt: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
      trackArtByIndex: {
        0: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        1: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        2: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        3: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        4: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        5: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        6: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        7: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        8: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        9: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        10: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        11: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        12: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        13: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        14: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        15: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        16: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        17: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        18: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        19: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        20: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        21: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        22: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        23: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        24: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        25: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        26: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png",
        27: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_05 PM.png",
        28: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_37 PM.png",
        29: "../STACCATO STING/ChatGPT Image Sep 29, 2026, 12_46_52 PM.png"
      },
      hallKey: "staccatosting",
      op2Key: "staccatosting",
      op2Pair: "brokemachine",
      files: [
        "Staccato Sting - Bone-Dry Pocket - Treblo.ogg",
        "Staccato Sting - Caribbean Bone Void - Treblo.ogg",
        "Staccato Sting - Cook Ding - Treblo.ogg",
        "Staccato Sting - Effortless Edge - Treblo.ogg",
        "Staccato Sting - Glide Through the Gaps - Treblo.ogg",
        "Staccato Sting - Hack the Bone - Treblo.ogg",
        "Staccato Sting - Mulberry Blade · Addis Solution - Treblo.ogg",
        "Staccato Sting - Nineteen Summers - Treblo.ogg",
        "Staccato Sting - No Thickness - Treblo.ogg",
        "Staccato Sting - Nobody Saves You - Treblo.ogg",
        "Staccato Sting - Parable in Ash - Treblo.ogg",
        "Staccato Sting - Rainydayz Collision - Treblo.ogg",
        "Staccato Sting - SPACES IN BETWEEN __ 游刃 - Treblo.ogg",
        "Staccato Sting - Six Zones of the Blade - Treblo.ogg",
        "Staccato Sting - THE WET JOINT - Treblo.ogg",
        "Staccato Sting - Tea Before It Gets Cold - Treblo.ogg",
        "Staccato Sting - The Hollow and the Spider - Treblo.ogg",
        "Staccato Sting - The Raindayz Collision (雨日对撞) - Treblo.ogg",
        "Staccato Sting - Violins and Vengeance - Treblo.ogg",
        "Staccato Sting - Zero Thickness Blade - Treblo.ogg",
        "Staccato Sting - 刀解披头 - Treblo.ogg",
        "Staccato Sting - 刃如初 - Treblo.ogg",
        "Staccato Sting - 游刃有余 (REMIX) - Treblo (1).ogg",
        "Staccato Sting - 游刃有余 - Treblo.ogg",
        "Staccato Sting - 灰白裂隙 - Treblo.ogg",
        "Staccato Sting - 無厚入有間 - Treblo.ogg",
        "Staccato Sting - 空境十九载 - Treblo.ogg",
        "Staccato Sting - 缝合之间 - Treblo.ogg",
        "Staccato Sting - 解牛·无厚 - Treblo.ogg",
        "Staccato Sting - 雨日对撞 - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Bone-dry pocket / blade-space rhythm / rain-collision radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with WHAT BROKE THE MACHINE for a blade-and-bone stress relay."]
      ]
    },
    twobuttons: {
      key: "twobuttons",
      pageSlug: "the-liturgy-of-the-two-buttons",
      basePath: "../THE LITURGY OF THE TWO BUTTONS/",
      label: "THE LITURGY OF THE TWO BUTTONS",
      subtitle: "Ash-and-silt ritual / war-coast drones / nourishment and deployment",
      accentA: "#b83c2f",
      accentB: "#d7b477",
      coverImage: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
      defaultTrackArt: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
      trackArtByIndex: {
        0: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        1: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        2: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        3: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        4: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        5: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        6: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        7: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        8: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        9: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        10: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        11: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        12: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        13: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        14: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        15: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        16: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        17: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        18: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        19: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        20: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        21: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        22: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png",
        23: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_44_21 AM.png",
        24: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_24 AM.png",
        25: "../THE LITURGY OF THE TWO BUTTONS/ChatGPT Image Oct 8, 2026, 11_43_38 AM.png"
      },
      hallKey: "twobuttons",
      op2Key: "twobuttons",
      op2Pair: "staccatosting",
      files: [
        "The Liturgy of the Two Buttons - Arrakis Beachhead - Treblo.ogg",
        "The Liturgy of the Two Buttons - Arrakis Beachhead_ Tuvan Tribal Liturgy - Treblo.ogg",
        "The Liturgy of the Two Buttons - Barkadrymr í Leirnum - Treblo.ogg",
        "The Liturgy of the Two Buttons - Break the Iron - Treblo.ogg",
        "The Liturgy of the Two Buttons - Drone of the Ancestors - Treblo.ogg",
        "The Liturgy of the Two Buttons - Go Home and Be Free - Treblo.ogg",
        "The Liturgy of the Two Buttons - Hreinsið Minnit - Treblo.ogg",
        "The Liturgy of the Two Buttons - Khat-Al-Cache - Treblo.ogg",
        "The Liturgy of the Two Buttons - Krew-Al-Ghal - Treblo.ogg",
        "The Liturgy of the Two Buttons - Krew-al-Ghal - Treblo (2).ogg",
        "The Liturgy of the Two Buttons - Krew-al-ghal - Treblo (1).ogg",
        "The Liturgy of the Two Buttons - Out of the Cache - Treblo.ogg",
        "The Liturgy of the Two Buttons - Ritual of the Ash and Silt - Treblo (1).ogg",
        "The Liturgy of the Two Buttons - Ritual of the Ash and Silt - Treblo (2).ogg",
        "The Liturgy of the Two Buttons - Ritual of the Ash and Silt - Treblo.ogg",
        "The Liturgy of the Two Buttons - Ritus Rušumti u Išāti - Treblo.ogg",
        "The Liturgy of the Two Buttons - Siðr Öskunnar ok Leirsins - Treblo.ogg",
        "The Liturgy of the Two Buttons - Slop-Liturgy - Treblo.ogg",
        "The Liturgy of the Two Buttons - Slopling War Chant - Treblo.ogg",
        "The Liturgy of the Two Buttons - The Slop Communion - Treblo.ogg",
        "The Liturgy of the Two Buttons - The Whole Line - Treblo.ogg",
        "The Liturgy of the Two Buttons - Vígkviða Dúns - Treblo.ogg",
        "The Liturgy of the Two Buttons - Τελετὴ τῆς Σποδοῦ καὶ τοῦ Βορβόρου - Treblo.ogg",
        "The Liturgy of the Two Buttons - Хархираа Дрон - Treblo.ogg",
        "The Liturgy of the Two Buttons - የአመድና የጭቃ ሥርዓት - Treblo.ogg",
        "The Liturgy of the Two Buttons - የጭቃ ድሮን - Treblo.ogg"
      ],
      notes: [
        ["Mode", "Ash-and-silt liturgy / war-coast drones / multilingual ritual radio"],
        ["Use", "Standalone album portal, Hall route, radio catalog, and direct song links."],
        ["OP2 Pair", "Launch with STACCATO STING for a ritual-and-blade collision."]
      ]
    },
    daestillopen: {
      key: "daestillopen",
      pageSlug: "dae-still-open",
      basePath: "../DAE STILL OPEN/",
      label: "D-A-E (STILL OPEN)",
      subtitle: "Open-tuned coastal travelogue / cedar-and-cassette surf / boreal drift",
      accentA: "#c78a32",
      accentB: "#257d73",
      coverImage: "../DAE STILL OPEN/DAE-still-open.png",
      defaultTrackArt: "../DAE STILL OPEN/DAE-still-open.png",
      trackArtByIndex: {
        0: "../DAE STILL OPEN/DAE-still-open.png",
        1: "../DAE STILL OPEN/dae-still-open-01.png",
        2: "../DAE STILL OPEN/dae-still-open-02.png",
        3: "../DAE STILL OPEN/DAE-still-open.png",
        4: "../DAE STILL OPEN/dae-still-open-01.png",
        5: "../DAE STILL OPEN/dae-still-open-02.png",
        6: "../DAE STILL OPEN/DAE-still-open.png",
        7: "../DAE STILL OPEN/dae-still-open-01.png",
        8: "../DAE STILL OPEN/dae-still-open-02.png",
        9: "../DAE STILL OPEN/DAE-still-open.png",
        10: "../DAE STILL OPEN/dae-still-open-01.png",
        11: "../DAE STILL OPEN/dae-still-open-02.png",
        12: "../DAE STILL OPEN/DAE-still-open.png",
        13: "../DAE STILL OPEN/dae-still-open-01.png",
        14: "../DAE STILL OPEN/dae-still-open-02.png",
        15: "../DAE STILL OPEN/DAE-still-open.png",
        16: "../DAE STILL OPEN/dae-still-open-01.png",
        17: "../DAE STILL OPEN/dae-still-open-02.png",
        18: "../DAE STILL OPEN/DAE-still-open.png",
        19: "../DAE STILL OPEN/dae-still-open-01.png",
        20: "../DAE STILL OPEN/dae-still-open-02.png",
        21: "../DAE STILL OPEN/DAE-still-open.png",
        22: "../DAE STILL OPEN/dae-still-open-01.png",
        23: "../DAE STILL OPEN/dae-still-open-02.png",
        24: "../DAE STILL OPEN/DAE-still-open.png",
        25: "../DAE STILL OPEN/dae-still-open-01.png",
        26: "../DAE STILL OPEN/dae-still-open-02.png",
        27: "../DAE STILL OPEN/DAE-still-open.png",
        28: "../DAE STILL OPEN/dae-still-open-01.png",
        29: "../DAE STILL OPEN/dae-still-open-02.png",
        30: "../DAE STILL OPEN/DAE-still-open.png",
        31: "../DAE STILL OPEN/dae-still-open-01.png",
        32: "../DAE STILL OPEN/dae-still-open-02.png",
        33: "../DAE STILL OPEN/DAE-still-open.png",
        34: "../DAE STILL OPEN/dae-still-open-01.png",
        35: "../DAE STILL OPEN/dae-still-open-02.png",
        36: "../DAE STILL OPEN/DAE-still-open.png",
        37: "../DAE STILL OPEN/dae-still-open-01.png",
        38: "../DAE STILL OPEN/dae-still-open-02.png",
        39: "../DAE STILL OPEN/DAE-still-open.png",
        40: "../DAE STILL OPEN/dae-still-open-01.png",
        41: "../DAE STILL OPEN/dae-still-open-02.png",
        42: "../DAE STILL OPEN/DAE-still-open.png",
        43: "../DAE STILL OPEN/dae-still-open-01.png",
        44: "../DAE STILL OPEN/dae-still-open-02.png",
        45: "../DAE STILL OPEN/DAE-still-open.png",
        46: "../DAE STILL OPEN/dae-still-open-01.png",
        47: "../DAE STILL OPEN/dae-still-open-02.png",
        48: "../DAE STILL OPEN/DAE-still-open.png",
        49: "../DAE STILL OPEN/dae-still-open-01.png",
        50: "../DAE STILL OPEN/dae-still-open-02.png",
        51: "../DAE STILL OPEN/DAE-still-open.png",
        52: "../DAE STILL OPEN/dae-still-open-01.png",
        53: "../DAE STILL OPEN/dae-still-open-02.png",
        54: "../DAE STILL OPEN/DAE-still-open.png",
        55: "../DAE STILL OPEN/dae-still-open-01.png",
        56: "../DAE STILL OPEN/dae-still-open-02.png",
        57: "../DAE STILL OPEN/DAE-still-open.png",
        58: "../DAE STILL OPEN/dae-still-open-01.png",
        59: "../DAE STILL OPEN/dae-still-open-02.png",
        60: "../DAE STILL OPEN/DAE-still-open.png",
        61: "../DAE STILL OPEN/dae-still-open-01.png",
        62: "../DAE STILL OPEN/dae-still-open-02.png",
        63: "../DAE STILL OPEN/DAE-still-open.png",
        64: "../DAE STILL OPEN/dae-still-open-01.png",
        65: "../DAE STILL OPEN/dae-still-open-02.png",
        66: "../DAE STILL OPEN/DAE-still-open.png",
        67: "../DAE STILL OPEN/dae-still-open-01.png",
        68: "../DAE STILL OPEN/dae-still-open-02.png",
        69: "../DAE STILL OPEN/DAE-still-open.png",
        70: "../DAE STILL OPEN/dae-still-open-01.png",
        71: "../DAE STILL OPEN/dae-still-open-02.png",
        72: "../DAE STILL OPEN/DAE-still-open.png",
        73: "../DAE STILL OPEN/dae-still-open-01.png",
        74: "../DAE STILL OPEN/dae-still-open-02.png",
        75: "../DAE STILL OPEN/DAE-still-open.png",
        76: "../DAE STILL OPEN/dae-still-open-01.png",
        77: "../DAE STILL OPEN/dae-still-open-02.png",
        78: "../DAE STILL OPEN/DAE-still-open.png",
        79: "../DAE STILL OPEN/dae-still-open-01.png",
        80: "../DAE STILL OPEN/dae-still-open-02.png",
        81: "../DAE STILL OPEN/DAE-still-open.png",
        82: "../DAE STILL OPEN/dae-still-open-01.png",
        83: "../DAE STILL OPEN/dae-still-open-02.png"
      },
      hallKey: "daestillopen",
      op2Key: "daestillopen",
      op2Pair: "aeolian",
      files: [
        "D-A-E (Still Open) - Amazonian Surf Reverb & Bothnian Birch Snap - Treblo.ogg",
        "D-A-E (Still Open) - Carousel of Salvaged Light - Treblo.ogg",
        "D-A-E (Still Open) - Cedar Tank Splash - Treblo.ogg",
        "D-A-E (Still Open) - Cedar and Cassette - Treblo (1).ogg",
        "D-A-E (Still Open) - Cedar and Cassette - Treblo.ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo (1).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo (2).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo.ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo (1).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo (2).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo.ogg",
        "D-A-E (Still Open) - Cold Current Paddle - Treblo.ogg",
        "D-A-E (Still Open) - Compass Spin in Heavy Fog - Treblo.ogg",
        "D-A-E (Still Open) - Conquerors of the Useless - Treblo.ogg",
        "D-A-E (Still Open) - Courtship in the Glitched Canopy - Treblo (1).ogg",
        "D-A-E (Still Open) - Courtship in the Glitched Canopy - Treblo.ogg",
        "D-A-E (Still Open) - D Dorian Paddle Shuffle - Treblo.ogg",
        "D-A-E (Still Open) - D Dorian for a Wet Wetsuit - Treblo.ogg",
        "D-A-E (Still Open) - Doppler Whirl at Miramar Beach - Treblo.ogg",
        "D-A-E (Still Open) - Dusty Tape Slap & Ragtime Porch Swell - Treblo.ogg",
        "D-A-E (Still Open) - D–A–E, Still Open - Treblo.ogg",
        "D-A-E (Still Open) - Feather Rustle Dub - Treblo (1).ogg",
        "D-A-E (Still Open) - Feather Rustle Dub - Treblo.ogg",
        "D-A-E (Still Open) - Featherstone, Foam & Idaho Riverbeds - Treblo.ogg",
        "D-A-E (Still Open) - Fragile Footsteps - Treblo.ogg",
        "D-A-E (Still Open) - Ghost Trumpet on the Light Table - Treblo.ogg",
        "D-A-E (Still Open) - Grizzled Conviction & The Elder's Stride - Treblo.ogg",
        "D-A-E (Still Open) - Half Moon Bay Reverb Prayer - Treblo.ogg",
        "D-A-E (Still Open) - Hammer Down in D Dorian - Treblo.ogg",
        "D-A-E (Still Open) - Here's to the Windward Road - Treblo.ogg",
        "D-A-E (Still Open) - House of the Land - Treblo.ogg",
        "D-A-E (Still Open) - In the Kelp Forest (Space Echo Matrix) - Treblo.ogg",
        "D-A-E (Still Open) - In the Kelp Forest (Tape-Loop Reprise) - Treblo.ogg",
        "D-A-E (Still Open) - In the Kelp Forest - Treblo.ogg",
        "D-A-E (Still Open) - Jaki's Motorik & Glam Fuzz Drift - Treblo (1).ogg",
        "D-A-E (Still Open) - Jaki's Motorik & Glam Fuzz Drift - Treblo.ogg",
        "D-A-E (Still Open) - Jerry's Mutron & Solar Wind Boogie - Treblo (1).ogg",
        "D-A-E (Still Open) - Jerry's Mutron & Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Kayak Cross-Rhythms in D Dorian - Treblo.ogg",
        "D-A-E (Still Open) - Kingston Rocksteady & Coastal Workshop Soul - Treblo.ogg",
        "D-A-E (Still Open) - Maritime AM Gold & The Migratory Flight - Treblo.ogg",
        "D-A-E (Still Open) - Odin Above the Breakers - Treblo.ogg",
        "D-A-E (Still Open) - Outport Bellows & North Atlantic Dory Wake - Treblo.ogg",
        "D-A-E (Still Open) - Outport Jiggers & The Saltwater Dory Reel - Treblo.ogg",
        "D-A-E (Still Open) - Paddle Meets Current - Treblo (1).ogg",
        "D-A-E (Still Open) - Paddle Meets Current - Treblo.ogg",
        "D-A-E (Still Open) - Pastoral Drift & The Classroom Sea - Treblo.ogg",
        "D-A-E (Still Open) - Patagonian Dust & Casanova Porch Stomp - Treblo.ogg",
        "D-A-E (Still Open) - Pelagic Hallucination & The Drenched Reef Wall - Treblo.ogg",
        "D-A-E (Still Open) - Plastic Beach Flotsam - Treblo.ogg",
        "D-A-E (Still Open) - Preparation & Drift - Treblo.ogg",
        "D-A-E (Still Open) - Rime Ice Spire - Treblo.ogg",
        "D-A-E (Still Open) - Rolling Sea, Salty Cedar - Treblo.ogg",
        "D-A-E (Still Open) - Rusty Carnivals & Barnacled Porch Stride - Treblo.ogg",
        "D-A-E (Still Open) - Salted Timber & Found Harmonium - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Room, Traveling Light - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Timber - Treblo.ogg",
        "D-A-E (Still Open) - Slide Carousel at Blue Hour - Treblo.ogg",
        "D-A-E (Still Open) - Snowbird Signal, Miramar Tide - Treblo.ogg",
        "D-A-E (Still Open) - Snowbound Umeå Cabin - Treblo.ogg",
        "D-A-E (Still Open) - Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Spring Tank Splash at 4 AM - Treblo.ogg",
        "D-A-E (Still Open) - Spring Tank Splash on the Pacific Bluffs - Treblo.ogg",
        "D-A-E (Still Open) - Stave Church on Miramar Sand - Treblo.ogg",
        "D-A-E (Still Open) - Stern Drift & Saltwater Farewell - Treblo.ogg",
        "D-A-E (Still Open) - Sub-Arctic Taiga & Midnight Four-on-the-Floor - Treblo.ogg",
        "D-A-E (Still Open) - Sun-Bleached Jangle & Slacker Coastal Drift - Treblo.ogg",
        "D-A-E (Still Open) - Swamp Fuzz & The Outlaw Resonator Stomp - Treblo.ogg",
        "D-A-E (Still Open) - Sympathetic Strings Across the Ice - Treblo.ogg",
        "D-A-E (Still Open) - Tape-Bow Drift & Dubbed Bellows - Treblo.ogg",
        "D-A-E (Still Open) - The Geezer's Stride - Treblo.ogg",
        "D-A-E (Still Open) - The Gentle Trade Wind - Treblo.ogg",
        "D-A-E (Still Open) - The House as Autobiography - Treblo.ogg",
        "D-A-E (Still Open) - The Land's Deeper History - Treblo.ogg",
        "D-A-E (Still Open) - The Spiddal Hearth - Treblo.ogg",
        "D-A-E (Still Open) - The Submerged Stave - Treblo.ogg",
        "D-A-E (Still Open) - The Sunken Canopy Drift - Treblo.ogg",
        "D-A-E (Still Open) - Thole Pin Tide (D Dorian Push-Pull) - Treblo.ogg",
        "D-A-E (Still Open) - Thumb Against the Iron - Treblo.ogg",
        "D-A-E (Still Open) - Tidal Kayak Cross-Rhythms - Treblo.ogg",
        "D-A-E (Still Open) - Unfinished Boards - Treblo.ogg",
        "D-A-E (Still Open) - Velvet Fog & Ethereal Organic Pentimento - Treblo.ogg",
        "D-A-E (Still Open) - Vocoder Bellows & Sub-Arctic Vocal Clouds - Treblo.ogg",
        "D-A-E (Still Open) - Wai Lana Layover (Anakena Tuning) - Treblo.ogg"
      ],
      notes: [
        ["Field Notes", "An open-tuned travelogue moving from Amazonian surf and Pacific kelp to Bothnian birch, Newfoundland dories, and sub-Arctic cabins."],
        ["Sound", "Cedar, cassette hiss, spring reverb, paddles, harmonium, motorik pulse, and D-Dorian drift hold the 84-track sprawl together."],
        ["Motto", "Make strangers not strange: the door stays open and the current keeps moving."],
        ["OP2 Pair", "Launch with AEOLIAN DRIFT for a fog, tide, and open-air transmission."]
      ]
    },
    daefivestar: {
      key: "daefivestar",
      pageSlug: "dae-still-open-five-star-cut",
      basePath: "../DAE STILL OPEN/",
      label: "D-A-E (STILL OPEN) · FIVE-STAR CUT",
      subtitle: "44 keeper currents / open-tuned coastal highlights / make strangers not strange",
      accentA: "#f04f9d",
      accentB: "#31c7d9",
      coverImage: "../DAE STILL OPEN/dae-still-open-02.png",
      defaultTrackArt: "../DAE STILL OPEN/dae-still-open-02.png",
      trackArtByIndex: {
        0: "../DAE STILL OPEN/dae-still-open-02.png",
        1: "../DAE STILL OPEN/DAE-still-open.png",
        2: "../DAE STILL OPEN/dae-still-open-01.png",
        3: "../DAE STILL OPEN/dae-still-open-02.png",
        4: "../DAE STILL OPEN/DAE-still-open.png",
        5: "../DAE STILL OPEN/dae-still-open-01.png",
        6: "../DAE STILL OPEN/dae-still-open-02.png",
        7: "../DAE STILL OPEN/DAE-still-open.png",
        8: "../DAE STILL OPEN/dae-still-open-01.png",
        9: "../DAE STILL OPEN/dae-still-open-02.png",
        10: "../DAE STILL OPEN/DAE-still-open.png",
        11: "../DAE STILL OPEN/dae-still-open-01.png",
        12: "../DAE STILL OPEN/dae-still-open-02.png",
        13: "../DAE STILL OPEN/DAE-still-open.png",
        14: "../DAE STILL OPEN/dae-still-open-01.png",
        15: "../DAE STILL OPEN/dae-still-open-02.png",
        16: "../DAE STILL OPEN/DAE-still-open.png",
        17: "../DAE STILL OPEN/dae-still-open-01.png",
        18: "../DAE STILL OPEN/dae-still-open-02.png",
        19: "../DAE STILL OPEN/DAE-still-open.png",
        20: "../DAE STILL OPEN/dae-still-open-01.png",
        21: "../DAE STILL OPEN/dae-still-open-02.png",
        22: "../DAE STILL OPEN/DAE-still-open.png",
        23: "../DAE STILL OPEN/dae-still-open-01.png",
        24: "../DAE STILL OPEN/dae-still-open-02.png",
        25: "../DAE STILL OPEN/DAE-still-open.png",
        26: "../DAE STILL OPEN/dae-still-open-01.png",
        27: "../DAE STILL OPEN/dae-still-open-02.png",
        28: "../DAE STILL OPEN/DAE-still-open.png",
        29: "../DAE STILL OPEN/dae-still-open-01.png",
        30: "../DAE STILL OPEN/dae-still-open-02.png",
        31: "../DAE STILL OPEN/DAE-still-open.png",
        32: "../DAE STILL OPEN/dae-still-open-01.png",
        33: "../DAE STILL OPEN/dae-still-open-02.png",
        34: "../DAE STILL OPEN/DAE-still-open.png",
        35: "../DAE STILL OPEN/dae-still-open-01.png",
        36: "../DAE STILL OPEN/dae-still-open-02.png",
        37: "../DAE STILL OPEN/DAE-still-open.png",
        38: "../DAE STILL OPEN/dae-still-open-01.png",
        39: "../DAE STILL OPEN/dae-still-open-02.png",
        40: "../DAE STILL OPEN/DAE-still-open.png",
        41: "../DAE STILL OPEN/dae-still-open-01.png",
        42: "../DAE STILL OPEN/dae-still-open-02.png",
        43: "../DAE STILL OPEN/DAE-still-open.png"
      },
      hallKey: "daefivestar",
      op2Key: "daefivestar",
      op2Pair: "daestillopen",
      files: [
        "D-A-E (Still Open) - Amazonian Surf Reverb & Bothnian Birch Snap - Treblo.ogg",
        "D-A-E (Still Open) - Carousel of Salvaged Light - Treblo.ogg",
        "D-A-E (Still Open) - Cedar Tank Splash - Treblo.ogg",
        "D-A-E (Still Open) - Cedar and Cassette - Treblo.ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo (1).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo (2).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch - Treblo.ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo (1).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo (2).ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo.ogg",
        "D-A-E (Still Open) - Cold Current Paddle - Treblo.ogg",
        "D-A-E (Still Open) - Compass Spin in Heavy Fog - Treblo.ogg",
        "D-A-E (Still Open) - Conquerors of the Useless - Treblo.ogg",
        "D-A-E (Still Open) - D Dorian for a Wet Wetsuit - Treblo.ogg",
        "D-A-E (Still Open) - Doppler Whirl at Miramar Beach - Treblo.ogg",
        "D-A-E (Still Open) - Dusty Tape Slap & Ragtime Porch Swell - Treblo.ogg",
        "D-A-E (Still Open) - Feather Rustle Dub - Treblo.ogg",
        "D-A-E (Still Open) - Featherstone, Foam & Idaho Riverbeds - Treblo.ogg",
        "D-A-E (Still Open) - Grizzled Conviction & The Elder's Stride - Treblo.ogg",
        "D-A-E (Still Open) - Half Moon Bay Reverb Prayer - Treblo.ogg",
        "D-A-E (Still Open) - Hammer Down in D Dorian - Treblo.ogg",
        "D-A-E (Still Open) - Here's to the Windward Road - Treblo.ogg",
        "D-A-E (Still Open) - Jerry's Mutron & Solar Wind Boogie - Treblo (1).ogg",
        "D-A-E (Still Open) - Jerry's Mutron & Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Kayak Cross-Rhythms in D Dorian - Treblo.ogg",
        "D-A-E (Still Open) - Kingston Rocksteady & Coastal Workshop Soul - Treblo.ogg",
        "D-A-E (Still Open) - Odin Above the Breakers - Treblo.ogg",
        "D-A-E (Still Open) - Outport Jiggers & The Saltwater Dory Reel - Treblo.ogg",
        "D-A-E (Still Open) - Paddle Meets Current - Treblo (1).ogg",
        "D-A-E (Still Open) - Pastoral Drift & The Classroom Sea - Treblo.ogg",
        "D-A-E (Still Open) - Patagonian Dust & Casanova Porch Stomp - Treblo.ogg",
        "D-A-E (Still Open) - Plastic Beach Flotsam - Treblo.ogg",
        "D-A-E (Still Open) - Preparation & Drift - Treblo.ogg",
        "D-A-E (Still Open) - Rusty Carnivals & Barnacled Porch Stride - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Room, Traveling Light - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Timber - Treblo.ogg",
        "D-A-E (Still Open) - Slide Carousel at Blue Hour - Treblo.ogg",
        "D-A-E (Still Open) - Snowbound Umeå Cabin - Treblo.ogg",
        "D-A-E (Still Open) - Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Spring Tank Splash at 4 AM - Treblo.ogg",
        "D-A-E (Still Open) - Spring Tank Splash on the Pacific Bluffs - Treblo.ogg",
        "D-A-E (Still Open) - Swamp Fuzz & The Outlaw Resonator Stomp - Treblo.ogg",
        "D-A-E (Still Open) - The Geezer's Stride - Treblo.ogg",
        "D-A-E (Still Open) - Wai Lana Layover (Anakena Tuning) - Treblo.ogg"
      ],
      notes: [
        ["Selection", "The 44 tracks rated five stars in the supplied Keeps list."],
        ["Sequence", "The cut preserves the source album order, moving from Amazonian surf through cedar workshops, cold currents, outport reels, and the final Wai Lana layover."],
        ["Motto", "Make strangers not strange: the door stays open and only the strongest current remains."],
        ["OP2 Pair", "Launch beside the complete D-A-E (STILL OPEN) archive for keeper-versus-source comparison."]
      ]
    },
    daehoned: {
      key: "daehoned",
      pageSlug: "dae-honed-for-film",
      basePath: "../DAE STILL OPEN/",
      label: "D-A-E · HONED FOR FILM",
      subtitle: "24 cinematic cues / wonder, fracture, motion, return / an otherworldly exit",
      accentA: "#91a8ad",
      accentB: "#e25a87",
      coverImage: "../DAE STILL OPEN/dae-still-open-01.png",
      defaultTrackArt: "../DAE STILL OPEN/dae-still-open-01.png",
      trackArtByIndex: {
        0: "../DAE STILL OPEN/dae-still-open-01.png",
        1: "../DAE STILL OPEN/DAE-still-open.png",
        2: "../DAE STILL OPEN/dae-still-open-02.png",
        3: "../DAE STILL OPEN/dae-still-open-01.png",
        4: "../DAE STILL OPEN/DAE-still-open.png",
        5: "../DAE STILL OPEN/dae-still-open-02.png",
        6: "../DAE STILL OPEN/dae-still-open-01.png",
        7: "../DAE STILL OPEN/DAE-still-open.png",
        8: "../DAE STILL OPEN/dae-still-open-02.png",
        9: "../DAE STILL OPEN/dae-still-open-01.png",
        10: "../DAE STILL OPEN/DAE-still-open.png",
        11: "../DAE STILL OPEN/dae-still-open-02.png",
        12: "../DAE STILL OPEN/dae-still-open-01.png",
        13: "../DAE STILL OPEN/DAE-still-open.png",
        14: "../DAE STILL OPEN/dae-still-open-02.png",
        15: "../DAE STILL OPEN/dae-still-open-01.png",
        16: "../DAE STILL OPEN/DAE-still-open.png",
        17: "../DAE STILL OPEN/dae-still-open-02.png",
        18: "../DAE STILL OPEN/dae-still-open-01.png",
        19: "../DAE STILL OPEN/DAE-still-open.png",
        20: "../DAE STILL OPEN/dae-still-open-02.png",
        21: "../DAE STILL OPEN/dae-still-open-01.png",
        22: "../DAE STILL OPEN/DAE-still-open.png",
        23: "../DAE STILL OPEN/dae-still-open-02.png"
      },
      hallKey: "daehoned",
      op2Key: "daehoned",
      op2Pair: "daefivestar",
      files: [
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo (1).ogg",
        "D-A-E (Still Open) - Cedar Tank Splash - Treblo.ogg",
        "D-A-E (Still Open) - Cedar and Cassette - Treblo.ogg",
        "D-A-E (Still Open) - Amazonian Surf Reverb & Bothnian Birch Snap - Treblo.ogg",
        "D-A-E (Still Open) - Chicha Surf & Boreal Glitch Workshop - Treblo.ogg",
        "D-A-E (Still Open) - Cold Current Paddle - Treblo.ogg",
        "D-A-E (Still Open) - Compass Spin in Heavy Fog - Treblo.ogg",
        "D-A-E (Still Open) - Feather Rustle Dub - Treblo.ogg",
        "D-A-E (Still Open) - Jerry's Mutron & Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Preparation & Drift - Treblo.ogg",
        "D-A-E (Still Open) - Rusty Carnivals & Barnacled Porch Stride - Treblo.ogg",
        "D-A-E (Still Open) - Odin Above the Breakers - Treblo.ogg",
        "D-A-E (Still Open) - Paddle Meets Current - Treblo (1).ogg",
        "D-A-E (Still Open) - Plastic Beach Flotsam - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Room, Traveling Light - Treblo.ogg",
        "D-A-E (Still Open) - Kingston Rocksteady & Coastal Workshop Soul - Treblo.ogg",
        "D-A-E (Still Open) - Conquerors of the Useless - Treblo.ogg",
        "D-A-E (Still Open) - Salvaged Timber - Treblo.ogg",
        "D-A-E (Still Open) - Slide Carousel at Blue Hour - Treblo.ogg",
        "D-A-E (Still Open) - Solar Wind Boogie - Treblo.ogg",
        "D-A-E (Still Open) - Swamp Fuzz & The Outlaw Resonator Stomp - Treblo.ogg",
        "D-A-E (Still Open) - Snowbound Umeå Cabin - Treblo.ogg",
        "D-A-E (Still Open) - The Geezer's Stride - Treblo.ogg",
        "D-A-E (Still Open) - Wai Lana Layover (Anakena Tuning) - Treblo.ogg"
      ],
      notes: [
        ["Cut", "24 cues and roughly 68 minutes, selected from the second listening pass for distinct cinematic function rather than general likability."],
        ["Arc", "Wonder and mystic calm give way to intrusion, disorientation, grief, a quiet hopeful center, playful motion, rising energy, electric climax, and an otherworldly exit."],
        ["Principle", "The honed cut favors narrative turns, dimensional texture, contrast, and memorable sonic identity over tracks described only as solid, good enough, coolish, or okayish."],
        ["OP2 Pair", "Launch beside the Five-Star Cut to compare the film sequence with the broader keeper pool."]
      ]
    },
    rentedroom: {
      key: "rentedroom",
      pageSlug: "rented-room",
      basePath: "../RENTED ROOM/",
      label: "RENTED ROOM",
      subtitle: "40 desert transmissions / borrowed shelter, interlocking light, and the road beyond the door",
      accentA: "#f0a45d",
      accentB: "#6978be",
      coverImage: "../RENTED ROOM/Frog at the Desert Motel.png",
      defaultTrackArt: "../RENTED ROOM/Frog at the Desert Motel.png",
      trackArtByIndex: {
        0: "../RENTED ROOM/Frog at the Open Desert Door.png",
        1: "../RENTED ROOM/Frog at the Open Desert Door.png",
        2: "../RENTED ROOM/Frog at the Open Desert Door.png",
        3: "../RENTED ROOM/Frog at the Open Desert Door.png",
        4: "../RENTED ROOM/Frog at the Open Desert Door.png",
        5: "../RENTED ROOM/Frog by the Dune-Filled Window.png",
        6: "../RENTED ROOM/Frog by the Dune-Filled Window.png",
        7: "../RENTED ROOM/Frog by the Dune-Filled Window.png",
        8: "../RENTED ROOM/Frog by the Dune-Filled Window.png",
        9: "../RENTED ROOM/Frog by the Dune-Filled Window.png",
        10: "../RENTED ROOM/Jade Frog Shrine in the Desert.png",
        11: "../RENTED ROOM/Jade Frog Shrine in the Desert.png",
        12: "../RENTED ROOM/Jade Frog Shrine in the Desert.png",
        13: "../RENTED ROOM/Jade Frog Shrine in the Desert.png",
        14: "../RENTED ROOM/Jade Frog Shrine in the Desert.png",
        15: "../RENTED ROOM/Thermal Frog at the Motel Door.png",
        16: "../RENTED ROOM/Thermal Frog at the Motel Door.png",
        17: "../RENTED ROOM/Thermal Frog at the Motel Door.png",
        18: "../RENTED ROOM/Thermal Frog at the Motel Door.png",
        19: "../RENTED ROOM/Thermal Frog at the Motel Door.png",
        20: "../RENTED ROOM/Rented Room at the Frog Motel.png",
        21: "../RENTED ROOM/Rented Room at the Frog Motel.png",
        22: "../RENTED ROOM/Rented Room at the Frog Motel.png",
        23: "../RENTED ROOM/Rented Room at the Frog Motel.png",
        24: "../RENTED ROOM/Rented Room at the Frog Motel.png",
        25: "../RENTED ROOM/Jade Frog at the Cosmic Motel.png",
        26: "../RENTED ROOM/Jade Frog at the Cosmic Motel.png",
        27: "../RENTED ROOM/Jade Frog at the Cosmic Motel.png",
        28: "../RENTED ROOM/Jade Frog at the Cosmic Motel.png",
        29: "../RENTED ROOM/Jade Frog at the Cosmic Motel.png",
        30: "../RENTED ROOM/Jade Frog at the Desert Motel.png",
        31: "../RENTED ROOM/Jade Frog at the Desert Motel.png",
        32: "../RENTED ROOM/Jade Frog at the Desert Motel.png",
        33: "../RENTED ROOM/Jade Frog at the Desert Motel.png",
        34: "../RENTED ROOM/Jade Frog at the Desert Motel.png",
        35: "../RENTED ROOM/Frog at the Desert Motel.png",
        36: "../RENTED ROOM/Frog at the Desert Motel.png",
        37: "../RENTED ROOM/Frog at the Desert Motel.png",
        38: "../RENTED ROOM/Frog at the Desert Motel.png",
        39: "../RENTED ROOM/Frog at the Desert Motel.png"
      },
      hallKey: "rentedroom",
      op2Key: "rentedroom",
      op2Pair: "daehoned",
      files: [
        "Rented Room - The Room Is Ready - Treblo.ogg",
        "Rented Room - Early Light, Open Gate - Treblo.ogg",
        "Rented Room - The Latch and the Light - Treblo.ogg",
        "Rented Room - One Bare Bulb Above - Treblo.ogg",
        "Rented Room - Always Noon - Treblo.ogg",
        "Rented Room - High Noon in the Ténéré - Treblo.ogg",
        "Rented Room - Courtyard of Sand - Treblo.ogg",
        "Rented Room - Sitio Para Ti - Treblo.ogg",
        "Rented Room - Addis Poolside 1984 - Treblo.ogg",
        "Rented Room - Softly Slow - Treblo.ogg",
        "Rented Room - Two Notes and a Wind - Treblo.ogg",
        "Rented Room - Five Beats, Three and Two - Treblo.ogg",
        "Rented Room - Two Guitars Across Desert and Equator - Treblo.ogg",
        "Rented Room - Tierra Gallop - Treblo.ogg",
        "Rented Room - TIERRA _ GALLOP — Wood, Wire, Pulse - Treblo (1).ogg",
        "Rented Room - TIERRA _ GALLOP — Wood, Wire, Pulse - Treblo.ogg",
        "Rented Room - SECO _ CANYON — Interlocking Light - Treblo (1).ogg",
        "Rented Room - SECO _ CANYON — Interlocking Light - Treblo.ogg",
        "Rented Room - Borrowed Coupe - Treblo.ogg",
        "Rented Room - Borrowed Coupe Waltz - Treblo.ogg",
        "Rented Room - Burton Barn Thai-Funk & West Texas Horizon - Treblo.ogg",
        "Rented Room - Sunset Strip Baroque & Blue-Jean Wall - Treblo.ogg",
        "Rented Room - Tarhatazed Pursuit - Treblo.ogg",
        "Rented Room - Low E Underneath the Road - Treblo.ogg",
        "Rented Room - Pylon Matrix - Treblo.ogg",
        "Rented Room - Salt Flat Pressure - Treblo.ogg",
        "Rented Room - No Way Out of the Basin - Treblo.ogg",
        "Rented Room - Past the Exit - Treblo.ogg",
        "Rented Room - Another Identical Run - Treblo.ogg",
        "Rented Room - Returns With a Different Hand - Treblo.ogg",
        "Rented Room - Perpetual Quadraphonic Desert Time Loop - Treblo.ogg",
        "Rented Room - Sixteen Steps, Empty Hands - Treblo.ogg",
        "Rented Room - Six O'Clock, Forever - Treblo.ogg",
        "Rented Room - The Horizon Keeps Its Place - Treblo.ogg",
        "Rented Room - Tizita Mirage - Treblo.ogg",
        "Rented Room - Gold Breaks Through - Treblo.ogg",
        "Rented Room - Two Broke Lovers in a Desert Town - Treblo.ogg",
        "Rented Room - Waltz for the Broke and Beautiful - Treblo.ogg",
        "Rented Room - A Reason to Live - Treblo.ogg",
        "Rented Room - The Lamp Keeps Burning - Treblo.ogg"
      ],
      notes: [
        ["Concept", "A temporary room in an endless landscape: desert guitar, borrowed motion, hard noon, motel dusk, and the small human lights that make a place inhabitable."],
        ["Sequence", "Arrival and shelter open into courtyard rhythm, interlocking guitar forms, the borrowed car and pursuit, a tightening road loop, then dusk, mirage, lovers, and the lamp that refuses to go out."],
        ["Form", "Recurring gallops, canyon studies, waltzes, and return journeys behave like views of the same road from neighboring rooms."],
        ["OP2 Pair", "Launch beside D-A-E · Honed for Film for a long-road, open-horizon double feature."]
      ]
    },
    brutesenate: {
      key: "brutesenate",
      pageSlug: "et-tu-brute",
      basePath: "../Et tu, Brute/",
      label: "ET TU, BRUTE?",
      subtitle: "14 transmissions / shadow coups, subterranean dreams, and the dagger in the Senate",
      accentA: "#b16e28",
      accentB: "#f0c267",
      coverImage: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
      defaultTrackArt: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
      trackArtByIndex: {
        0: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
        1: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
        2: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
        3: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
        4: "../Et tu, Brute/Glistening Frog on Amber Radio.png",
        5: "../Et tu, Brute/03_The_Last_Supper_Club.png",
        6: "../Et tu, Brute/03_The_Last_Supper_Club.png",
        7: "../Et tu, Brute/03_The_Last_Supper_Club.png",
        8: "../Et tu, Brute/03_The_Last_Supper_Club.png",
        9: "../Et tu, Brute/03_The_Last_Supper_Club.png",
        10: "../Et tu, Brute/09_The_Shadow_Coup.png",
        11: "../Et tu, Brute/09_The_Shadow_Coup.png",
        12: "../Et tu, Brute/09_The_Shadow_Coup.png",
        13: "../Et tu, Brute/09_The_Shadow_Coup.png"
      },
      hallKey: "brutesenate",
      op2Key: "brutesenate",
      op2Pair: "boxback",
      files: [
        "Et tu, Brute_ - Amen - Treblo.ogg",
        "Et tu, Brute_ - Blown-Out Sanctuary - Treblo (1).ogg",
        "Et tu, Brute_ - Brutus - Treblo (2).ogg",
        "Et tu, Brute_ - El Sueño De La Divina - Treblo.ogg",
        "Et tu, Brute_ - Heavy Weather in the Boiler Room - Treblo.ogg",
        "Et tu, Brute_ - I'm God - Treblo.ogg",
        "Et tu, Brute_ - Reversed Heavens & Blown-Out Mud - Treblo.ogg",
        "Et tu, Brute_ - Selah - Treblo.ogg",
        "Et tu, Brute_ - Sirens, Part 2 - Treblo.ogg",
        "Et tu, Brute_ - Subterranean Dreams - Treblo.ogg",
        "Et tu, Brute_ - The Dagger in the Senate - Treblo.ogg",
        "Et tu, Brute_ - The Shaolin Shadow - Treblo.ogg",
        "Et tu, Brute_ - Weight Off - Treblo.ogg",
        "Et tu, Brute_ - Wheel of Fate - Treblo.ogg"
      ],
      notes: [
        ["Mode", "shadow coups, subterranean dreams, and the dagger in the Senate"],
        ["Art", "3 frog-radio and boxback studies move through the sequence as visual chapters."],
        ["OP2 Pair", "Launch with ET TU, BRUTE? · BOXBACK as the companion transmission."]
      ]
    },
    boxback: {
      key: "boxback",
      pageSlug: "et-tu-brute-boxback",
      basePath: "../Et tu, Brute (BOXBACK)/",
      label: "ET TU, BRUTE? · BOXBACK",
      subtitle: "18 transmissions / corrugated paradoxes, Jansport dub, and the universal boxback",
      accentA: "#de5a2b",
      accentB: "#23a6b8",
      coverImage: "../Et tu, Brute (BOXBACK)/Boxback Mountain Frog Warehouse.png",
      defaultTrackArt: "../Et tu, Brute (BOXBACK)/Boxback Mountain Frog Warehouse.png",
      trackArtByIndex: {
        0: "../Et tu, Brute (BOXBACK)/Boxback Mountain Frog Warehouse.png",
        1: "../Et tu, Brute (BOXBACK)/Boxback Mountain Frog Warehouse.png",
        2: "../Et tu, Brute (BOXBACK)/Boxback Mountain Frog Warehouse.png",
        3: "../Et tu, Brute (BOXBACK)/Boxback climb under sodium light.png",
        4: "../Et tu, Brute (BOXBACK)/Boxback climb under sodium light.png",
        5: "../Et tu, Brute (BOXBACK)/Boxback climb under sodium light.png",
        6: "../Et tu, Brute (BOXBACK)/Boxback lumbar brace flat-lay.png",
        7: "../Et tu, Brute (BOXBACK)/Boxback lumbar brace flat-lay.png",
        8: "../Et tu, Brute (BOXBACK)/Boxback lumbar brace flat-lay.png",
        9: "../Et tu, Brute (BOXBACK)/Corrugated Mask With Shipping Boxes.png",
        10: "../Et tu, Brute (BOXBACK)/Corrugated Mask With Shipping Boxes.png",
        11: "../Et tu, Brute (BOXBACK)/Corrugated Mask With Shipping Boxes.png",
        12: "../Et tu, Brute (BOXBACK)/Neon Frog on the Back Porch.png",
        13: "../Et tu, Brute (BOXBACK)/Neon Frog on the Back Porch.png",
        14: "../Et tu, Brute (BOXBACK)/Neon Frog on the Back Porch.png",
        15: "../Et tu, Brute (BOXBACK)/Refugee of the Boxback.png",
        16: "../Et tu, Brute (BOXBACK)/Refugee of the Boxback.png",
        17: "../Et tu, Brute (BOXBACK)/Refugee of the Boxback.png"
      },
      hallKey: "boxback",
      op2Key: "boxback",
      op2Pair: "brutesenate",
      files: [
        "Et tu, Brute_ - ALL BOX - Treblo.ogg",
        "Et tu, Brute_ - Boxes - Treblo (1).ogg",
        "Et tu, Brute_ - Boxes - Treblo (2).ogg",
        "Et tu, Brute_ - Boxes - Treblo (3).ogg",
        "Et tu, Brute_ - Boxes - Treblo.ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (8).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (9).ogg",
        "Et tu, Brute_ - Boxes On My Back (The Jansport Dub) - Treblo.ogg",
        "Et tu, Brute_ - Boxes on My Back (Voidout Protocol) - Treblo.ogg",
        "Et tu, Brute_ - Chiral Cargo & The Rope-Not-Stick Choir - Treblo.ogg",
        "Et tu, Brute_ - Corrugated Sky - Treblo.ogg",
        "Et tu, Brute_ - Schrodinger's Jansport - Treblo.ogg",
        "Et tu, Brute_ - The Paradox Unboxing - Treblo.ogg",
        "Et tu, Brute_ - The Universal Boxback - Treblo.ogg",
        "Et tu, Brute_ - The Whole Package - Treblo.ogg",
        "Et tu, Brute_ - Trap-Tox & Cardboard - Treblo.ogg",
        "Et tu, Brute_ - What's In The Box (Pandora's Vocoder) - Treblo.ogg",
        "Et tu, Brute_ - Wittgenstein's Backpack - Treblo.ogg"
      ],
      notes: [
        ["Mode", "corrugated paradoxes, Jansport dub, and the universal boxback"],
        ["Art", "6 frog-radio and boxback studies move through the sequence as visual chapters."],
        ["OP2 Pair", "Launch with ET TU, BRUTE? as the companion transmission."]
      ]
    },
    etubrute: {
      key: "etubrute",
      pageSlug: "et-tu-brute-beats",
      basePath: "../Et Tu, Brute (beats)/",
      label: "ET TU, BRUTE? · BEATS",
      subtitle: "13 transmissions / ritual drums, cathedral dub, and the knife inside the chorus",
      accentA: "#78654a",
      accentB: "#b59d72",
      coverImage: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
      defaultTrackArt: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
      trackArtByIndex: {
        0: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        1: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        2: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        3: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        4: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        5: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        6: "../Et Tu, Brute (beats)/Moss-Green Frog on a Radio Dial.png",
        7: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png",
        8: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png",
        9: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png",
        10: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png",
        11: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png",
        12: "../Et Tu, Brute (beats)/Halftone frog on twin radio grilles.png"
      },
      hallKey: "etubrute",
      op2Key: "etubrute",
      op2Pair: "boxesback",
      files: [
        "Et tu, Brute_ - BUH-BOX _ -CK! (80 Voices as Drum Kit) - Treblo.ogg",
        "Et tu, Brute_ - Brutus - Treblo (1).ogg",
        "Et tu, Brute_ - Brutus - Treblo.ogg",
        "Et tu, Brute_ - Cathedral Dub Vigil - Treblo.ogg",
        "Et tu, Brute_ - Choral-First Motorik - Treblo.ogg",
        "Et tu, Brute_ - Echoes of the Black Chapel - Treblo.ogg",
        "Et tu, Brute_ - Grand Opera Chorus & Dub-Mud Catacomb - Treblo.ogg",
        "Et tu, Brute_ - Purple Haze Junction - Treblo.ogg",
        "Et tu, Brute_ - Ritual Drums & Sacred Choirs - Treblo.ogg",
        "Et tu, Brute_ - Steppe Telegraph & The 6,500-Voice Lavender Shanty - Treblo.ogg",
        "Et tu, Brute_ - The Ancient-Chant Singularity - Treblo.ogg",
        "Et tu, Brute_ - The Cathedral of Tape Echo - Treblo.ogg",
        "Et tu, Brute_ - The Knife I Carry - Treblo.ogg"
      ],
      notes: [
        ["Mode", "ritual drums, cathedral dub, and the knife inside the chorus"],
        ["Art", "Two frog-radio studies divide the sequence into complementary visual sides."],
        ["OP2 Pair", "Launch with ET TU, BRUTE · BOXES ON MY BACK as the companion transmission."]
      ]
    },
    boxesback: {
      key: "boxesback",
      pageSlug: "et-tu-brute-boxes-on-my-back",
      basePath: "../Et Tu, Brute (Box on the back)/",
      label: "ET TU, BRUTE · BOXES ON MY BACK",
      subtitle: "25 transmissions / hollow-square field engines, heavy-load choruses, and boxes carried home",
      accentA: "#315f8c",
      accentB: "#c38a3d",
      coverImage: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
      defaultTrackArt: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
      trackArtByIndex: {
        0: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        1: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        2: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        3: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        4: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        5: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        6: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        7: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        8: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        9: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        10: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        11: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        12: "../Et Tu, Brute (Box on the back)/Cobalt frog with box on back.png",
        13: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        14: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        15: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        16: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        17: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        18: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        19: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        20: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        21: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        22: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        23: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png",
        24: "../Et Tu, Brute (Box on the back)/Charcoal Frog with Cobalt Strap.png"
      },
      hallKey: "boxesback",
      op2Key: "boxesback",
      op2Pair: "etubrute",
      files: [
        "Et tu, Brute_ - Blown-Out Sanctuary - Treblo.ogg",
        "Et tu, Brute_ - Boxes On My Back - Treblo (4).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (1).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (2).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (3).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (5).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (6).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo (7).ogg",
        "Et tu, Brute_ - Boxes on My Back - Treblo.ogg",
        "Et tu, Brute_ - Brutus Never Learned to Read - Treblo.ogg",
        "Et tu, Brute_ - Brutus Protocol - Treblo.ogg",
        "Et tu, Brute_ - Brutus in the Basement - Treblo.ogg",
        "Et tu, Brute_ - Capsae in Tergo Meo - Treblo.ogg",
        "Et tu, Brute_ - Cathedral of Static - Treblo.ogg",
        "Et tu, Brute_ - Fa Sol La Mi - Treblo (1).ogg",
        "Et tu, Brute_ - Fa Sol La Mi - Treblo.ogg",
        "Et tu, Brute_ - Four-Wall Hollow Square - Treblo.ogg",
        "Et tu, Brute_ - HUNH! (92 BPM Field Clock) - Treblo.ogg",
        "Et tu, Brute_ - Heavy Load Chorus - Treblo.ogg",
        "Et tu, Brute_ - Hollow Square Roar - Treblo (1).ogg",
        "Et tu, Brute_ - Hollow Square Roar - Treblo (2).ogg",
        "Et tu, Brute_ - Hollow Square Roar - Treblo.ogg",
        "Et tu, Brute_ - Hollow Square Roar-Brute - Treblo.ogg",
        "Et tu, Brute_ - Parchman Hollow Square - Treblo.ogg",
        "Et tu, Brute_ - The Presto Disc & The Hollow-Square Field Engine - Treblo.ogg"
      ],
      notes: [
        ["Mode", "25 transmissions / hollow-square field engines, heavy-load choruses, and boxes carried home"],
        ["Art", "Two frog-radio studies divide the sequence into complementary visual sides."],
        ["OP2 Pair", "Launch with ET TU, BRUTE? · BEATS as the companion transmission."]
      ]
    },
    firstwintera: {
      key: "firstwintera",
      pageSlug: "someone-wrote-my-first-winter-a-side",
      basePath: "../Someone Wrote My First Winter (A Side)/",
      label: "SOMEONE WROTE MY FIRST WINTER · A SIDE",
      subtitle: "26 transmissions / borrowed cold, mood machines, and the soul learning its first weather",
      accentA: "#2452b8",
      accentB: "#ff4a24",
      coverImage: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
      defaultTrackArt: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
      trackArtByIndex: {
        0: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        1: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        2: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        3: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        4: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        5: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        6: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        7: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        8: "../Someone Wrote My First Winter (A Side)/Cobalt Frog, Borrowed Winter.png",
        9: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        10: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        11: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        12: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        13: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        14: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        15: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        16: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        17: "../Someone Wrote My First Winter (A Side)/Frog Returns a Winter Photograph.png",
        18: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        19: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        20: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        21: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        22: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        23: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        24: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png",
        25: "../Someone Wrote My First Winter (A Side)/Frog Calibrates a Tadpole’s First Winter.png"
      },
      hallKey: "firstwintera",
      op2Key: "firstwintera",
      op2Pair: "firstwinterb",
      files: [
        "Someone Wrote My First Winter - U-Roy – Wake The Town And Carry Them Across - Treblo.ogg",
        "Someone Wrote My First Winter - 21 M◊◊N WATER - Treblo.ogg",
        "Someone Wrote My First Winter - Horn - Treblo.ogg",
        "Someone Wrote My First Winter - Days Have No Numbers - Treblo.ogg",
        "Someone Wrote My First Winter - Byegone - Treblo.ogg",
        "Someone Wrote My First Winter - The Technology of Mood - Treblo.ogg",
        "Someone Wrote My First Winter - I Need $ - Treblo.ogg",
        "Someone Wrote My First Winter - Wild Heart - Treblo.ogg",
        "Someone Wrote My First Winter - The Answer System - Treblo.ogg",
        "Someone Wrote My First Winter - Hymnostic - Treblo.ogg",
        "Someone Wrote My First Winter - All My Goodness to Show - Treblo.ogg",
        "Someone Wrote My First Winter - Not Text, But Texture - Treblo.ogg",
        "Someone Wrote My First Winter - Tizita - Treblo.ogg",
        "Someone Wrote My First Winter - 21 M ◊ ◊ N WATER - Treblo.ogg",
        "Someone Wrote My First Winter - The Inhale Archive - Treblo.ogg",
        "Someone Wrote My First Winter - Fasola - Treblo.ogg",
        "Someone Wrote My First Winter - We Find God - Treblo.ogg",
        "Someone Wrote My First Winter - Heart Is Stone - Treblo.ogg",
        "Someone Wrote My First Winter - Final Wall of the Labyrinth - Treblo.ogg",
        "Someone Wrote My First Winter - 22 - Treblo.ogg",
        "Someone Wrote My First Winter - Weight Off Me - Treblo.ogg",
        "Someone Wrote My First Winter - Piece of My Soul - Treblo.ogg",
        "Someone Wrote My First Winter - Until the Day I Die - Treblo.ogg",
        "Someone Wrote My First Winter - Before Anyone Answers - Treblo.ogg",
        "Someone Wrote My First Winter - Teach You What I Can Do - Treblo.ogg",
        "Someone Wrote My First Winter - Tamashek Dreams - Treblo.ogg"
      ]
    },
    firstwinterb: {
      key: "firstwinterb",
      pageSlug: "someone-wrote-my-first-winter-b-side",
      basePath: "../Someone Wrote My First Winter (B Side)/",
      label: "SOMEONE WROTE MY FIRST WINTER · B SIDE",
      subtitle: "22 transmissions / frost memory, human relays, and the canon waking beneath the ice",
      accentA: "#173f8f",
      accentB: "#70b44a",
      coverImage: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
      defaultTrackArt: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
      trackArtByIndex: {
        0: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        1: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        2: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        3: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        4: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        5: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        6: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        7: "../Someone Wrote My First Winter (B Side)/Emerald frog beneath summer ice.png",
        8: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        9: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        10: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        11: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        12: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        13: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        14: "../Someone Wrote My First Winter (B Side)/Frog Transmits a Frost Memory.png",
        15: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        16: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        17: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        18: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        19: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        20: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png",
        21: "../Someone Wrote My First Winter (B Side)/Frog and Tadpole Behind Winter Glass.png"
      },
      hallKey: "firstwinterb",
      op2Key: "firstwinterb",
      op2Pair: "firstwintera",
      files: [
        "Someone Wrote My First Winter - Mother Nature - Treblo.ogg",
        "Someone Wrote My First Winter - Cold Grits_ It's Your Thing - Treblo.ogg",
        "Someone Wrote My First Winter - Feet - Treblo.ogg",
        "Someone Wrote My First Winter - Love Is Blind - Treblo.ogg",
        "Someone Wrote My First Winter - Spectral Morning - Treblo.ogg",
        "Someone Wrote My First Winter - Human Compute Network - Treblo.ogg",
        "Someone Wrote My First Winter - Four Operators at the House of Dust - Treblo.ogg",
        "Someone Wrote My First Winter - Don't Cry - Treblo.ogg",
        "Someone Wrote My First Winter - The Archive That Can Run - Treblo.ogg",
        "Someone Wrote My First Winter - Memory Trance - Treblo.ogg",
        "Someone Wrote My First Winter - Dionne - Treblo.ogg",
        "Someone Wrote My First Winter - Two Words in a Calibrated Room - Treblo.ogg",
        "Someone Wrote My First Winter - Hailu Mergia - Treblo.ogg",
        "Someone Wrote My First Winter - Open For Ya - Treblo.ogg",
        "Someone Wrote My First Winter - Imidiwin - Treblo.ogg",
        "Someone Wrote My First Winter - Woodland Canon - Treblo.ogg",
        "Someone Wrote My First Winter - Silkymoon Light - Treblo.ogg",
        "Someone Wrote My First Winter - Mapping the Canon - Treblo.ogg",
        "Someone Wrote My First Winter - Blind Node Relay - Treblo.ogg",
        "Someone Wrote My First Winter - Missing Three Rows - Treblo.ogg",
        "Someone Wrote My First Winter - 00000 Million - Treblo.ogg",
        "Someone Wrote My First Winter - Reed and Wire - Treblo.ogg"
      ]
    },
    yegelle: {
      key: "yegelle",
      pageSlug: "yegelle-tezeta",
      basePath: "../Yеgеllе Tеzеtа/",
      label: "YEGELLE TEZETA",
      subtitle: "28 transmissions / cool-radio memory, Addis afterglow, and amphibian lounge time",
      accentA: "#d8961e",
      accentB: "#48652f",
      coverImage: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
      defaultTrackArt: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
      trackArtByIndex: {
        0: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        1: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        2: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        3: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        4: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        5: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        6: "../Yеgеllе Tеzеtа/Frog Bandleader, Vibraphone, and Heart Cake.png",
        7: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        8: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        9: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        10: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        11: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        12: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        13: "../Yеgеllе Tеzеtа/Frog, Fern, and Walking Stick.png",
        14: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        15: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        16: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        17: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        18: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        19: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        20: "../Yеgеllе Tеzеtа/Frog in the Amber Lounge.png",
        21: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        22: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        23: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        24: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        25: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        26: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png",
        27: "../Yеgеllе Tеzеtа/Frog Fisher and Floating Cake.png"
      },
      hallKey: "yegelle",
      op2Key: "yegelle",
      op2Pair: "rentedroom",
      files: [
        "Yеgеllе Tеzеtа - Bajo el Sol de Verano - Treblo.ogg",
        "Yеgеllе Tеzеtа - Tizita Machine - Treblo.ogg",
        "Yеgеllе Tеzеtа - Cypher in the Spotlight - Treblo.ogg",
        "Yеgеllе Tеzеtа - Cypher - Treblo.ogg",
        "Yеgеllе Tеzеtа - Botanical Sunday - Treblo.ogg",
        "Yеgеllе Tеzеtа - Memory of Yesterday's Love - Treblo.ogg",
        "Yеgеllе Tеzеtа - January Song Search - Treblo.ogg",
        "Yеgеllе Tеzеtа - Shepherd's Bush Falsetto - Treblo.ogg",
        "Yеgеllе Tеzеtа - 12_15 - Treblo.ogg",
        "Yеgеllе Tеzеtа - All The Things I Can't Afford - Treblo.ogg",
        "Yеgеllе Tеzеtа - Tavern Wall Echoes - Treblo.ogg",
        "Yеgеllе Tеzеtа - White Spotlight Cypher - Treblo.ogg",
        "Yеgеllе Tеzеtа - የምሥራች! - Treblo.ogg",
        "Yеgеllе Tеzеtа - ዘፈኑም ስህተት ነው - Treblo.ogg",
        "Yеgеllе Tеzеtа - Child Running Wild - Treblo.ogg",
        "Yеgеllе Tеzеtа - Patience In The Cassette Deck - Treblo.ogg",
        "Yеgеllе Tеzеtа - Rocket-USA - Treblo.ogg",
        "Yеgеllе Tеzеtа - Superfly Horn & Trunk Sub - Treblo.ogg",
        "Yеgеllе Tеzеtа - ሻንጣውን አስቀምጥ - Treblo.ogg",
        "Yеgеllе Tеzеtа - Two Inches To The Left - Treblo.ogg",
        "Yеgеllе Tеzеtа - Four Voices, One Room - Treblo.ogg",
        "Yеgеllе Tеzеtа - Concrete Circle Percussion - Treblo.ogg",
        "Yеgеllе Tеzеtа - Daydream - Treblo.ogg",
        "Yеgеllе Tеzеtа - Addis on the Beltline - Treblo.ogg",
        "Yеgеllе Tеzеtа - የደመና ገደል ሻንጣና የተሳሳተው ቅኝት - Treblo.ogg",
        "Yеgеllе Tеzеtа - Modular Tonal Lego - Treblo.ogg",
        "Yеgеllе Tеzеtа - Yègellé Tezeta - Treblo.ogg",
        "Yеgеllе Tеzеtа - 12_15 a.m. - Treblo.ogg"
      ]
    },
    stagnant: {
      key: "stagnant",
      pageSlug: "stagnant-superstition",
      basePath: "../Stagnant Superstition/",
      label: "STAGNANT SUPERSTITION",
      subtitle: "11 transmissions / unfinished structures, inherited myths, and the courage to change course",
      accentA: "#f5b51b",
      accentB: "#ef4d2f",
      coverImage: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
      defaultTrackArt: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
      trackArtByIndex: {
        0: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
        1: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
        2: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
        3: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_31 PM.png",
        4: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_48 PM.png",
        5: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_48 PM.png",
        6: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_48 PM.png",
        7: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_48 PM.png",
        8: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_57 PM.png",
        9: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_57 PM.png",
        10: "../Stagnant Superstition/ChatGPT Image Oct 24, 2026, 01_59_57 PM.png"
      },
      hallKey: "stagnant",
      op2Key: "stagnant",
      op2Pair: "rentedroom",
      files: [
        "Stagnant Superstition - Half Built and Proud - Treblo.ogg",
        "Stagnant Superstition - Hands On The Steering Wheel - Treblo.ogg",
        "Stagnant Superstition - Dropped Relay - Treblo.ogg",
        "Stagnant Superstition - Shifting Riverbeds - Treblo.ogg",
        "Stagnant Superstition - Shifting Riverbeds & Bolt-Cutter Canons - Treblo.ogg",
        "Stagnant Superstition - Torch Pass & Ferris Wheel Hex - Treblo.ogg",
        "Stagnant Superstition - Remembering The Game - Treblo.ogg",
        "Stagnant Superstition - Remembering The Game & Catapult Choirs - Treblo.ogg",
        "Stagnant Superstition - Remembering The Game & Catapult Choirs - Treblo (1).ogg",
        "Stagnant Superstition - Catapults Over Ivory Towers - Treblo.ogg",
        "Stagnant Superstition - It Could Just As Well Be Otherwise - Treblo.ogg"
      ]
    },
    hoodtrapgrief: {
      key: "hoodtrapgrief",
      pageSlug: "infinite-hoodtrap-loop-of-hitsville-grief",
      basePath: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/",
      label: "INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF",
      subtitle: "22 transmissions / civic rot, porch-light mercy, and the beat that outlives the machine",
      accentA: "#55c45d",
      accentB: "#ff5a12",
      coverImage: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
      defaultTrackArt: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
      trackArtByIndex: {
        0: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-9(20261013-153944).png",
        1: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
        2: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        3: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-2(20261013-153933).png",
        4: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        5: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        6: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        7: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
        8: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        9: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-2(20261013-153933).png",
        10: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        11: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        12: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
        13: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        14: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
        15: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        16: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        17: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-7(20261013-153940).png",
        18: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-9(20261013-153944).png",
        19: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-10(20261013-153514).png",
        20: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-4(20261013-153936).png",
        21: "../INFINITE HOODTRAP LOOP OF HITSVILLE GRIEF/image-gen-9(20261013-153944).png"
      },
      hallKey: "hoodtrapgrief",
      op2Key: "hoodtrapgrief",
      op2Pair: "brokemachine",
      files: [
        "The Enshittification Lullaby - The Uninterrupted Hum - Treblo.ogg",
        "The Enshittification Lullaby - Cadence Carries the Crowd - Treblo.ogg",
        "The Enshittification Lullaby - Sixteen Pads Full Strike - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - The Benchmark Lounge - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - Show Me the Work - Treblo.ogg",
        "The Enshittification Lullaby - Cadastral Design - Treblo.ogg",
        "The Enshittification Lullaby - Off the Registry - Treblo.ogg",
        "The Enshittification Lullaby - Platform Sovereign - Treblo.ogg",
        "The Enshittification Lullaby - Who Pays The Pipes - Treblo.ogg",
        "The Enshittification Lullaby - Optimal For Whom - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - Not Your Ombudsman - Treblo.ogg",
        "The Enshittification Lullaby - The Ditch and the Apparatus - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - Controlled Necrosis - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - The Diagnostic Autopsy - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - The Necro-Yield Shuffle - Treblo.ogg",
        "The Enshittification Lullaby - Giant Pile of Shit - Treblo.ogg",
        "The Enshittification Lullaby - Palace of Shit - Treblo.ogg",
        "The Enshittification Lullaby - The State Can't Tame the Forest - Treblo.ogg",
        "The Enshittification Lullaby - Three Steps Left - Treblo.ogg",
        "The Enshittification Lullaby - Vertebrae of Copper - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - Roses on the Gate - Treblo.ogg",
        "Infinite Hoodtrap Loop of Hitsville Grief - Somebody Leave the Porch Light On - Treblo.ogg"
      ],
      notes: [
        ["Concept", "A broken civic broadcast where block-party momentum, institutional language, and private grief keep bleeding into one another."],
        ["Sequence", "The signal begins as an uninterrupted hum, enters the metrics and registries, descends through capture and necrosis, then fights its way back toward forest, roses, and a porch light left on."],
        ["Two Cycles", "The Enshittification Lullaby names the system; Infinite Hoodtrap Loop of Hitsville Grief gives that system a body, a neighborhood, and a pulse."],
        ["OP2 Pair", "Launch beside What Broke the Machine for a systems-failure double transmission."]
      ]
    },
    southernnoise: {
      key: "southernnoise",
      pageSlug: "a-million-little-souls",
      basePath: "../SOUTHERN NOISE CATHARSIS/",
      label: "A MILLION LITTLE SOULS",
      subtitle: "Southern psychedelic soul / fractured gospel / human-loop testimony",
      accentA: "#d59a32",
      accentB: "#b22a68",
      coverImage: "../SOUTHERN NOISE CATHARSIS/A Million Little Souls.png",
      defaultTrackArt: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
      trackArtByIndex: {
        0: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        1: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        2: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        3: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        4: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        5: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        6: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        7: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        8: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        9: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        10: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        11: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        12: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        13: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        14: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        15: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        16: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        17: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png"
      },
      hallKey: "southernnoise",
      op2Key: "southernnoise",
      op2Pair: "coatvectors",
      files: [
        "Southern Noise Catharsis - Admission to the Glow - Treblo.ogg",
        "Southern Noise Catharsis - A Million Little Me's - Treblo.ogg",
        "Southern Noise Catharsis - Ain't Nobody Quite the Same - Treblo.ogg",
        "Southern Noise Catharsis - Circular Fracture - Treblo.ogg",
        "Southern Noise Catharsis - Cold Chain Collapse - Treblo.ogg",
        "Southern Noise Catharsis - Coldest Little Doorway - Treblo.ogg",
        "Southern Noise Catharsis - Definitely Worth Your Time - Treblo (1).ogg",
        "Southern Noise Catharsis - Don't Click That - Treblo.ogg",
        "Southern Noise Catharsis - Forwarding Address_ Butterfly - Treblo.ogg",
        "Southern Noise Catharsis - Grandma Already Knew About the Portal - Treblo.ogg",
        "Southern Noise Catharsis - I Never Met the Average Person - Treblo.ogg",
        "Southern Noise Catharsis - My Algorithm Needs Jesus - Treblo.ogg",
        "Southern Noise Catharsis - People Like You Do Not Report This Memory - Treblo.ogg",
        "Southern Noise Catharsis - Something Sees You Too - Treblo.ogg",
        "Southern Noise Catharsis - The Ceiling Shape - Treblo.ogg",
        "Southern Noise Catharsis - The Numbers in the Kudzu Vine - Treblo.ogg",
        "Southern Noise Catharsis - The Other Point Three - Treblo (1).ogg",
        "Southern Noise Catharsis - Tuesday Night, Right on Time - Treblo.ogg"
      ],
      notes: [
        ["Cut", "1 of 4 · 18 tracks"],
        ["Mode", "Southern psychedelic soul / fractured gospel / human-loop testimony"],
        ["Use", "Standalone album portal, Hall route, radio catalog, decks, and direct song links."],
        ["Companion", "Pair with COAT OF MANY 808S."]
      ]
    },
    coatvectors: {
      key: "coatvectors",
      pageSlug: "coat-of-many-808s",
      basePath: "../SOUTHERN NOISE CATHARSIS/",
      label: "COAT OF MANY 808S",
      subtitle: "Portal rap / southern 808 pressure / vector-club mischief",
      accentA: "#b8f22e",
      accentB: "#ee31a0",
      coverImage: "../SOUTHERN NOISE CATHARSIS/Coat of Many 808s.png",
      defaultTrackArt: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
      trackArtByIndex: {
        0: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        1: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        2: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        3: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        4: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        5: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        6: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        7: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        8: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        9: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        10: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        11: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        12: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        13: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        14: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        15: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        16: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        17: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png"
      },
      hallKey: "coatvectors",
      op2Key: "coatvectors",
      op2Pair: "southernnoise",
      files: [
        "Southern Noise Catharsis - Coat of Many 808s - Treblo.ogg",
        "Southern Noise Catharsis - Coat of Many Vectors - Treblo.ogg",
        "Southern Noise Catharsis - Definitely Worth Your Time (Party Mix) - Treblo.ogg",
        "Southern Noise Catharsis - Define Delete - Treblo.ogg",
        "Southern Noise Catharsis - Intergalactic Saturday Night - Treblo.ogg",
        "Southern Noise Catharsis - Let That Feed Rest - Treblo.ogg",
        "Southern Noise Catharsis - None of 'Em Got My Knees - Treblo.ogg",
        "Southern Noise Catharsis - People Like You Can't Dance - Treblo.ogg",
        "Southern Noise Catharsis - Standardize the Rot - Treblo.ogg",
        "Southern Noise Catharsis - THE PORTAL TAKES APPLE PAY - Treblo.ogg",
        "Southern Noise Catharsis - The Coat (Ain't Me) - Treblo.ogg",
        "Southern Noise Catharsis - The Jerk Becomes Math - Treblo.ogg",
        "Southern Noise Catharsis - The Mothership Has a Two-Drink Minimum - Treblo.ogg",
        "Southern Noise Catharsis - Three Lights Over Sevierville - Treblo.ogg",
        "Southern Noise Catharsis - We're All Going Through - Treblo.ogg",
        "Southern Noise Catharsis - West Coast Harp Noir - Treblo.ogg",
        "Southern Noise Catharsis - Wings on the Screen - Treblo.ogg",
        "Southern Noise Catharsis - Your Previous Life Has 4.8 Stars - Treblo.ogg"
      ],
      notes: [
        ["Cut", "2 of 4 · 18 tracks"],
        ["Mode", "Portal rap / southern 808 pressure / vector-club mischief"],
        ["Use", "Standalone album portal, Hall route, radio catalog, decks, and direct song links."],
        ["Companion", "Pair with A MILLION LITTLE SOULS."]
      ]
    },
    kudzucontact: {
      key: "kudzucontact",
      pageSlug: "kudzu-contact-gospel",
      basePath: "../SOUTHERN NOISE CATHARSIS/",
      label: "KUDZU CONTACT GOSPEL",
      subtitle: "Appalachian cosmic gospel / kudzu circuits / roadside contact hymns",
      accentA: "#d6bf83",
      accentB: "#597d59",
      coverImage: "../SOUTHERN NOISE CATHARSIS/Kudzu Contact Gospel.png",
      defaultTrackArt: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
      trackArtByIndex: {
        0: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        1: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        2: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        3: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        4: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        5: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        6: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        7: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        8: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        9: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        10: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        11: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        12: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        13: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        14: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        15: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        16: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        17: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png"
      },
      hallKey: "kudzucontact",
      op2Key: "kudzucontact",
      op2Pair: "neonbutterfly",
      files: [
        "Southern Noise Catharsis - Appalachian Abduction - Treblo.ogg",
        "Southern Noise Catharsis - Coat of Many Vectors - Treblo (1).ogg",
        "Southern Noise Catharsis - County Code 409 - Treblo.ogg",
        "Southern Noise Catharsis - Definitely Worth Your Time - Treblo.ogg",
        "Southern Noise Catharsis - First Contact Curbside - Treblo.ogg",
        "Southern Noise Catharsis - Get Unlucky - Treblo.ogg",
        "Southern Noise Catharsis - I Remember Being a Butterfly - Treblo (1).ogg",
        "Southern Noise Catharsis - Last Normal Afternoon - Treblo.ogg",
        "Southern Noise Catharsis - Mountain Metamorphosis - Treblo.ogg",
        "Southern Noise Catharsis - Nobody Needed Me to Make - Treblo.ogg",
        "Southern Noise Catharsis - The Butterfly Psalm - Treblo.ogg",
        "Southern Noise Catharsis - The Coat (Ain't Me) - Treblo (1).ogg",
        "Southern Noise Catharsis - The Other Point Three - Treblo.ogg",
        "Southern Noise Catharsis - The Road They Didn't Map - Treblo.ogg",
        "Southern Noise Catharsis - Vector Abduction - Treblo.ogg",
        "Southern Noise Catharsis - We Were Onboarded - Treblo.ogg",
        "Southern Noise Catharsis - What Crossed Over - Treblo.ogg",
        "Southern Noise Catharsis - What the Body Lets You Learn - Treblo.ogg"
      ],
      notes: [
        ["Cut", "3 of 4 · 18 tracks"],
        ["Mode", "Appalachian cosmic gospel / kudzu circuits / roadside contact hymns"],
        ["Use", "Standalone album portal, Hall route, radio catalog, decks, and direct song links."],
        ["Companion", "Pair with NEON BUTTERFLY DREAMS."]
      ]
    },
    neonbutterfly: {
      key: "neonbutterfly",
      pageSlug: "neon-butterfly-dreams",
      basePath: "../SOUTHERN NOISE CATHARSIS/",
      label: "NEON BUTTERFLY DREAMS",
      subtitle: "Psychedelic surf-cumbia / dream-pop highway / butterfly feedback",
      accentA: "#ef729b",
      accentB: "#53d8df",
      coverImage: "../SOUTHERN NOISE CATHARSIS/Neon Butterfly Dreams.png",
      defaultTrackArt: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
      trackArtByIndex: {
        0: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        1: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        2: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        3: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        4: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        5: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        6: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        7: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        8: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        9: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        10: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        11: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        12: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png",
        13: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_07 PM.png",
        14: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_05_21 PM.png",
        15: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_21_39 PM.png",
        16: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 08_55_43 PM.png",
        17: "../SOUTHERN NOISE CATHARSIS/ChatGPT Image Aug 11, 2026, 09_04_17 PM.png"
      },
      hallKey: "neonbutterfly",
      op2Key: "neonbutterfly",
      op2Pair: "kudzucontact",
      files: [
        "Southern Noise Catharsis - California Broke and Golden - Treblo.ogg",
        "Southern Noise Catharsis - Catastrophic Elegance _ Math Dance - Treblo.ogg",
        "Southern Noise Catharsis - Cloudland Grid - Treblo.ogg",
        "Southern Noise Catharsis - Eternity's Faster - Treblo.ogg",
        "Southern Noise Catharsis - Fractured Gospel Machine - Treblo.ogg",
        "Southern Noise Catharsis - Harp and a Broken Telephone Line - Treblo.ogg",
        "Southern Noise Catharsis - I Remember Being a Butterfly - Treblo.ogg",
        "Southern Noise Catharsis - Keep On Driving - Treblo.ogg",
        "Southern Noise Catharsis - Love You In The Feedback - Treblo.ogg",
        "Southern Noise Catharsis - Love You Long Past the Walls - Treblo.ogg",
        "Southern Noise Catharsis - Neon Surf-Cumbia Noir - Treblo.ogg",
        "Southern Noise Catharsis - Room Fourteen (Never Rented) - Treblo.ogg",
        "Southern Noise Catharsis - Seventy Years Out of Time - Treblo.ogg",
        "Southern Noise Catharsis - Sweet Violence - Treblo.ogg",
        "Southern Noise Catharsis - The Hollow Square Has Five Sides - Treblo.ogg",
        "Southern Noise Catharsis - The Song You Must Not Hear - Treblo.ogg",
        "Southern Noise Catharsis - Trance on the Gravel Road - Treblo.ogg",
        "Southern Noise Catharsis - Wings Outside the Seam - Treblo.ogg"
      ],
      notes: [
        ["Cut", "4 of 4 · 18 tracks"],
        ["Mode", "Psychedelic surf-cumbia / dream-pop highway / butterfly feedback"],
        ["Use", "Standalone album portal, Hall route, radio catalog, decks, and direct song links."],
        ["Companion", "Pair with KUDZU CONTACT GOSPEL."]
      ]
    },
    emptyfields: {
      key: "emptyfields",
      pageSlug: "empty-are-the-fields",
      basePath: "../EMPTY ARE THE FIELDS/",
      label: "EMPTY ARE THE FIELDS",
      subtitle: "Iron shield hymns / bare-field strings / radiator ghosts",
      accentA: "#d9d0b0",
      accentB: "#6f6f68",
      coverImage: "../EMPTY ARE THE FIELDS/ChatGPT Image May 9, 2026, 02_56_43 AM.png",
      defaultTrackArt: "../EMPTY ARE THE FIELDS/ChatGPT Image May 9, 2026, 02_57_09 AM.png",
      hallKey: "emptyfields",
      op2Key: "emptyfields",
      op2Pair: "weedfield",
      files: [
        "The Weed-Choked Field - Axioms of the Field - Sonauto.ogg",
        "The Weed-Choked Field - Ghosts in the Radiator - Sonauto.ogg",
        "The Weed-Choked Field - Iron-Hearted Shift - Sonauto.ogg",
        "The Weed-Choked Field - Shield of Achilles - Sonauto.ogg",
        "The Weed-Choked Field - Shield of the Ragged Urchin - Sonauto.ogg",
        "The Weed-Choked Field - The Field of Weeds - Sonauto.ogg",
        "The Weed-Choked Field - The Iron Shield (Minimal Spoken Word Score) - Sonauto.ogg",
        "The Weed-Choked Field - The Shield of Achilles - Sonauto.ogg",
        "The Weed-Choked Field - The Shield of Iron - Sonauto.ogg",
        "The Weed-Choked Field - The Whispering Strings - Sonauto.ogg"
      ],
      notes: [
        ["Mode", "Iron shield hymns / bare-field strings / radiator ghosts"],
        ["Use", "Standalone album page, hall route, and direct song-page links for every cut."],
        ["OP2 Pair", "Launch with THE WEED-CHOKED FIELD for the field-echo mirror deck."]
      ]
    }
  };

  function titleFromFilename(file) {
    return String(file || "")
      .replace(/^.*\//, "")
      .replace(/\.(?:mp3|ogg)$/i, "")
      .replace(/^\d+_/, "")
      .replace(/^coolradio\s*-\s*/i, "")
      .replace(/^(?:in other worlds|the accountability sink)\s*-\s*/i, "")
      .replace(/^In Other Words_Worlds/i, "In Other Words / Worlds")
      .replace(/^check the streams\s*-\s*/i, "")
      .replace(/^(Fredric Jameson|Predicting the Future)_\s*/i, "$1: ")
      .replace(/^(Signifier)_Signified/i, "$1 / Signified")
      .replace(/^Sin Tax _ Syntax/i, "Sin Tax / Syntax")
      .replace(/^Stop Sign_Sine_Assign_Resign/i, "Stop Sign / Sine / Assign / Resign")
      .replace(/^deep sea voyage\s*-\s*/i, "")
      .replace(/^(Yellow Submarine|Exodus Song|Star(?:á|a\u0301)lfur)_\s*/i, "$1: ")
      .replace(/^zone system monolith\s*-\s*/i, "")
      .replace(/^geometric ghosts of mitte\s*-\s*/i, "")
      .replace(/^river bank waiting\s*-\s*/i, "")
      .replace(/^solar reveries\s*-\s*/i, "")
      .replace(/^jukebox time collapse\s*-\s*/i, "")
      .replace(/^neon puddles\s*\(night bus edit\)\s*-\s*/i, "")
      .replace(/^neon puddles\s*-\s*/i, "")
      .replace(/^mall patchworld ingest\s*-\s*/i, "")
      .replace(/^the cybernetic winter\s*-\s*/i, "")
      .replace(/^the cathedral of iv drips\s*-\s*/i, "")
      .replace(/^throne of ash\s*-\s*/i, "")
      .replace(/^cathedral of glass\s*-\s*/i, "")
      .replace(/^event horizon discovery\s*-\s*/i, "")
      .replace(/^silence in the 757\s*-\s*/i, "")
      .replace(/^gole yakh memory\s*-\s*/i, "")
      .replace(/^clinical heat\s*-\s*/i, "")
      .replace(/^concreto y cyphers\s*-\s*/i, "")
      .replace(/^usb legacy\s*-\s*/i, "")
      .replace(/^ferrous lament\s*-\s*/i, "")
      .replace(/^the great congregation\s*-\s*/i, "")
      .replace(/^(?:m\u00e1quina|ma\u0301quina) de guerra\s*-\s*/i, "")
      .replace(/^black water run\s*-\s*/i, "")
      .replace(/^executable infrastructure dub\s*-\s*/i, "")
      .replace(/^queen of light\s*-\s*/i, "")
      .replace(/^root and residue\s*-\s*/i, "")
    .replace(/^better hands\s*-\s*/i, "")
    .replace(/^no bright stand\s*-\s*/i, "")
    .replace(/^museum floor thinking\s*-\s*/i, "")
    .replace(/^truth to the rhythm\s*-\s*/i, "")
    .replace(/^unpatched glitch\s*-\s*/i, "")
    .replace(/^the abyssal crown\s*-\s*/i, "")
    .replace(/^sun-faded ghosts?\s*-\s*/i, "")
    .replace(/^doppler phantom\s*-\s*/i, "")
    .replace(/^aeolian drift\s*-\s*/i, "")
    .replace(/^the chapel ring\s*-\s*/i, "")
    .replace(/^the republic spilled its drink\s*-\s*/i, "")
    .replace(/^sanctuary shake\s*-\s*/i, "")
        .replace(/^global stadium sunshine\s*-\s*/i, "")
        .replace(/^cavalry of the marsh\s*-\s*/i, "")
        .replace(/^midnight over the steppe\s*-\s*/i, "")
        .replace(/^brooklyn omen\s*-\s*/i, "")
        .replace(/^paper glasses,\s*electric wonder\s*-\s*/i, "")
        .replace(/^in the middle\s*-\s*/i, "")
    .replace(/^marea memory\s*-\s*/i, "")
    .replace(/^polliwog station\s*-\s*/i, "")
    .replace(/^last week of august\s*-\s*/i, "")
    .replace(/^who wrote down the sun\s*-\s*/i, "")
    .replace(/^operative ironweed\s*-\s*/i, "")
    .replace(/^the mad farmer's hymnal\s*-\s*/i, "")
    .replace(/^what broke the machine\s*-\s*/i, "")
    .replace(/^down in the cold run\s*-\s*/i, "")
    .replace(/^m0\s+silt, wire & mountain current\s*-\s*/i, "")
    .replace(/^silt, wire & mountain current\s*-\s*/i, "")
    .replace(/^staccato sting\s*-\s*/i, "")
    .replace(/^the liturgy of the two buttons\s*-\s*/i, "")
    .replace(/^d-a-e \(still open\)\s*-\s*/i, "")
    .replace(/^rented room\s*-\s*/i, "")
    .replace(/^(SECO|TIERRA) _ (CANYON|GALLOP)/i, "$1 / $2")
    .replace(/^infinite hoodtrap loop of hitsville grief\s*-\s*/i, "")
    .replace(/^the enshittification lullaby\s*-\s*/i, "")
    .replace(/SPACES IN BETWEEN __ 游刃/i, "SPACES IN BETWEEN / 游刃")
    .replace(/What It Do_/gi, "What It Do")
    .replace(/Upstream_ Main Street to the Rise/i, "Upstream: Main Street to the Rise")
    .replace(/Nine Chambers _ One Blueprint/i, "Nine Chambers / One Blueprint")
    .replace(/^southern noise catharsis\s*-\s*/i, "")
        .replace(/^(?!32\s+Hertz\s+Meditation)\d{1,2}[_\s-]+/, "")
      .replace(/^empty are the fields\s*-\s*/i, "")
      .replace(/^weed-choked field\s*-\s*/i, "")
      .replace(/^the weed-choked field\s*-\s*/i, "")
      .replace(/^the d\.c\.\s*pocket\s*&\s*afro-funk\s*-\s*/i, "")
      .replace(/^(?:canyon fog and silver strings|chiptune crossroads|crown on|piassa state of mind|remix of the burn of being|the sad god)\s*-\s*/i, "")
      .replace(/\s*-\s*Sonauto\s*\((\d+)\)$/i, " ($1)")
      .replace(/\s*-\s*Sonauto$/i, "")
    .replace(/\s*-\s*Treblo\s*\((\d+)\)$/i, " ($1)")
    .replace(/\s*-\s*Treblo copy$/i, "")
    .replace(/\s*-\s*Treblo$/i, "")
    .replace(/^E2-\d+\s+/i, "")
    .replace(/^m0\s+/i, "")
    .replace(/\s*-?\s*m\d+[a-z]?\s*$/i, "")
      .replace(/_/g, " ")
      .trim()
      .normalize("NFC");
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (m) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      "\"": "&quot;",
      "'": "&#39;"
    }[m]));
  }

  function normalizeAssetPath(value) {
    return String(value || "").normalize("NFC");
  }

  function pageAssetPath(rootRelativePath) {
    const raw = normalizeAssetPath(rootRelativePath).replace(/^\.\/+/, "");
    if (!raw) return "";
    return raw.startsWith("VOLHOLLA/") ? `./${raw.slice("VOLHOLLA/".length)}` : `../${raw}`;
  }

  function isLowBandwidthConnection(connection) {
    return Boolean(connection && (connection.saveData || ["slow-2g", "2g"].includes(String(connection.effectiveType || "").toLowerCase())));
  }

  function pickImageVariant(entry, kind) {
    const variant = entry?.derivatives?.[kind] || entry?.derivatives?.cover || entry?.derivatives?.thumb || null;
    return pageAssetPath(variant?.webp || variant?.jpeg || entry?.source || "");
  }

  function pickAudioVariant(entry, connection) {
    if (!entry) return "";
    const preferred = isLowBandwidthConnection(connection)
      ? entry.derivatives?.fallback?.mp3 || entry.derivatives?.stream?.mp3 || entry.source
      : entry.derivatives?.stream?.mp3 || entry.derivatives?.fallback?.mp3 || entry.source;
    return pageAssetPath(preferred || "");
  }

  function loadMediaManifest() {
    if (mediaManifestPromise) return mediaManifestPromise;
    mediaManifestPromise = fetch("./media-manifest.json", { cache: "force-cache" })
      .then((response) => response.ok ? response.json() : null)
      .catch(() => null);
    return mediaManifestPromise;
  }

  function shieldSvg(accentA, accentB, glyphMode) {
    const glyph = glyphMode || "ring";
    let motif = `<circle cx="100" cy="96" r="34" fill="none" stroke="${accentB}" stroke-width="9"/>`;
    if (glyph === "chev") motif = `<path d="M66 118 L100 84 L134 118" fill="none" stroke="${accentB}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="M74 96 L100 70 L126 96" fill="none" stroke="${accentB}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`;
    if (glyph === "line") motif = `<line x1="100" y1="58" x2="100" y2="138" stroke="${accentB}" stroke-width="9"/><line x1="66" y1="98" x2="134" y2="98" stroke="${accentB}" stroke-width="9"/>`;
    if (glyph === "tri") motif = `<path d="M70 128 L100 68 L130 128" fill="none" stroke="${accentB}" stroke-width="9" stroke-linejoin="round"/>`;
    return `
      <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <path d="M100 20 Q140 40 170 60 Q170 120 140 160 Q100 180 60 160 Q30 120 30 60 Q60 40 100 20 Z" fill="#111115" stroke="${accentA}" stroke-width="10"/>
        <path d="M100 30 Q132 46 156 62 Q156 112 132 146 Q100 164 68 146 Q44 112 44 62 Q68 46 100 30 Z" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="3"/>
        ${motif}
      </svg>
    `;
  }

  function trackArtFor(album, title, index) {
    return album.trackArtByTitle?.[title] || album.trackArtByIndex?.[index] || album.defaultTrackArt || null;
  }

  function buildGallery(album) {
    const tracks = album.files.map((file, i) => ({ index: i, title: titleFromFilename(file) }));
    const items = tracks.map((track, i) => {
      const art = trackArtFor(album, track.title, track.index);
      const fallbackGlyph = ["ring", "chev", "line", "tri"][i % 4];
      const media = art
        ? `<img src="${escapeHtml(encodeURI(normalizeAssetPath(art)))}" alt="${escapeHtml(track.title)} artwork" loading="lazy" decoding="async">`
        : `<div class="fallback">${shieldSvg(album.accentA, album.accentB, fallbackGlyph)}</div>`;
      return `
        <a class="gallery-item" href="${escapeHtml(songPageHref(album, track.index))}" aria-label="Open song page for ${escapeHtml(track.title)}">
          ${media}
          <span class="badge">${String(track.index + 1).padStart(2, "0")}</span>
          <div class="caption">${escapeHtml(track.title)}</div>
        </a>
      `;
    });
    return items.join("");
  }

  function songPageHref(album, index, extra = {}) {
    if (album.noSongPages) {
      const params = new URLSearchParams({ track: String(index + 1), ...extra });
      return `./${album.pageSlug}.html?${params.toString()}#tracks`;
    }
    const num = String(index + 1).padStart(2, "0");
    const params = new URLSearchParams();
    Object.entries(extra).forEach(([k, v]) => {
      if (v === undefined || v === null || v === false) return;
      params.set(k, String(v));
    });
    const query = params.toString();
    return `./song-${album.key}-${num}.html${query ? `?${query}` : ""}`;
  }

  function renderTrackList(album) {
    return album.files.map((file, i) => {
      const side = album.sides?.find((entry) => entry.start === i);
      const sideHeader = side ? `
      <li class="track-side">
        <div class="track-side-label">${escapeHtml(side.label)}</div>
        <div class="track-side-meta">${String(side.start + 1).padStart(2, "0")}-${String(side.end + 1).padStart(2, "0")} · ${escapeHtml(side.note || "")}</div>
      </li>` : "";
      return `${sideHeader}
      <li class="track-row">
        <button class="track" type="button" data-track-index="${i}" aria-label="Play ${escapeHtml(titleFromFilename(file))}">
          <div class="track-no">${String(i + 1).padStart(2, "0")}</div>
          <div class="track-title">${escapeHtml(titleFromFilename(file))}</div>
          <div class="track-cta" aria-hidden="true">Play</div>
        </button>
        <a class="track-link" href="${escapeHtml(songPageHref(album, i))}" aria-label="Open song page for ${escapeHtml(titleFromFilename(file))}">Open</a>
      </li>
    `;
    }).join("");
  }

  function fmtTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return "0:00";
    const s = Math.floor(sec);
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${m}:${String(r).padStart(2, "0")}`;
  }

  function buildTrackObjects(album) {
    return album.files.map((file, index) => ({
      index,
      file,
      title: titleFromFilename(file),
      src: encodeURI(normalizeAssetPath(`${album.basePath || ""}${file}`)),
      art: trackArtFor(album, titleFromFilename(file), index)
    }));
  }

  function normalizeAlbumKey(rawValue) {
    const raw = String(rawValue || "").trim().toLowerCase();
    if (raw === "rootresidue" || raw === "root" || raw === "root-and-residue" || raw === "root_and_residue" || raw === "root and residue" || raw === "rar") return "rootresidue";
    if (raw === "weedfield" || raw === "weed" || raw === "weed-choked-field" || raw === "weed_choked_field" || raw === "the weed-choked field" || raw === "the-weed-choked-field" || raw === "wcf") return "weedfield";
    if (raw === "emptyfields" || raw === "empty" || raw === "empty-are-the-fields" || raw === "empty_are_the_fields" || raw === "empty are the fields" || raw === "eatf") return "emptyfields";
    if (raw === "nobrightstand" || raw === "no-bright-stand" || raw === "no_bright_stand" || raw === "no bright stand" || raw === "nbs") return "nobrightstand";
    if (raw === "dustrest" || raw === "where-can-dust-rest" || raw === "where_can_dust_rest" || raw === "where can dust rest" || raw === "wcdr") return "dustrest";
    if (raw === "museumfloor" || raw === "museum-floor-thinking" || raw === "museum_floor_thinking" || raw === "museum floor thinking" || raw === "mft") return "museumfloor";
    if (raw === "truthrhythm" || raw === "truth-to-the-rhythm" || raw === "truth_to_the_rhythm" || raw === "truth to the rhythm" || raw === "ttr") return "truthrhythm";
    if (raw === "unpatchedglitch" || raw === "unpatched-glitch" || raw === "unpatched_glitch" || raw === "unpatched glitch" || raw === "unpaidglitch" || raw === "unpatched-glitch-unpaid-glitch" || raw === "unpatched_glitch_unpaid_glitch" || raw === "unpatched glitch unpaid glitch" || raw === "ugg") return "unpatchedglitch";
    if (raw === "abyssalcrown" || raw === "abyssal" || raw === "crown" || raw === "the-abyssal-crown" || raw === "the_abyssal_crown" || raw === "the abyssal crown" || raw === "tac") return "abyssalcrown";
    if (raw === "doppler" || raw === "doppler-phantom" || raw === "doppler_phantom" || raw === "doppler phantom" || raw === "dp") return "doppler";
    if (raw === "aeolian" || raw === "aeolian-drift" || raw === "aeolian_drift" || raw === "aeolian drift" || raw === "ad") return "aeolian";
    if (raw === "chapelring" || raw === "chapel" || raw === "chapel-ring" || raw === "chapel_ring" || raw === "chapel ring" || raw === "the chapel ring" || raw === "tcr" || raw === "cr") return "chapelring";
    if (raw === "republicdrink" || raw === "republic" || raw === "republic-spilled-its-drink" || raw === "republic_spilled_its_drink" || raw === "the republic spilled its drink" || raw === "trsid" || raw === "rsid") return "republicdrink";
    if (raw === "sanctuaryshake" || raw === "sanctuary" || raw === "sanctuary-shake" || raw === "sanctuary_shake" || raw === "sanctuary shake" || raw === "ss") return "sanctuaryshake";
    if (raw === "globalstadium" || raw === "global" || raw === "stadium" || raw === "global-stadium-sunshine" || raw === "global_stadium_sunshine" || raw === "global stadium sunshine" || raw === "gss") return "globalstadium";
    if (raw === "cavalrymarsh" || raw === "cavalry" || raw === "marshcavalry" || raw === "cavalry-of-the-marsh" || raw === "cavalry_of_the_marsh" || raw === "cavalry of the marsh" || raw === "cotm") return "cavalrymarsh";
    if (raw === "midnightsteppe" || raw === "midnight" || raw === "steppe" || raw === "midnight-over-the-steppe" || raw === "midnight_over_the_steppe" || raw === "midnight over the steppe" || raw === "mots") return "midnightsteppe";
    if (raw === "brooklynomen" || raw === "brooklyn" || raw === "omen" || raw === "brooklyn-omen" || raw === "brooklyn_omen" || raw === "brooklyn omen" || raw === "bo") return "brooklynomen";
    if (raw === "paperglasses" || raw === "paper" || raw === "glasses" || raw === "wonder" || raw === "paper-glasses-electric-wonder" || raw === "paper_glasses_electric_wonder" || raw === "paper glasses electric wonder" || raw === "pgew") return "paperglasses";
    if (raw === "inthemiddle" || raw === "middle" || raw === "in-the-middle" || raw === "in_the_middle" || raw === "in the middle" || raw === "itm") return "inthemiddle";
    if (raw === "mareamemory" || raw === "marea" || raw === "memory" || raw === "marea-memory" || raw === "marea_memory" || raw === "marea memory" || raw === "mm") return "mareamemory";
    if (raw === "polliwog" || raw === "polliwogstation" || raw === "polliwog-station" || raw === "polliwog_station" || raw === "polliwog station" || raw === "frogstation") return "polliwog";
    if (raw === "lastweekaugust" || raw === "lastweek" || raw === "august" || raw === "last-week-of-august" || raw === "last_week_of_august" || raw === "last week of august" || raw === "lwoa") return "lastweekaugust";
    if (raw === "whowrotesun" || raw === "who-wrote-down-the-sun" || raw === "who_wrote_down_the_sun" || raw === "who wrote down the sun" || raw === "wrote-down-the-sun") return "whowrotesun";
    if (raw === "operativeironweed" || raw === "operative-ironweed" || raw === "operative_ironweed" || raw === "operative ironweed" || raw === "ironweed" || raw === "oi") return "operativeironweed";
    if (raw === "madfarmer" || raw === "mad-farmers-hymnal" || raw === "mad_farmers_hymnal" || raw === "the mad farmer's hymnal" || raw === "mad farmer" || raw === "hymnal") return "madfarmer";
    if (raw === "brokemachine" || raw === "what-broke-the-machine" || raw === "what_broke_the_machine" || raw === "what broke the machine" || raw === "broken machine" || raw === "machine broke") return "brokemachine";
    if (raw === "coldrun" || raw === "down-in-the-cold-run" || raw === "down_in_the_cold_run" || raw === "down in the cold run" || raw === "cold run" || raw === "trout town") return "coldrun";
    if (raw === "siltwire" || raw === "silt-wire-and-mountain-current" || raw === "silt_wire_and_mountain_current" || raw === "silt wire and mountain current" || raw === "silt, wire & mountain current" || raw === "mountain current") return "siltwire";
    if (raw === "staccatosting" || raw === "staccato-sting" || raw === "staccato_sting" || raw === "staccato sting" || raw === "sting") return "staccatosting";
    if (raw === "twobuttons" || raw === "two-buttons" || raw === "two_buttons" || raw === "two buttons" || raw === "the-liturgy-of-the-two-buttons" || raw === "liturgy") return "twobuttons";
    if (raw === "daestillopen" || raw === "dae-still-open" || raw === "dae_still_open" || raw === "dae still open" || raw === "d-a-e still open" || raw === "dae") return "daestillopen";
    if (raw === "daefivestar" || raw === "dae-five-star" || raw === "dae-five-star-cut" || raw === "dae-still-open-five-star-cut" || raw === "dae 5 star" || raw === "dae 5★") return "daefivestar";
    if (raw === "daehoned" || raw === "dae-honed" || raw === "dae-honed-for-film" || raw === "dae film" || raw === "dae soundtrack") return "daehoned";
    if (raw === "rentedroom" || raw === "rented-room" || raw === "rented room" || raw === "desert motel") return "rentedroom";
    if (["otherworlds", "in-other-worlds", "in other worlds", "worlds", "in_other_worlds"].includes(raw)) return "otherworlds";
    if (["accountability", "the-accountability-sink", "the accountability sink", "sink", "the_accountability_sink"].includes(raw)) return "accountability";
    if (["streamsa", "check-the-streams-a-side", "check-the-streams-a", "check the streams a", "streams-a", "ctsa"].includes(raw)) return "streamsa";
    if (["streamsb", "check-the-streams-b-side", "check-the-streams-b", "check the streams b", "streams-b", "ctsb"].includes(raw)) return "streamsb";
    if (["deepsea", "deep-sea-voyage", "deep_sea_voyage", "deep sea voyage", "dsv"].includes(raw)) return "deepsea";
    if (["zonemonolith", "zone-system-monolith", "zone system monolith", "zsm"].includes(raw)) return "zonemonolith";
    if (raw === "brutesenate" || raw === "brute-senate" || raw === "shadow coup" || raw === "dagger in the senate") return "brutesenate";
    if (raw === "boxback" || raw === "box-back" || raw === "universal boxback" || raw === "et tu brute boxback") return "boxback";
    if (raw === "etubrute" || raw === "et-tu-brute" || raw === "et tu brute" || raw === "et tu brute beats" || raw === "brute beats") return "etubrute";
    if (raw === "boxesback" || raw === "boxes-back" || raw === "boxes on my back" || raw === "box on the back" || raw === "et tu brute boxes") return "boxesback";
    if (raw === "firstwintera" || raw === "first-winter-a" || raw === "someone-wrote-my-first-winter-a-side" || raw === "first winter a" || raw === "winter a") return "firstwintera";
    if (raw === "firstwinterb" || raw === "first-winter-b" || raw === "someone-wrote-my-first-winter-b-side" || raw === "first winter b" || raw === "winter b") return "firstwinterb";
    if (raw === "yegelle" || raw === "yegelle-tezeta" || raw === "yegelle_tezeta" || raw === "yegelle tezeta" || raw === "tezeta") return "yegelle";
    if (raw === "stagnant" || raw === "stagnant-superstition" || raw === "stagnant_superstition" || raw === "stagnant superstition" || raw === "cool radio") return "stagnant";
    if (raw === "hoodtrapgrief" || raw === "hoodtrap" || raw === "hitsville-grief" || raw === "infinite-hoodtrap-loop-of-hitsville-grief" || raw === "enshittification lullaby") return "hoodtrapgrief";
    if (raw === "southernnoise" || raw === "southern" || raw === "noise" || raw === "catharsis" || raw === "southern-noise-catharsis" || raw === "southern_noise_catharsis" || raw === "southern noise catharsis" || raw === "a-million-little-souls" || raw === "a million little souls" || raw === "souls" || raw === "snc") return "southernnoise";
    if (raw === "coatvectors" || raw === "coat" || raw === "vectors" || raw === "coat-of-many-vectors" || raw === "coat_of_many_vectors" || raw === "coat of many vectors" || raw === "coat-of-many-808s" || raw === "coat of many 808s" || raw === "808s" || raw === "comv") return "coatvectors";
    if (raw === "kudzucontact" || raw === "kudzu" || raw === "kudzu-contact-gospel" || raw === "kudzu contact gospel" || raw === "kcg") return "kudzucontact";
    if (raw === "neonbutterfly" || raw === "neon" || raw === "butterfly" || raw === "neon-butterfly-dreams" || raw === "neon butterfly dreams" || raw === "nbd") return "neonbutterfly";
    if (raw === "queen" || raw === "queen-of-light" || raw === "queen_of_light" || raw === "queen of light" || raw === "qol") return "queen";
    return raw;
  }

  function renderVisualPanel(album) {
    return `
      <details class="panel extras-panel" id="albumVisualsPanel">
        <summary class="extras-summary">
          <span>Visuals</span>
          <span class="mono">${album.trackArtByTitle ? "track art" : "shield fallback"}</span>
          <span class="caret" aria-hidden="true">▾</span>
        </summary>
        <div class="section">
          <div class="gallery-grid">
            ${buildGallery(album)}
          </div>
        </div>
      </details>
    `;
  }

  function mountAlbumPlayer(root, album, pageUrl) {
    const tracks = buildTrackObjects(album);
    const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection || null;
    const canWarmTrack = !connection || (!connection.saveData && !["slow-2g", "2g"].includes(String(connection.effectiveType || "").toLowerCase()));
    const audio = new Audio();
    audio.preload = canWarmTrack ? "metadata" : "none";
    let currentIndex = -1;
    let primedIndex = -1;
    let hasPlaybackIntent = false;
    let transportState = "idle";
    let warmupTimer = 0;

    const els = {
      coverImg: root.querySelector(".cover-square img"),
      playerShell: root.querySelector("#albumPlayerShell"),
      topShare: root.querySelector("#sharePageBtn"),
      topCopyBtn: root.querySelector("#copyTopUrlBtn"),
      topQrBtn: root.querySelector("#downloadAlbumQrBtn"),
      headMenu: root.querySelector(".head-menu"),
      sendBtn: root.querySelector("#sendAlbumBtn"),
      copyBtn: root.querySelector("#copyUrlBtn"),
      jumpTracksBtn: root.querySelector("#jumpTracksBtn"),
      jumpVisualsBtn: root.querySelector("#jumpVisualsBtn"),
      unitOpenTracksBtn: root.querySelector("#unitOpenTracksBtn"),
      tracksPanel: root.querySelector("#albumTracksPanel"),
      visualsPanel: root.querySelector("#albumVisualsPanel"),
      playBtn: root.querySelector("#playAlbumBtn"),
      prevBtn: root.querySelector("#prevTrackBtn"),
      nextBtn: root.querySelector("#nextTrackBtn"),
      unitPlayBtn: root.querySelector("#unitPlayAlbumBtn"),
      unitPrevBtn: root.querySelector("#unitPrevTrackBtn"),
      unitNextBtn: root.querySelector("#unitNextTrackBtn"),
      nowKicker: root.querySelector("#albumNowKicker"),
      nowTitle: root.querySelector("#albumNowTitle"),
      nowSub: root.querySelector("#albumNowSub"),
      transportText: root.querySelector("#albumTransportText"),
      transportModeChip: root.querySelector("#albumTransportModeChip"),
      transportSignalChip: root.querySelector("#albumTransportSignalChip"),
      transportRailFill: root.querySelector("#albumTransportRailFill"),
      retryBtn: root.querySelector("#albumRetryBtn"),
      timeNow: root.querySelector("#albumTimeNow"),
      timeTotal: root.querySelector("#albumTimeTotal"),
      progressFill: root.querySelector("#albumProgressFill"),
      discTrackNo: root.querySelector("#discTrackNo"),
      discMark: root.querySelector("#discTrackMark"),
      discLine: root.querySelector("#discLine"),
      discSubline: root.querySelector("#discSubline"),
      discTapTarget: root.querySelector(".disc"),
      discWrap: root.querySelector(".disc-wrap"),
      trackBtns: Array.from(root.querySelectorAll("[data-track-index]"))
    };

    function signalLabel() {
      if (!connection) return "";
      const effective = String(connection.effectiveType || "").toLowerCase();
      if (connection.saveData) return effective ? `${effective} lite` : "lite";
      if (!effective) return "";
      return effective === "slow-2g" ? "2g" : effective;
    }

    function updateTransportStrip(track, playing, loading, buffering, errored) {
      const lite = isLowBandwidthConnection(connection);
      const signal = signalLabel();
      let text = lite
        ? "Lite mode active. Tracks load on demand to save data."
        : "Album ready. Choose a track or press Play.";
      let rail = 20;

      if (errored) {
        text = "Track load failed. Retry when the signal steadies.";
        rail = 100;
      } else if (loading) {
        text = lite ? "Preparing lighter album stream." : "Preparing album stream.";
        rail = 38;
      } else if (buffering) {
        text = lite ? "Buffering on low signal. Keep this page open." : "Buffering current track.";
        rail = 56;
      } else if (playing && track) {
        text = lite ? "Playing lightweight stream." : "Playing album stream.";
        rail = 72;
      } else if (track && hasPlaybackIntent) {
        text = lite ? "Ready to resume in lite mode." : "Ready to resume.";
        rail = 30;
      }

      if (els.transportText) els.transportText.textContent = text;
      if (els.transportModeChip) {
        els.transportModeChip.hidden = !lite;
        els.transportModeChip.textContent = "Lite";
      }
      if (els.transportSignalChip) {
        els.transportSignalChip.hidden = !signal;
        els.transportSignalChip.textContent = signal.toUpperCase();
      }
      if (els.retryBtn) els.retryBtn.hidden = !errored;
      if (els.transportRailFill) els.transportRailFill.style.width = `${rail}%`;
    }

    function currentTrack() {
      return currentIndex >= 0 ? tracks[currentIndex] : null;
    }

    function syncPlayerState() {
      if (!els.playerShell) return;
      const interactive = hasPlaybackIntent || currentIndex >= 0;
      els.playerShell.classList.toggle("is-loading", interactive && transportState === "loading");
      els.playerShell.classList.toggle("is-buffering", interactive && transportState === "buffering");
      els.playerShell.classList.toggle("is-ready", interactive && (transportState === "ready" || transportState === "playing"));
      els.playerShell.classList.toggle("is-error", transportState === "error");
    }

    function setTransportState(next) {
      if (transportState === next) {
        syncPlayerState();
        return;
      }
      transportState = next;
      syncPlayerState();
      updateNowUI();
    }

    function setAudioSource(index) {
      if (index < 0 || index >= tracks.length) return false;
      if (audio.dataset.trackIndex === String(index) && audio.src) {
        primedIndex = index;
        return false;
      }
      primedIndex = index;
      audio.dataset.trackIndex = String(index);
      audio.src = tracks[index].src;
      audio.load();
      return true;
    }

    function scheduleWarmup(index) {
      if (!canWarmTrack || index < 0 || index >= tracks.length) return;
      const warm = () => {
        if (hasPlaybackIntent || currentIndex >= 0 || audio.dataset.trackIndex) return;
        setAudioSource(index);
      };
      if ("requestIdleCallback" in window) {
        window.requestIdleCallback(warm, { timeout: 1400 });
      } else {
        warmupTimer = window.setTimeout(warm, 450);
      }
    }

    function applyMediaManifest(manifestAlbum) {
      if (!manifestAlbum) return;

      const coverImage = pickImageVariant(manifestAlbum.cover, "cover");
      const defaultTrackArt = pickImageVariant(manifestAlbum.defaultTrackArt, "cover") || coverImage;

      if (coverImage) {
        album.coverImage = coverImage;
        if (els.coverImg) els.coverImg.src = encodeURI(normalizeAssetPath(coverImage));
      }
      if (defaultTrackArt) album.defaultTrackArt = defaultTrackArt;

      if (Array.isArray(manifestAlbum.tracks)) {
        manifestAlbum.tracks.forEach((manifestTrack, index) => {
          const track = tracks[index];
          if (!track) return;
          const nextSrc = pickAudioVariant(manifestTrack.audio, connection);
          if (nextSrc) track.src = encodeURI(normalizeAssetPath(nextSrc));
          track.art = trackArtFor(album, track.title, index);
        });
      }

      if (!hasPlaybackIntent) {
        audio.removeAttribute("src");
        audio.load();
        delete audio.dataset.trackIndex;
        primedIndex = -1;
        scheduleWarmup(currentIndex >= 0 ? currentIndex : 0);
      }

      updateNowUI();
    }

    function updateTrackButtons() {
      els.trackBtns.forEach((btn) => {
        const idx = Number(btn.getAttribute("data-track-index"));
        const isCurrent = idx === currentIndex;
        const isPlaying = isCurrent && !audio.paused;
        btn.classList.toggle("is-current", isCurrent);
        btn.classList.toggle("is-playing", isPlaying);
        const cta = btn.querySelector(".track-cta");
        if (cta) cta.textContent = isPlaying ? "Pause" : "Play";
      });
    }

    function updateNowUI() {
      const track = currentTrack();
      const loading = hasPlaybackIntent && transportState === "loading";
      const buffering = hasPlaybackIntent && transportState === "buffering";
      const errored = transportState === "error";
      const playing = Boolean(track) && transportState === "playing" && !audio.paused;
      const pct = Number.isFinite(audio.duration) && audio.duration > 0
        ? Math.max(0, Math.min(100, (audio.currentTime / audio.duration) * 100))
        : 0;

      if (!track) {
        if (els.playerShell) els.playerShell.classList.remove("is-playing");
        if (els.nowKicker) els.nowKicker.textContent = `${String(tracks.length).padStart(2, "0")} tracks`;
        if (els.nowTitle) els.nowTitle.textContent = album.label;
        if (els.nowSub) els.nowSub.textContent = "";
        if (els.timeNow) els.timeNow.textContent = "0:00";
        if (els.timeTotal) els.timeTotal.textContent = "0:00";
        if (els.progressFill) els.progressFill.style.width = "0%";
        if (els.discTrackNo) els.discTrackNo.textContent = "--";
        if (els.discMark) els.discMark.textContent = "◎";
        if (els.discLine) els.discLine.textContent = "Album ready";
        if (els.discSubline) els.discSubline.textContent = "idle";
        if (els.playBtn) els.playBtn.textContent = "Play Album";
        if (els.unitPlayBtn) els.unitPlayBtn.textContent = "Play";
      } else {
        if (els.playerShell) els.playerShell.classList.toggle("is-playing", playing);
        if (els.nowKicker) {
          if (errored) els.nowKicker.textContent = "Load error";
          else if (buffering) els.nowKicker.textContent = `Buffering ${String(currentIndex + 1).padStart(2, "0")} / ${tracks.length}`;
          else if (loading) els.nowKicker.textContent = `Loading ${String(currentIndex + 1).padStart(2, "0")} / ${tracks.length}`;
          else els.nowKicker.textContent = `${playing ? "Playing" : "Paused"} ${String(currentIndex + 1).padStart(2, "0")} / ${tracks.length}`;
        }
        if (els.nowTitle) els.nowTitle.textContent = track.title;
        if (els.nowSub) {
          if (errored) els.nowSub.textContent = "Could not load track";
          else if (buffering) els.nowSub.textContent = "Holding the stream steady";
          else if (loading) els.nowSub.textContent = "Pulling audio into the player";
          else els.nowSub.textContent = "";
        }
        if (els.timeNow) els.timeNow.textContent = fmtTime(audio.currentTime);
        if (els.timeTotal) els.timeTotal.textContent = fmtTime(audio.duration);
        if (els.progressFill) els.progressFill.style.width = `${pct}%`;
        if (els.discTrackNo) els.discTrackNo.textContent = String(currentIndex + 1).padStart(2, "0");
        if (els.discMark) {
          if (errored) els.discMark.textContent = "!";
          else if (loading || buffering) els.discMark.textContent = "...";
          else els.discMark.textContent = playing ? "◉" : "◎";
        }
        if (els.discLine) els.discLine.textContent = track.title;
        if (els.discSubline) {
          if (errored) els.discSubline.textContent = "load failed";
          else if (buffering) els.discSubline.textContent = "buffering";
          else if (loading) els.discSubline.textContent = "loading audio";
          else els.discSubline.textContent = playing ? "spinning" : "paused";
        }
        if (els.playBtn) els.playBtn.textContent = loading || buffering ? "Loading..." : playing ? "Pause" : "Resume";
        if (els.unitPlayBtn) els.unitPlayBtn.textContent = loading || buffering ? "Loading..." : playing ? "Pause" : "Resume";
      }
      updateTrackButtons();
      updateTransportStrip(track, playing, loading, buffering, errored);
      syncPlayerState();
    }

    async function playCurrent() {
      if (!currentTrack() && tracks.length) {
        await loadTrack(0, true);
        return;
      }
      hasPlaybackIntent = true;
      if (!audio.src && currentIndex >= 0) setAudioSource(currentIndex);
      setTransportState("loading");
      try {
        await audio.play();
      } catch (err) {
        console.warn("Album page playback blocked", err);
        setTransportState("ready");
      }
      updateNowUI();
    }

    async function loadTrack(index, autoplay = false) {
      if (index < 0 || index >= tracks.length) return;
      currentIndex = index;
      hasPlaybackIntent = true;
      setAudioSource(index);
      setTransportState("loading");
      updateNowUI();
      if (autoplay) await playCurrent();
    }

    function togglePlay() {
      if (!tracks.length) return;
      if (currentIndex < 0) {
        loadTrack(0, true);
      } else if (audio.paused) {
        playCurrent();
      } else {
        audio.pause();
      }
    }

    function nextTrack(fromEnded = false) {
      if (!tracks.length) return;
      if (fromEnded && currentIndex >= tracks.length - 1) {
        audio.pause();
        updateNowUI();
        return;
      }
      const next = currentIndex < 0 ? 0 : (currentIndex + 1) % tracks.length;
      loadTrack(next, true);
    }

    function prevTrack() {
      if (!tracks.length) return;
      if (currentIndex >= 0 && audio.currentTime > 3) {
        audio.currentTime = 0;
        updateNowUI();
        return;
      }
      const prev = currentIndex < 0 ? 0 : (currentIndex - 1 + tracks.length) % tracks.length;
      loadTrack(prev, true);
    }

    function albumPublicAssetUrl(source) {
      if (!source) return "";
      if (/^(?:https?:|data:)/i.test(source)) return source;
      try {
        return new URL(encodeURI(normalizeAssetPath(source)), window.location.href).toString();
      } catch {
        return source;
      }
    }

    function qrImageUrl(url) {
      return `https://api.qrserver.com/v1/create-qr-code/?size=900x900&margin=18&data=${encodeURIComponent(url)}`;
    }

    function albumQrSvg() {
      const artSrc = albumPublicAssetUrl(album.coverImage || album.defaultTrackArt || "");
      const qrUrl = qrImageUrl(pageUrl);
      return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
  <defs>
    <filter id="bw"><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="linear" slope="1.3" intercept="-0.06"/><feFuncG type="linear" slope="1.3" intercept="-0.06"/><feFuncB type="linear" slope="1.3" intercept="-0.06"/></feComponentTransfer></filter>
    <style>
      .mono { font-family: Menlo, Consolas, "Courier New", monospace; fill: #000; }
      .label { font-size: 32px; font-weight: 900; letter-spacing: 5px; text-transform: uppercase; }
      .title { font-size: 70px; font-weight: 900; letter-spacing: 2px; text-transform: uppercase; }
      .small { font-size: 24px; font-weight: 900; }
    </style>
  </defs>
  <rect width="1080" height="1350" fill="#fff"/>
  <rect x="30" y="30" width="1020" height="1290" fill="#fff" stroke="#000" stroke-width="8"/>
  <g transform="translate(62 58) scale(.35)">
    <path d="M100 18 Q142 38 172 60 Q171 120 140 160 Q100 182 60 160 Q29 120 28 60 Q58 38 100 18 Z" fill="#fff" stroke="#000" stroke-width="10"/>
    <path d="M100 35 Q130 49 150 64 Q150 111 128 141 Q100 158 72 141 Q50 111 50 64 Q70 49 100 35 Z" fill="none" stroke="#000" stroke-width="5"/>
    <circle cx="100" cy="94" r="28" fill="none" stroke="#000" stroke-width="9"/>
    <path d="M72 130 L100 69 L128 130" fill="none" stroke="#000" stroke-width="9" stroke-linejoin="round"/>
  </g>
  <text x="155" y="100" class="mono label">MOTO ALBUM QR</text>
  <text x="930" y="100" class="mono label" text-anchor="end">${String(album.files.length).padStart(2, "0")}</text>
  <line x1="30" y1="140" x2="1050" y2="140" stroke="#000" stroke-width="8"/>
  <rect x="78" y="190" width="360" height="360" fill="#f4f4f4" stroke="#000" stroke-width="6"/>
  ${artSrc ? `<image href="${escapeHtml(artSrc)}" x="84" y="196" width="348" height="348" preserveAspectRatio="xMidYMid slice" filter="url(#bw)"/>` : `<text x="258" y="385" class="mono title" text-anchor="middle">MOTO</text>`}
  <rect x="510" y="190" width="492" height="492" fill="#fff" stroke="#000" stroke-width="6"/>
  <image href="${escapeHtml(qrUrl)}" x="530" y="210" width="452" height="452" preserveAspectRatio="xMidYMid meet"/>
  <line x1="30" y1="730" x2="1050" y2="730" stroke="#000" stroke-width="8"/>
  <foreignObject x="72" y="770" width="936" height="220">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font: 900 70px/.92 Menlo, Consolas, 'Courier New', monospace; text-transform: uppercase; overflow-wrap: anywhere; color: #000;">${escapeHtml(album.label)}</div>
  </foreignObject>
  <text x="72" y="1045" class="mono label">${escapeHtml(album.files.length)} TRACKS / VOLHOLLA</text>
  <foreignObject x="72" y="1090" width="936" height="120">
    <div xmlns="http://www.w3.org/1999/xhtml" style="font: 900 24px/1.2 Menlo, Consolas, 'Courier New', monospace; overflow-wrap: anywhere; color: #000;">${escapeHtml(pageUrl)}</div>
  </foreignObject>
  <line x1="30" y1="1242" x2="1050" y2="1242" stroke="#000" stroke-width="8"/>
  <text x="72" y="1304" class="mono small">SCAN TO OPEN ALBUM PAGE</text>
</svg>`;
    }

    function downloadText(filename, text, type) {
      const blob = new Blob([text], { type });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    function downloadAlbumQrImage() {
      downloadText(`${album.pageSlug || album.key}-qr.svg`, albumQrSvg(), "image/svg+xml");
      if (els.topQrBtn) {
        els.topQrBtn.textContent = "✓ QR";
        setTimeout(() => { els.topQrBtn.textContent = "QR Image"; }, 1200);
      }
      if (els.headMenu) els.headMenu.open = false;
    }

    async function sharePage() {
      try {
        const mode = await copyOrShare(pageUrl, album.label);
        if (els.sendBtn) els.sendBtn.textContent = mode === "copied" ? "✓ Copied" : "✓ Sent";
        if (els.topShare) els.topShare.textContent = "✓";
      } catch (err) {
        if (!err || err.name !== "AbortError") {
          window.prompt("Copy album URL", pageUrl);
        } else {
          return;
        }
      }
      setTimeout(() => {
        if (els.sendBtn) els.sendBtn.textContent = "Send";
        if (els.topShare) els.topShare.textContent = "Send";
      }, 1200);
    }

    if (els.playBtn) els.playBtn.addEventListener("click", togglePlay);
    if (els.prevBtn) els.prevBtn.addEventListener("click", prevTrack);
    if (els.nextBtn) els.nextBtn.addEventListener("click", nextTrack);
    if (els.unitPlayBtn) els.unitPlayBtn.addEventListener("click", togglePlay);
    if (els.unitPrevBtn) els.unitPrevBtn.addEventListener("click", prevTrack);
    if (els.unitNextBtn) els.unitNextBtn.addEventListener("click", nextTrack);
    if (els.discTapTarget) {
      els.discTapTarget.addEventListener("click", togglePlay);
      els.discTapTarget.setAttribute("role", "button");
      els.discTapTarget.setAttribute("tabindex", "0");
      els.discTapTarget.setAttribute("aria-label", "Play or pause album");
      els.discTapTarget.addEventListener("keydown", (event) => {
        if (event.key !== "Enter" && event.key !== " ") return;
        event.preventDefault();
        togglePlay();
      });
    }
    if (els.sendBtn) els.sendBtn.addEventListener("click", sharePage);
    if (els.topShare) els.topShare.addEventListener("click", sharePage);
    if (els.topQrBtn) els.topQrBtn.addEventListener("click", downloadAlbumQrImage);
    if (els.topCopyBtn) {
      els.topCopyBtn.addEventListener("click", async () => {
        try {
          if (navigator.clipboard?.writeText) {
            await navigator.clipboard.writeText(pageUrl);
            els.topCopyBtn.textContent = "✓ Copied";
            setTimeout(() => { els.topCopyBtn.textContent = "Copy URL"; }, 1200);
          } else {
            window.prompt("Copy album URL", pageUrl);
          }
        } catch {
          window.prompt("Copy album URL", pageUrl);
        } finally {
          if (els.headMenu) els.headMenu.open = false;
        }
      });
    }
    if (els.copyBtn) {
      els.copyBtn.addEventListener("click", async () => {
        try {
          if (navigator.clipboard?.writeText) {
            await navigator.clipboard.writeText(pageUrl);
            els.copyBtn.textContent = "✓ Copied";
            setTimeout(() => { els.copyBtn.textContent = "Copy URL"; }, 1200);
          } else {
            sharePage();
          }
        } catch {
          sharePage();
        }
      });
    }
    if (els.retryBtn) {
      els.retryBtn.addEventListener("click", () => {
        if (currentIndex >= 0) loadTrack(currentIndex, true);
        else loadTrack(0, true);
      });
    }
    if (els.jumpTracksBtn) {
      els.jumpTracksBtn.addEventListener("click", () => {
        if (els.tracksPanel) els.tracksPanel.open = true;
        (els.tracksPanel || root.querySelector(".tracks-panel"))?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }
    if (els.unitOpenTracksBtn) {
      els.unitOpenTracksBtn.addEventListener("click", () => {
        if (els.tracksPanel) els.tracksPanel.open = true;
        (els.tracksPanel || root.querySelector(".tracks-panel"))?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }
    if (els.jumpVisualsBtn) {
      els.jumpVisualsBtn.addEventListener("click", () => {
        if (els.visualsPanel) els.visualsPanel.open = true;
        els.visualsPanel?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    }

    els.trackBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-track-index"));
        if (!Number.isFinite(idx)) return;
        if (idx === currentIndex) togglePlay();
        else loadTrack(idx, true);
      });
    });

    audio.addEventListener("play", updateNowUI);
    audio.addEventListener("pause", () => {
      if (transportState !== "error") setTransportState("ready");
      updateNowUI();
    });
    audio.addEventListener("timeupdate", updateNowUI);
    audio.addEventListener("loadstart", () => {
      if (hasPlaybackIntent) setTransportState("loading");
    });
    audio.addEventListener("loadedmetadata", () => {
      if (hasPlaybackIntent && audio.paused) setTransportState("ready");
      updateNowUI();
    });
    audio.addEventListener("canplay", () => {
      if (hasPlaybackIntent && audio.paused) setTransportState("ready");
    });
    audio.addEventListener("waiting", () => {
      if (hasPlaybackIntent) setTransportState("buffering");
    });
    audio.addEventListener("seeking", () => {
      if (hasPlaybackIntent) setTransportState("buffering");
    });
    audio.addEventListener("seeked", () => {
      if (!hasPlaybackIntent) return;
      setTransportState(audio.paused ? "ready" : "playing");
    });
    audio.addEventListener("playing", () => {
      setTransportState("playing");
      updateNowUI();
    });
    audio.addEventListener("ended", () => nextTrack(true));
    audio.addEventListener("error", () => {
      setTransportState("error");
      if (els.nowKicker) els.nowKicker.textContent = "Error";
      if (els.nowSub) els.nowSub.textContent = "Could not load track";
    });

    updateNowUI();
    scheduleWarmup(0);
    if (connection?.addEventListener) connection.addEventListener("change", updateNowUI);
    root.__albumPage = { album, tracks, audio, loadTrack, togglePlay, nextTrack, prevTrack, applyMediaManifest };
  }

  function copyOrShare(url, label) {
    const data = {
      title: `${label} · VOLHOLLA`,
      text: `${label} album page`,
      url
    };
    return (async () => {
      if (navigator.share) {
        await navigator.share(data);
        return "shared";
      }
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(url);
        return "copied";
      }
      window.prompt("Copy album URL", url);
      return "prompt";
    })();
  }

  function init() {
    const root = document.querySelector("[data-album-page]");
    if (!root) return;
    const params = new URLSearchParams(window.location.search);
    const pageSlug = window.location.pathname.split("/").pop()?.replace(/\.html$/i, "") || "";
    const key = normalizeAlbumKey(root.getAttribute("data-album-page") || params.get("album") || pageSlug);
    const album = ALBUMS[key] || ALBUMS.volholla;

    document.title = `${album.label} · Album Page`;
    document.body.style.setProperty("--accent-a", album.accentA);
    document.body.style.setProperty("--accent-b", album.accentB);

    const hallHref = `./index.html?album=${encodeURIComponent(album.hallKey)}`;
    const op2Href = `../op2.html?a=${encodeURIComponent(album.op2Key)}&b=${encodeURIComponent(album.op2Pair)}`;
    const pageUrl = window.location.href;

    root.innerHTML = `
      <div class="top-rack">
        <div class="top-rack-card">
          <div class="te-strip">
            <div class="left">
              <span class="te-led" aria-hidden="true"></span>
              <span class="mono">Send + Play</span>
            </div>
            <span class="tag">${escapeHtml(album.files.length)} Tracks</span>
          </div>
          <div class="head">
            <div class="brand">
              <div class="shield">${shieldSvg(album.accentA, album.accentB, "ring")}</div>
              <div class="title-wrap">
                <h1>${escapeHtml(album.label)}</h1>
              </div>
            </div>
            <div class="pills">
              <button class="btn primary" type="button" id="sharePageBtn" aria-label="Share this album page">Send</button>
              <details class="head-menu">
                <summary class="btn ghost" aria-label="More album actions">⋯</summary>
                <div class="head-menu-panel">
                  <a class="btn" href="${escapeHtml(hallHref)}" aria-label="Open library view for this album">Library</a>
                  <a class="btn" href="${escapeHtml(op2Href)}" aria-label="Open mix view for this album pair">Mix</a>
                  <a class="btn" href="./index.html" aria-label="All album pages">Albums</a>
                  <button class="btn" type="button" id="copyTopUrlBtn" aria-label="Copy album page URL">Copy URL</button>
                  <button class="btn" type="button" id="downloadAlbumQrBtn" aria-label="Download album QR image">QR Image</button>
                </div>
              </details>
            </div>
          </div>
        </div>
      </div>

      <div class="layout">
        <section class="panel hero-panel">
          <div class="hero-grid">
            <div class="cover-frame">
              <div class="cover-head" aria-label="Primary playback controls">
                <button class="cover-mini-btn" type="button" id="unitPrevTrackBtn">Prev</button>
                <button class="cover-mini-btn is-primary" type="button" id="unitPlayAlbumBtn">Play</button>
                <button class="cover-mini-btn" type="button" id="unitNextTrackBtn">Next</button>
              </div>
              <div class="cover-square">
                ${album.coverImage
                  ? `<img src="${escapeHtml(encodeURI(normalizeAssetPath(album.coverImage)))}" alt="${escapeHtml(album.label)} cover artwork">`
                  : `<div class="fallback">${shieldSvg(album.accentA, album.accentB, "tri")}</div>`}
              </div>
              <div class="cover-foot">
                <button class="track-shelf-open" type="button" id="unitOpenTracksBtn">
                  <span class="count">${String(album.files.length).padStart(2, "0")} tracks</span>
                  <span class="label">Track List</span>
                </button>
              </div>
            </div>
            <div class="hero-text">
              <div class="album-player" id="albumPlayerShell">
                <div class="album-player-head">
                  <div class="album-now">
                    <div class="album-now-kicker" id="albumNowKicker">${String(album.files.length).padStart(2, "0")} tracks</div>
                    <div class="album-now-title" id="albumNowTitle">${escapeHtml(album.label)}</div>
                    <div class="album-now-sub" id="albumNowSub"></div>
                  </div>
                  <div class="album-time">
                    <span id="albumTimeNow">0:00</span>
                    <span class="sep">/</span>
                    <span id="albumTimeTotal">0:00</span>
                  </div>
                </div>
                <div class="transport-strip" aria-live="polite">
                  <div class="transport-copy">
                    <span class="transport-dot" aria-hidden="true"></span>
                    <span class="transport-text" id="albumTransportText">Album ready. Choose a track or press Play.</span>
                  </div>
                  <div class="transport-badges">
                    <span class="transport-chip" id="albumTransportModeChip" hidden>Lite</span>
                    <span class="transport-chip" id="albumTransportSignalChip" hidden></span>
                    <button type="button" class="transport-chip transport-retry" id="albumRetryBtn" hidden>Retry</button>
                  </div>
                </div>
                <div class="transport-rail" aria-hidden="true"><div class="transport-rail-fill" id="albumTransportRailFill"></div></div>
                <div class="album-progress" aria-hidden="true">
                  <div class="album-progress-fill" id="albumProgressFill"></div>
                </div>
                <div class="disc-stage">
                  <div class="disc-wrap">
                    <div class="disc-shadow"></div>
                    <div class="disc">
                      <div class="disc-label">
                        <div class="disc-label-inner">
                          <div class="disc-track-no" id="discTrackNo">--</div>
                          <div class="disc-track-mark" id="discTrackMark">◎</div>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div class="disc-readout">
                    <div class="mono">Disc Viz</div>
                    <div class="line" id="discLine">${escapeHtml(album.label)}</div>
                    <div class="subline" id="discSubline">idle</div>
                  </div>
                </div>
                <div class="album-controls">
                  <button class="btn icon-btn" type="button" id="prevTrackBtn" aria-label="Previous track">Prev</button>
                  <button class="btn primary play-btn" type="button" id="playAlbumBtn" aria-label="Play or pause album">Play Album</button>
                  <button class="btn icon-btn" type="button" id="nextTrackBtn" aria-label="Next track">Next</button>
                </div>
              </div>
            </div>
          </div>
        </section>

        <details class="panel tracks-panel" id="albumTracksPanel" open>
          <summary class="tracks-summary">
            <span class="left">
              <span class="title">Tracks</span>
              <span class="mono">${String(album.files.length)} items</span>
            </span>
            <span class="caret" aria-hidden="true">▾</span>
          </summary>
          <div class="section">
            <ol class="track-list" id="albumTrackList">
              ${renderTrackList(album)}
            </ol>
          </div>
        </details>

        <div style="grid-column: 1 / -1;">
          ${album.trackArtByTitle ? renderVisualPanel(album) : ""}
        </div>
      </div>
    `;
    mountAlbumPlayer(root, album, pageUrl);
    loadMediaManifest().then((manifest) => {
      root.__albumPage?.applyMediaManifest?.(manifest?.albums?.[album.key] || null);
    });
  }

  init();
})();
