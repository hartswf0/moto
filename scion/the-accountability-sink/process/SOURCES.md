# SOURCES: archival footage across the 13 final films

Aggregated from every `NN-slug/final/source-ledger.json` by a one-off script (the ledgers differ in shape from film to film; fields were normalised). Clip records were **deduplicated by clip id** (the 8-character UUID prefix, because some ledgers store only that). Collections and the archive-stated rights come from the release rights pass, [release/RIGHTS.md](../release/RIGHTS.md) / `release/rights-pass.json`, matched by source page and then by title.

**Rights, plainly.** Every ledger marks every clip *unverified* (the FINAL-BRIEF told makers to log everything and clear later). The rights pass then read each source page: **CLEARED-ON-RECORD** means the archive page itself states public domain (or no known restrictions). That is evidence for a human sign-off, not a legal clearance. **NEEDS DECISION** means no readable rights statement was found: sign off, replace or cut before publishing.

**Totals.** 1068 ledger rows → **377 distinct clips** from **239 distinct source films** in **16 collections**. Source films by rights-pass status: CLEARED-ON-RECORD 226, NEEDS DECISION 12, NOT IN RIGHTS PASS 1.

Clips per film: 01 135, 02 101, 03 27, 04 81, 05 42, 06 69, 07 52, 08 157, 09 59, 10 62, 11 85, 12 72, 13 122 (a clip used in several films counts once per film).

Clip resolutions (as delivered by movingimagearchive.com): 320x240 276, 640x480 59, 1920x1080 16, 1440x1080 11, 1438x1080 5, 720x480 3, 360x240 2, 640x360 1, see reel/out/clips 1, 320x240 (upscaled 2x to a 640x480 plate, GrabCut matte; built by the reel, cache read-only) 1, 1280x720 (decoded 640x360) 1, 426x240 1. Most of the archive is 320x240, which is why the films lean on engraving, glass, paper, CRT and other treatments that hide upscaling.

**Reconciling with the release copy.** [release/RIGHTS.md](../release/RIGHTS.md) counts **1,071 ledger clip entries from 236 source films**; those are the figures quoted in the release copy. This aggregation reads the same ledgers but drops the 3 `removed_in_repair` rows in 06 and groups source films by source page (falling back to title), which gives 1,068 rows and 239 source films. The difference is bookkeeping, not missing footage.

The clip-level table, one row per clip id, is [sources.csv](sources.csv) (columns: clip id, title, year, collection, films, resolution, clip URL, source page, ledger rights, rights-pass status, archive-stated rights, sharper archive.org master if known).

## Contents

* [Prelinger Archives (Internet Archive)](#prelinger-archives-internet-archive) (144 source films)
* [U.S. Government Films (Internet Archive collection)](#us-government-films-internet-archive-collection) (30 source films)
* [Netherlands Institute for Sound & Vision — Open Images](#netherlands-institute-for-sound--vision--open-images) (13 source films)
* [Unattributed (no readable source page)](#unattributed-no-readable-source-page) (13 source films)
* [Ephemeral Films (Internet Archive collection)](#ephemeral-films-internet-archive-collection) (8 source films)
* [Feature Films (Internet Archive collection)](#feature-films-internet-archive-collection) (6 source films)
* [Stock Footage (Internet Archive collection)](#stock-footage-internet-archive-collection) (5 source films)
* [Home Movies (Internet Archive collection)](#home-movies-internet-archive-collection) (4 source films)
* [Belmont Community Moving Image Archive (Internet Archive collection)](#belmont-community-moving-image-archive-internet-archive-collection) (4 source films)
* [Library of Congress — explicit public-domain National Film Registry set](#library-of-congress--explicit-public-domain-national-film-registry-set) (4 source films)
* [Silent Films (Internet Archive collection)](#silent-films-internet-archive-collection) (2 source films)
* [FedFlix / Public.Resource.Org](#fedflix--publicresourceorg) (2 source films)
* [Prelinger Home Movies (Internet Archive)](#prelinger-home-movies-internet-archive) (1 source films)
* [NARA ARC mirror / FedFlix](#nara-arc-mirror--fedflix) (1 source films)
* [Library of Congress](#library-of-congress) (1 source films)
* [NLM History of Medicine / Internet Archive mirror](#nlm-history-of-medicine--internet-archive-mirror) (1 source films)
* [Sharper archive.org masters pending](#sharper-archiveorg-masters-pending)
* [Removed during repair](#removed-during-repair)

## Prelinger Archives (Internet Archive)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [1936 Pittsburgh Flood (Part II)](https://www.movingimagearchive.com/sources/1936-pittsburgh-flood-part-ii-58c6ea95) | 1936 | 03 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [[Chevrolet Sales Convention Musical]](https://www.movingimagearchive.com/sources/chevrolet-sales-convention-musical-10f068f1) | 1954 | 02 08 09 10 11 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [[First Private Atom Power Plant Opens]](https://www.movingimagearchive.com/sources/first-private-atom-power-plant-opens) | 1957 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [[Gilmore Bros., Aviation Pioneers]](https://www.movingimagearchive.com/sources/gilmore-bros-aviation-pioneers-aa0d0802) | 1931 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [[Reno Flood]](https://www.movingimagearchive.com/sources/reno-flood-878d25a3) | 1927 | 09 10 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [According to Plan: The Story of Modern Sidewalls for the Homes of America](https://www.movingimagearchive.com/sources/according-to-plan-the-story-of-modern-sidewalls-for-the-homes-of-america-f9aa01e9) | 1952 | 01 10 11 12 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Adelante Cubanos (Part I)](https://www.movingimagearchive.com/sources/adelante-cubanos-part-i-e8e589c3) | 1959 | 02 07 08 09 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Agriculture USA](https://www.movingimagearchive.com/sources/agriculture-usa-ef42bdd9) | n.d. | 01 11 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Alaska's Silver Millions (Part II)](https://www.movingimagearchive.com/sources/alaska-s-silver-millions-part-ii-dab7e1d5) | 1936 | 02 08 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Alchemist In Hollywood, The (Part I)](https://www.movingimagearchive.com/sources/alchemist-in-hollywood-the-part-i-145ca855) | 1940 | 01 08 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Alchemist In Hollywood, The (Part II)](https://www.movingimagearchive.com/sources/alchemist-in-hollywood-the-part-ii-ae688320) | 1940 | 01 08 09 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Along the Way](https://www.movingimagearchive.com/sources/along-the-way-55c3ecf9) | 1968 | 08 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [American Engineer (Part IV)](https://www.movingimagearchive.com/sources/american-engineer-part-iv-b2513146) | 1956 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [American Frontier (Part I)](https://www.movingimagearchive.com/sources/american-frontier-part-i-07eba543) | 1953 | 01 04 07 08 10 11 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [American Harvest (Part I)](https://www.movingimagearchive.com/sources/american-harvest-part-i-5956f2fc) | 1955 | 10 11 12 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [American Harvest (Part II)](https://www.movingimagearchive.com/sources/american-harvest-part-ii-22cefcd3) | 1955 | 02 04 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [American Look (Part III)](https://www.movingimagearchive.com/sources/american-look-part-iii-dff43f89) | 1958 | 02 08 09 10 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [At This Moment (Part I)](https://www.movingimagearchive.com/sources/at-this-moment-part-i-91679b40) | 1954 | 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Auto-Lite on Parade](https://www.movingimagearchive.com/sources/auto-lite-on-parade-28ae0b8e) | 1940 | 01 02 04 05 06 07 08 09 10 11 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Automotive Service](https://www.movingimagearchive.com/sources/automotive-service) | 1940 | 12 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Banks And Credits](https://www.movingimagearchive.com/sources/banks-and-credits-71c83c4f) | 1948 | 01 02 05 08 | 4 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Basic Typing, Part I: Methods (Part I)](https://www.movingimagearchive.com/sources/basic-typing-part-i-methods-part-i-07da0dde) | 1944 | 06 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Basic Typing, Part I: Methods (Part II)](https://www.movingimagearchive.com/sources/basic-typing-part-i-methods-part-ii-280dfac3) | 1944 | 01 04 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Behind Your Radio Dial: The Story of NBC](https://www.movingimagearchive.com/sources/behind-your-radio-dial-the-story-of-nbc-49ee8785) | 1947 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Belo Horizonte](https://www.movingimagearchive.com/sources/belo-horizonte-144b2ce5) | 1949 | 02 03 04 06 07 08 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Best Food In Town](https://www.movingimagearchive.com/sources/best-food-in-town-81918544) | n.d. | 11 | 4 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Big Train, The (Part I)](https://www.movingimagearchive.com/sources/big-train-the-part-i-be49d482) | 1950 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Big Train, The (Part II)](https://www.movingimagearchive.com/sources/big-train-the-part-ii-b8c82d6e) | 1950 | 01 02 04 05 06 08 09 10 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Big Trains Rolling](https://www.movingimagearchive.com/sources/bigtrain1955) | 1955 | 01 04 06 13 | 4 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Bookkeeping and Accounting](https://www.movingimagearchive.com/sources/bookkeeping-and-accounting-f2f8da86) | 1945 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Boulder Dam](https://www.movingimagearchive.com/sources/boulder-dam-770252fd) | n.d. | 01 03 04 05 09 10 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Boulder Dam (Part I)](https://www.movingimagearchive.com/sources/boulder-dam-part-i-91b1ef44) | 1931 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [California Is Climate](https://www.movingimagearchive.com/sources/california-is-climate-ab16dfd5) | 1958 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Care of the Hair and Nails](https://www.movingimagearchive.com/sources/care-of-the-hair-and-nails) | 1951 | 06 13 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Care of the Skin](https://www.movingimagearchive.com/sources/care-of-the-skin) | 1949 | 03 07 10 12 13 | 2 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Chicken of Tomorrow, The](https://www.movingimagearchive.com/sources/chicken-of-tomorrow-the-be126e6a) | 1948 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [City Water Supply](https://www.movingimagearchive.com/sources/city-water-supply-f655cbe6) | 1941 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Communications Primer, A](https://www.movingimagearchive.com/sources/communications-primer-a-91b82445) | n.d. | 01 02 04 07 08 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Consumers Want to Know (Part I)](https://www.movingimagearchive.com/sources/consumers-want-to-know-part-i-9f629665) | 1960 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Copper Mining and Smelting](https://www.movingimagearchive.com/sources/copper-mining-and-smelting-c289eece) | n.d. | 08 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Dateline Long Island (Pt 2)](https://www.movingimagearchive.com/sources/dateline-long-island-pt-2-be321bc2) | n.d. | 11 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Dateline: Long Island (Pt 1)](https://www.movingimagearchive.com/sources/dateline-long-island-pt-1-f054530e) | n.d. | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Despotism](https://www.movingimagearchive.com/sources/despotism) | 1946 | 06 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Don't Talk to Strangers](https://www.movingimagearchive.com/sources/don-t-talk-to-strangers) | n.d. | 04 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Door to Heaven, The](https://www.movingimagearchive.com/sources/door-to-heaven-the) | 1941 | 02 04 08 12 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Dynamic American City, The (Part II)](https://www.movingimagearchive.com/sources/dynamic-american-city-the-part-ii-99406fc9) | 1956 | 01 08 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Easy Does It](https://www.movingimagearchive.com/sources/easy-does-it) | 1940 | 08 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Electrician, The](https://www.movingimagearchive.com/sources/electrician-the-d3276fba) | 1942 | 05 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Fashion's Favorite (Part II)](https://www.movingimagearchive.com/sources/fashion-s-favorite-part-ii-e215b888) | n.d. | 01 02 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Film Mystery, A (Dreft Screen Ad)](https://www.movingimagearchive.com/sources/film-mystery-a-dreft-screen-ad-56444055) | 1937 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Fire](https://www.movingimagearchive.com/sources/fire-5890b601) | 1946 | 01 03 07 08 09 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Fire and Police Service](https://www.movingimagearchive.com/sources/fire-and-police-service-525c31a5) | 1947 | 01 02 04 06 08 09 10 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Flying Businessman](https://www.movingimagearchive.com/sources/flying-businessman-fb66b945) | 1953 | 01 02 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [For Health and Happiness](https://www.movingimagearchive.com/sources/for-health-and-happiness) | 1941 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Foundation Foods](https://www.movingimagearchive.com/sources/foundation-foods-71ec0a67) | 1951 | 01 04 06 08 10 11 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Frigidaire Finale 1957](https://www.movingimagearchive.com/sources/frigidaire-finale-1957-ed70195b) | 1957 | 02 08 10 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [From Trees to Tribunes (Part III)](https://www.movingimagearchive.com/sources/from-trees-to-tribunes-part-iii-9f4d4eec) | 1931 | 01 02 04 05 06 08 09 10 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Front Line, The](https://www.movingimagearchive.com/sources/front-line-the-6bd8add6) | 1965 | 01 02 04 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Fundo in Chile](https://www.movingimagearchive.com/sources/fundo-in-chile-1112adf6) | 1949 | 01 02 06 08 09 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Getting Acquainted With Engineering (Part I)](https://www.movingimagearchive.com/sources/getting-acquainted-with-engineering-part-i-08195551) | 1950 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Girls Beware](https://www.movingimagearchive.com/sources/girls-beware) | 1961 | 01 02 06 08 11 12 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Golden Gate City](https://www.movingimagearchive.com/sources/golden-gate-city-f9fc6af6) | n.d. | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 5 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Golden Harvest...Fifty Years of Calpak Progress](https://www.movingimagearchive.com/sources/golden-harvest-fifty-years-of-calpak-progress-3f70c626) | 1950 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Henry Ford's Mirror of America (Part II)](https://www.movingimagearchive.com/sources/henry-ford-s-mirror-of-america-part-ii-47a33aad) | 1962 | 02 04 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [How Our Country Grew](https://www.movingimagearchive.com/sources/how-our-country-grew-b8ae9e69) | 1950 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [How to Be Well Groomed](https://www.movingimagearchive.com/sources/how-to-be-well-groomed) | 1949 | 10 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [How to Use Classroom Films](https://www.movingimagearchive.com/sources/how-to-use-classroom-films-da401a1f) | 1963 | 11 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Invitation to a Nation](https://www.movingimagearchive.com/sources/invitation-to-a-nation-b390480b) | 1946 | 02 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Iron Country](https://www.movingimagearchive.com/sources/iron-country-iron-ore-and-minnesota-s-future-cc0f7f03) | 1952 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [It Happens Every Noon](https://www.movingimagearchive.com/sources/it-happens-every-noon-0e5b3f69) | 1966 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [It Takes Everybody to Build This Land](https://www.movingimagearchive.com/sources/it-takes-everybody-to-build-this-land-7d7a4c15) | 1951 | 01 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Kentucky Pioneers](https://www.movingimagearchive.com/sources/kentucky-pioneers-061890c6) | 1941 | 01 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Learning to Set Type](https://www.movingimagearchive.com/sources/learning-to-set-type-cd3e58ef) | 1959 | 02 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Letter From an Airline Pilot (Part I)](https://www.movingimagearchive.com/sources/letter-from-an-airline-pilot-part-i-1f1664ea) | n.d. | 01 03 05 06 07 08 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Life Insurance Occupations](https://www.movingimagearchive.com/sources/life-insurance-occupations-dc04aee1) | 1948 | 01 02 04 06 08 10 | 5 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Long Distance](https://www.movingimagearchive.com/sources/long-distance-09e45519) | 1941 | 01 05 06 08 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Look to Lockheed for Leadership (Part I)](https://www.movingimagearchive.com/sources/look-to-lockheed-for-leadership-part-i-8ea27ccd) | 1940 | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Looking Ahead Through Plexiglas A](https://www.movingimagearchive.com/sources/looking-ahead-through-plexiglas-a-4d26a238) | n.d. | 01 02 08 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Mainline U.S.A.](https://www.movingimagearchive.com/sources/mainline-u-s-a-ecc89cad) | 1957 | 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Master Hands (Part IV)](https://www.movingimagearchive.com/sources/master-hands-part-iv-3b3cd82f) | 1936 | 01 06 08 09 11 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Men, Steel and Earthquakes](https://www.movingimagearchive.com/sources/men-steel-and-earthquakes-2e6103c5) | 1960 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Mental Hospital](https://www.movingimagearchive.com/sources/mental-hospital) | 1953 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Midwest Holiday (Part II)](https://www.movingimagearchive.com/sources/midwest-holiday-part-ii-820ce152) | 1952 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Miss Clark Introduces Panorama](https://www.movingimagearchive.com/sources/miss-clark-introduces-panorama-1e697f83) | 1960 | 01 04 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [More Power to You](https://www.movingimagearchive.com/sources/more-power-to-you) | n.d. | 08 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [My Dad's Company](https://www.movingimagearchive.com/sources/my-dad-s-company-b83fb22c) | 1946 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Operator Toll Dialing: Teamwork](https://www.movingimagearchive.com/sources/operator-toll-dialing-teamwork-b821f148) | 1949 | 05 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Overs and Outs](https://www.movingimagearchive.com/sources/overs-and-outs-4d324b63) | 1964 | 04 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Pennsylvania Fish Commission](https://www.movingimagearchive.com/sources/pennsylvania-fish-commission-fec81b4d) | 1953 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Place to Live, A](https://www.movingimagearchive.com/sources/place-to-live-a-7f791137) | 1948 | 01 08 10 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Preventing the Spread of Disease](https://www.movingimagearchive.com/sources/preventing-the-spread-of-disease) | 1940 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Printing](https://www.movingimagearchive.com/sources/printing) | 1947 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Reasons Why, The (Part I)](https://www.movingimagearchive.com/sources/reasons-why-the-part-i-621e7ffc) | 1959 | 02 04 08 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Rochester: A City of Quality (Part II)](https://www.movingimagearchive.com/sources/rochester-a-city-of-quality-part-ii-8c3943ee) | 1963 | 02 04 07 08 09 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Safety: Harm Hides at Home](https://www.movingimagearchive.com/sources/safety-harm-hides-at-home-dcd9fd10) | n.d. | 01 03 05 06 07 08 09 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Seeing London](https://www.movingimagearchive.com/sources/seeing-london) | n.d. | 02 04 08 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Shock Troops of Disaster: The Story of the New England Hurricane](https://www.movingimagearchive.com/sources/shock-troops-of-disaster-the-story-of-the-new-england-hurricane-3442bf83) | 1938 | 01 09 10 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Show 'Em the Road (Part II)](https://www.movingimagearchive.com/sources/show-em-the-road-part-ii-802696c6) | 1954 | 02 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Singing Wires](https://www.movingimagearchive.com/sources/singing-wires-d80fe718) | 1951 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Sixth Chair, The](https://www.movingimagearchive.com/sources/sixth-chair-the-994348c6) | 1949 | 02 04 06 08 10 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Something New From Something Old](https://www.movingimagearchive.com/sources/something-new-from-something-old-1d1276c0) | 1958 | 01 02 04 06 07 08 11 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Speeding Speech](https://www.movingimagearchive.com/sources/speeding-speech-8ce0c21f) | 1950 | 01 05 08 13 | 3 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Spring Comes to a Pond](https://www.movingimagearchive.com/sources/spring-comes-to-a-pond-e46f38e8) | 1952 | 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Story of a City: New York](https://www.movingimagearchive.com/sources/story-of-a-city-new-york-370791ea) | 1946 | 01 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Story of Television](https://www.movingimagearchive.com/sources/story-of-television-c3331401) | n.d. | 01 02 04 06 07 08 09 10 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Story of Television, The](https://www.movingimagearchive.com/sources/story-of-television-the-190a13f2) | 1956 | 05 08 10 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Success in Business](https://www.movingimagearchive.com/sources/success-in-business-0530740a) | 1928 | 02 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Technicolor for Industrial Films](https://www.movingimagearchive.com/sources/technicolor-for-industrial-films) | 1949 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Telegram for America](https://www.movingimagearchive.com/sources/telegram-for-america-190fa1d7) | 1956 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Telephone and Telegraph](https://www.movingimagearchive.com/sources/telephone-and-telegraph) | 1946 | 01 02 04 05 06 07 08 10 11 12 13 | 4 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [This is Coffee](https://www.movingimagearchive.com/sources/this-is-coffee) | 1961 | 01 02 04 06 08 09 11 12 13 | 3 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [This Is My Railroad (Part I)](https://www.movingimagearchive.com/sources/this-is-my-railroad-part-i-71fe9022) | 1940 | 02 06 07 08 09 10 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [This Is My Railroad (Part II)](https://www.movingimagearchive.com/sources/this-is-my-railroad-part-ii-b252b336) | 1940 | 01 02 04 05 06 08 09 10 12 13 | 6 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Three to Get Ready: A Progress Report from BART](https://www.movingimagearchive.com/sources/three-to-get-ready-a-progress-report-from-bart) | 1967 | 08 13 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Time For Coffee](https://archive.org/details/TimeForCoffe) | n.d. | 02 | 1 | 320x240 | CLEARED-ON-RECORD | http://creativecommons.org/licenses/publicdomain/ |
| [To Market, To Market (Part II)](https://www.movingimagearchive.com/sources/to-market-to-market-part-ii-dd7ae69d) | 1942 | 02 07 08 09 10 11 | 3 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Tornado](https://www.movingimagearchive.com/sources/tornado) | n.d. | 01 03 04 05 06 07 09 11 12 13 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Town and the Telephone, The](https://www.movingimagearchive.com/sources/town-and-the-telephone-the-41340900) | 1950 | 01 02 08 10 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Trees to Tribunes](https://www.movingimagearchive.com/sources/trees-to-tribunes-afe9444f) | 1937 | 02 04 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Triple Goodness](https://www.movingimagearchive.com/sources/triple-goodness-0f54310e) | 1948 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Twenty-Four Hours of Progress (Part I)](https://www.movingimagearchive.com/sources/twentyfo1950-512kb) | 1950 | 01 02 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Twenty-Four Hours of Progress (Part II)](https://www.movingimagearchive.com/sources/twenty-four-hours-of-progress-part-ii-8aae7e31) | 1950 | 04 07 08 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Two Pay Days (Part I)](https://www.movingimagearchive.com/sources/two-pay-days-part-i-cad20f0f) | 1927 | 01 02 04 05 06 07 08 09 10 11 12 13 | 3 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Typesetting: Linotype (Part II)](https://www.movingimagearchive.com/sources/typesetting-linotype-part-ii-6825a0d1) | 1960 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Uncle Jim's Dairy Farm](https://www.movingimagearchive.com/sources/uncle-jim-s-dairy-farm-db556c4c) | 1963 | 01 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Uruguay](https://www.movingimagearchive.com/sources/uruguay-183e9f58) | 1949 | 02 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Using the Bank](https://www.movingimagearchive.com/sources/using-the-bank-eebcca1d) | 1947 | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Valley Town](https://www.movingimagearchive.com/sources/valley-town-9978c98d) | 1940 | 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Visit to Wurlitzer, A (Part I)](https://www.movingimagearchive.com/sources/visit-to-wurlitzer-a-part-i-2b0363ee) | 1950 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [We Drivers (1935 edition)](https://www.movingimagearchive.com/sources/we-drivers-1935-edition-67590a7e) | 1936 | 01 05 06 07 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [We Use Power](https://www.movingimagearchive.com/sources/we-use-power-b101b72c) | 1956 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Welding Operator, The](https://www.movingimagearchive.com/sources/welding-operator-the-25ec4d83) | 1942 | 01 03 05 06 08 09 10 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| Welding Operator, The | 1942 | 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [What Is A Corporation?](https://www.movingimagearchive.com/sources/what-is-a-corporation-6c2494f2) | 1949 | 01 02 05 06 08 09 10 11 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [What Is Money?](https://www.movingimagearchive.com/sources/what-is-money) | 1947 | 01 02 03 04 06 08 11 | 6 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [What Makes a Fine Watch Fine?](https://www.movingimagearchive.com/sources/what-makes-a-fine-watch-fine-add8e772) | 1947 | 02 08 09 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [What's It to You? (Part II)](https://www.movingimagearchive.com/sources/what-s-it-to-you-part-ii-aa2b8710) | 1955 | 04 06 08 10 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Wheels of Progress](https://www.movingimagearchive.com/sources/wheels-of-progress-56d0bfe7) | 1950 | 07 08 11 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [When You Grow Up](https://www.movingimagearchive.com/sources/when-you-grow-up) | 1973 | 11 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Where the Sun Reigns](https://www.movingimagearchive.com/sources/where-the-sun-reigns-0b0df04b) | 1955 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Wonderful World (Part II)](https://archive.org/details/wonderful_world_2) | n.d. | 02 08 | 1 | 320x240 | CLEARED-ON-RECORD | http://creativecommons.org/licenses/publicdomain/ |
| [Wonderful World (Part III)](https://www.movingimagearchive.com/sources/wonderful-world-part-iii-5ab48e4a) | n.d. | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Working Dollars](https://www.movingimagearchive.com/sources/working-dollars) | 1957 | 01 13 | 2 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [World Through Stamps: The Stories Behind Postage Stamps, The](https://www.movingimagearchive.com/sources/world-through-stamps-the-stories-behind-postage-stamps-the-6cf7dc86) | 1957 | 02 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## U.S. Government Films (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Afghanistan](https://www.movingimagearchive.com/sources/afghanistan-a5c61ca5) | 1973 | 08 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Bosque del Apache National Wildlife Refuge](https://www.movingimagearchive.com/sources/bosque-del-apache-national-wildlife-refuge-2c75717f) | 2005 | 02 04 05 07 08 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Caribbean Islands in Peril](https://www.movingimagearchive.com/sources/caribbean-islands-in-peril-41ab3f02) | 2005 | 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Court to Court \(Aug 2002\)](https://www.movingimagearchive.com/sources/court-to-court-aug-2002-d1747427) | 2002 | 01 06 | 2 | 360x240 | CLEARED-ON-RECORD | public_domain |
| [Dusk to Dawn](https://www.movingimagearchive.com/sources/dusk-to-dawn-970b7d57) | 1971 | 08 09 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [FISCAL YEAR 2011 RESEARCH AND DEVELOPMENT BUDGET PROPOSALS AT THE ENVIRONMENTAL PROTECTION AGENCY...](https://www.movingimagearchive.com/sources/fiscal-year-2011-research-and-development-budget-proposals-at-the-environmental--1c324d38) | 2010 | 07 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Inside the Fed](https://www.movingimagearchive.com/sources/inside-the-fed-5b892d7d) | 1994 | 01 02 04 05 07 08 09 10 11 12 13 | 4 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Inside/Outside: The Story of Food and Fitness](https://www.movingimagearchive.com/sources/inside-outside-the-story-of-food-and-fitness-d8406b79) | 1983 | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [LUTHER BURBANK, ca. 1917](https://www.movingimagearchive.com/sources/luther-burbank-ca-1917-60d9d063) | n.d. | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Mary's Money Moment #3](https://www.movingimagearchive.com/sources/mary-s-money-moment-3-0d8c7ccf) | n.d. | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Money Connection](https://www.movingimagearchive.com/sources/money-connection-5c65e8a3) | 1997 | 01 02 04 05 08 12 13 | 9 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [National Archives Building](https://www.movingimagearchive.com/sources/national-archives-building-a3a00fd5) | 1937 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [National Wildlife Refuge System](https://www.movingimagearchive.com/sources/national-wildlife-refuge-system-8405e0d1) | 2005 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Oil Across Arabia](https://www.movingimagearchive.com/sources/oil-across-arabia-eca4afbe) | 1950 | 02 08 11 | 5 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Open and Operating](https://www.movingimagearchive.com/sources/open-and-operating-d1430518) | 2007 | 01 03 04 06 07 08 09 11 12 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Parks as Classrooms](https://www.movingimagearchive.com/sources/parks-as-classrooms-77f853c9) | 1994 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Pocosin Lakes National Wildlife Refuge](https://www.movingimagearchive.com/sources/pocosin-lakes-national-wildlife-refuge-51e93696) | 2005 | 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Schedadxw: (pronounced cha-da-duch)](https://www.movingimagearchive.com/sources/schedadxw-pronounced-cha-da-duch-aa286545) | 1987 | 01 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Small Steps...Giant Strides](https://www.movingimagearchive.com/sources/small-steps-giant-strides-5ecaea55) | 1973 | 01 04 13 | 4 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Space Navigation](https://www.movingimagearchive.com/sources/space-navigation-d73b0c4e) | 1967 | 01 02 08 09 10 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Spanish Empire in the New World](https://www.movingimagearchive.com/sources/spanish-empire-in-the-new-world-3a0274ef) | 1992 | 01 02 03 05 06 07 08 09 11 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [St. John Virgin Islands National park](https://www.movingimagearchive.com/sources/st-john-virgin-islands-national-park-797827f5) | 1990 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [SUBCOMMITTEE ON CONTRACTING AND TECHNOLOGY HEARING ON HELPING SMALL BUSINESS INNOVATORS](https://www.movingimagearchive.com/sources/subcommittee-on-contracting-and-technology-hearing-on-helping-small-business-inn-66715a64) | 2011 | 06 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [The Eagle Has Landed: The Flight of Apollo 11](https://www.movingimagearchive.com/sources/the-eagle-has-landed-the-flight-of-apollo-11-23073bd4) | 1969 | 06 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [The Fed Today](https://www.movingimagearchive.com/sources/the-fed-today-9cd581de) | 2001 | 04 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [The Money Story](https://www.movingimagearchive.com/sources/the-money-story-82014bf3) | 2000 | 01 03 04 05 06 07 08 09 10 11 12 13 | 10 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Where the Bankers Bank](https://www.movingimagearchive.com/sources/where-the-bankers-bank-c6ede672) | 1989 | 01 03 04 05 06 07 08 09 10 11 12 13 | 5 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY](https://www.movingimagearchive.com/sources/years-of-grandeur-alexander-hamilton-u-s-custom-house-new-york-ny-e1214fe3) | 2007 | 01 02 08 11 12 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY](https://www.movingimagearchive.com/sources/years-of-grandeur-alexander-hamilton-u-s-custom-house-new-york-ny-4ba46210) | 2007 | 02 08 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Yukon Flats National Wildlife Refuge](https://www.movingimagearchive.com/sources/yukon-flats-national-wildlife-refuge-f64143e2) | 2005 | 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## Netherlands Institute for Sound & Vision — Open Images

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Brandkastenfabriek De Haas](https://www.movingimagearchive.com/sources/brandkastenfabriek-de-haas) | 1926 | 01 02 04 08 12 13 | 2 | 1920x1080 | CLEARED-ON-RECORD | public_domain |
| [Dordrecht](https://www.movingimagearchive.com/sources/dordrecht) | 1926 | 02 03 04 07 08 09 11 12 13 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Een oud-Brabantsche heerlijkheid](https://www.movingimagearchive.com/sources/een-oud-brabantsche-heerlijkheid) | 1925 | 07 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Herinnering uit het leven van onzen grootsten toneelspeler](https://www.movingimagearchive.com/sources/herinnering-uit-het-leven-van-onzen-grootsten-toneelspeler) | 1919 | 01 02 08 11 13 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Het crematorium Westerveld](https://www.movingimagearchive.com/sources/het-crematorium-westerveld) | 1925 | 01 04 06 07 08 12 13 | 3 | 1438x1080 | CLEARED-ON-RECORD | public_domain |
| [Kinderen naar buiten](https://www.movingimagearchive.com/sources/kinderen-naar-buiten) | 1935 | 07 08 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Onbekende film legerparade](https://www.movingimagearchive.com/sources/onbekende-film-legerparade) | 1920 | 01 02 04 06 07 08 10 11 12 | 1 | 1920x1080 | CLEARED-ON-RECORD | public_domain |
| [Onthulling van de Gijselaarsbank](https://www.movingimagearchive.com/sources/onthulling-van-de-gijselaarsbank) | 1923 | 04 07 08 12 13 | 2 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Reineveld Delft Holland derde deel](https://www.movingimagearchive.com/sources/reineveld-delft-holland-derde-deel) | 1930 | 02 04 05 06 07 08 09 11 12 13 | 1 | 1438x1080 | CLEARED-ON-RECORD | public_domain |
| [Stoomschip 'Rotterdam' in dok](https://www.movingimagearchive.com/sources/stoomschip-rotterdam-in-dok) | 1921 | 08 09 10 | 1 | 1920x1080 | CLEARED-ON-RECORD | public_domain |
| [Uitstapje naar de Kager-plassen](https://www.movingimagearchive.com/sources/uitstapje-naar-de-kager-plassen) | 1922 | 01 08 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Verkade's fabrieken te Zaandam](https://www.movingimagearchive.com/sources/verkade-s-fabrieken-te-zaandam) | 1930 | 01 02 04 06 07 08 10 11 12 13 | 2 | 1440x1080 | CLEARED-ON-RECORD | public_domain |
| [Zaandam](https://www.movingimagearchive.com/sources/zaandam) | 1921 | 13 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |

## Unattributed (no readable source page)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Besler Corporation Promo Film: Steam-Driven Vehicles] | 1932 | 12 | 1 | 320x240 | NEEDS DECISION | – |
| [Kay Stinson, Aviator] | 1917 | 12 | 1 | 320x240 | NEEDS DECISION | – |
| California Picture Book | 1946 | 12 | 1 | 320x240 | NEEDS DECISION | – |
| Cities How They Grow | 1952 | 01 | 1 | 320x240 | NEEDS DECISION | – |
| Fastax-tion | n.d. | 12 | 1 | 320x240 | NEEDS DECISION | – |
| Het crematorium Westerveld (HAGHE-FILM) | 1925 | 07 | 1 | 1438x1080 | NEEDS DECISION | – |
| Lava Fountain 1 | 1955 | 07 | 1 | 320x240 | NEEDS DECISION | – |
| Low-Lying Fog (Wide Screen) | 2007 | 13 | 1 | 426x240 | NEEDS DECISION | – |
| Moonwalk One, ca. 1970 | 1970 | 12 | 1 | 720x480 | NEEDS DECISION | – |
| Photography | 1946 | 12 | 2 | 320x240 | NEEDS DECISION | – |
| Principles of Electricity | 1945 | 01 | 1 | 320x240 | NOT IN RIGHTS PASS | – |
| Watershed Wildfire | 1958 | 07 | 1 | 320x240 | NEEDS DECISION | – |
| What Is Business? | 1948 | 13 | 1 | 320x240 | NEEDS DECISION | – |

## Ephemeral Films (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Destruction: Fun or Dumb?](https://www.movingimagearchive.com/sources/destruction-fun-or-dumb-3277eb79) | n.d. | 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Drive-in Intermission 2](https://www.movingimagearchive.com/sources/drive-in-intermission-2-0f97c265) | n.d. | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Drive-in Intermission 6](https://www.movingimagearchive.com/sources/drive-in-intermission-6-35c5e244) | n.d. | 02 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Drive-in Intermission 9](https://www.movingimagearchive.com/sources/drive-in-intermission-9-b55b3a6a) | n.d. | 02 04 05 07 08 09 10 11 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Great American Chocolate Factory, The](https://www.movingimagearchive.com/sources/great-american-chocolate-factory-the-c2ba49aa) | n.d. | 02 04 09 10 11 13 | 4 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Incredible Edible Egg in Foodservice](https://www.movingimagearchive.com/sources/incredible-edible-egg-in-foodservice-9c579a7c) | n.d. | 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Why Doesn't Cathy Eat Breakfast?](https://www.movingimagearchive.com/sources/why-doesn-t-cathy-eat-breakfast-7ea09834) | 1972 | 01 04 08 | 2 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Wonder of Water](https://www.movingimagearchive.com/sources/wonder-of-water-5083e77c) | 1958 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## Feature Films (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Back-Room Boy](https://www.movingimagearchive.com/sources/back-room-boy-de820009) | 1942 | 06 10 12 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Broadway Limited](https://www.movingimagearchive.com/sources/broadway-limited-954f92ec) | 1941 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Hi Diddle Diddle](https://www.movingimagearchive.com/sources/hi-diddle-diddle-df507914) | 1943 | 03 | 1 | 320x240 (upscaled 2x to a 640x480 plate, GrabCut matte; built by the reel, cache read-only) | CLEARED-ON-RECORD | public_domain |
| [His Royal Highness - Rare Australian Trailer](https://www.movingimagearchive.com/sources/his-royal-highness-rare-australian-trailer-8c3086db) | 1932 | 02 04 08 09 11 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Scrooge](https://www.movingimagearchive.com/sources/scrooge-fd7018a5) | 1935 | 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Something to Sing About](https://www.movingimagearchive.com/sources/something-to-sing-about-9d6b6728) | 1937 | 04 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## Stock Footage (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Creek 1 (Wide Screen)](https://www.movingimagearchive.com/sources/creek-1-wide-screen-d109b472) | 2007 | 04 | 1 | 1280x720 (decoded 640x360) | CLEARED-ON-RECORD | public_domain |
| [Horse And Carriage - Rich Lady Gets Out](https://www.movingimagearchive.com/sources/horse-and-carriage-rich-lady-gets-out-4f82139a) | 1927 | 08 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Old Barn](https://www.movingimagearchive.com/sources/old-barn-28794572) | 2007 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Old Barn](https://www.movingimagearchive.com/sources/old-barn-22f4656e) | 2006 | 01 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Steel Mill](https://www.movingimagearchive.com/sources/steel-mill-c5fb6c30) | 1937 | 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## Home Movies (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [[Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part I)](https://www.movingimagearchive.com/sources/amateur-film-medicus-collection-new-york-world-s-fair-1939-40-reel-3-part-i-3fcc1ebc) | 1939 | 04 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [[Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 4) (Part I)](https://www.movingimagearchive.com/sources/amateur-film-medicus-collection-new-york-world-s-fair-1939-40-reel-4-part-i-f5408078) | 1939 | 01 02 05 10 13 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [[Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I)](https://www.movingimagearchive.com/sources/amateur-film-medicus-collection-new-york-world-s-fair-1939-40-reel-5-part-i-6474d159) | 1939 | 01 07 08 09 10 13 | 3 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Amateur Film - Little Journeys to Niagara](https://www.movingimagearchive.com/sources/amateur-film-little-journeys-to-niagara-cecab2b0) | 1931 | 02 06 08 10 13 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |

## Belmont Community Moving Image Archive (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [An Evening at Bellmont: Belmont's 150th Anniversary Party 05/09/07](https://www.movingimagearchive.com/sources/an-evening-at-bellmont-belmont-s-150th-anniversary-party-05-09-07-f8cf8d98) | 2007 | 01 02 04 08 11 12 13 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Belmont Festival Orchestra Winter Concert](https://www.movingimagearchive.com/sources/belmont-festival-orchestra-winter-concert-fd14ae78) | 2016 | 01 | 1 | 640x360 | CLEARED-ON-RECORD | public_domain |
| [Belmont Historical Society Presents Roger Hagopian](https://www.movingimagearchive.com/sources/belmont-historical-society-presents-roger-hagopian-55d2e672) | 2019 | 04 08 12 13 | 3 | 640x480 | CLEARED-ON-RECORD | public_domain |
| [Belmont Woman's Club Tour 2009](https://www.movingimagearchive.com/sources/belmont-woman-s-club-tour-2009-9e0d88f7) | 2009 | 01 02 04 05 08 09 11 13 | 2 | 640x480 | CLEARED-ON-RECORD | public_domain |

## Library of Congress — explicit public-domain National Film Registry set

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [All My Babies](https://www.movingimagearchive.com/sources/all-my-babies) | 1953 | 01 | 2 | 1920x1080 | CLEARED-ON-RECORD | public_domain |
| [Master Hands](https://www.movingimagearchive.com/sources/master-hands) | n.d. (1936 per shortlist, unverified) | 01 03 04 06 08 09 10 13 | 10 | 1920x1080 see reel/out/clips | CLEARED-ON-RECORD | public_domain |
| Master Hands | 1936 | 07 | 1 | 320x240 | CLEARED-ON-RECORD | public_domain |
| [Modesta](https://www.movingimagearchive.com/sources/modesta) | n.d. | 01 | 1 | 1920x1080 | CLEARED-ON-RECORD | public_domain |

## Silent Films (Internet Archive collection)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Berlin: Symphony of a Great City](https://www.movingimagearchive.com/sources/berlin-symphony-of-a-great-city-9eb528d5) | n.d. | 02 06 08 11 12 | 5 | 320x240 | CLEARED-ON-RECORD | public_domain |
| Berlin: Symphony of a Great City | 1927 | 10 12 | 2 | 320x240 | CLEARED-ON-RECORD | public_domain |

## FedFlix / Public.Resource.Org

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [ALASKAN EARTHQUAKE](https://www.movingimagearchive.com/sources/alaskan-earthquake) | 1966 | 08 10 | 1 | 720x480 | CLEARED-ON-RECORD | public_domain |
| [TROUBLESHOOTING ELECTRIC CIRCUITS](https://www.movingimagearchive.com/sources/troubleshooting-electric-circuits) | 1968 | 13 | 1 | 720x480 | CLEARED-ON-RECORD | public_domain |

## Prelinger Home Movies (Internet Archive)

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [[Amateur film: Parade of Krewe of Rex, New Orleans, February 25, 1941]](https://archive.org/details/Paradeof1941) | 1941 | 02 | 6 | 320x240 | CLEARED-ON-RECORD | http://creativecommons.org/licenses/publicdomain/ |

## NARA ARC mirror / FedFlix

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [THE PHOTOGRAPHER](https://www.movingimagearchive.com/sources/the-photographer) | 1948 | 04 08 10 13 | 2 | 640x480 | CLEARED-ON-RECORD | public_domain |

## Library of Congress

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [Duck and Cover](https://www.movingimagearchive.com/sources/duck-and-cover) | 1951 | 06 | 1 | 1440x1080 | CLEARED-ON-RECORD | public_domain |

## NLM History of Medicine / Internet Archive mirror

| source film | year | films | clips | resolution | rights pass | archive says |
|---|---|---|---|---|---|---|
| [The National Library of Medicine](https://www.movingimagearchive.com/sources/the-national-library-of-medicine) | 1963 | 08 | 1 | 640x480 | CLEARED-ON-RECORD | public_domain |

## Sharper archive.org masters pending

The FINAL-BRIEF asked for the highest-resolution copy of every source. Most movingimagearchive.com clips are 320x240 cuts of films whose archive.org items hold 640x480 (or better) masters. Every attempt to fetch from archive.org download nodes (`dn*.archive.org`) was refused by the session's network proxy (HTTP 403, retried on 2026-12-10), so the makers logged the item and file as `sharper_source_pending` and used the lower-resolution copy. Items below are those logged on clips the finals actually use (from the film ledgers, plus the matching library records). The library logs more (345 records in `library/library.json`); title matches made automatically should be confirmed before fetching.

110 archive.org items, covering 175 of the 377 clips.

| archive.org item | file | master res | source title | films | clips | match |
|---|---|---|---|---|---|---|
| [0081TreesToTribunes](https://archive.org/details/0081TreesToTribunes) | 0081_Trees_to_Tribunes.m4v | 640x480 | Trees to Tribunes | 02 04 13 | 1 | automatic |
| [0096_City_Water_Supply_E00146_08_48_23_00](https://archive.org/details/0096_City_Water_Supply_E00146_08_48_23_00) | 0096_City_Water_Supply_E00146_08_48_23_00.m4v | 640x480 | City Water Supply | 01 | 1 | automatic |
| [0103_Rochester_A_City_of_Quality_M05344_15_00_42_00](https://archive.org/details/0103_Rochester_A_City_of_Quality_M05344_15_00_42_00) | 0103_Rochester_A_City_of_Quality_M05344_15_00_42_00.m4v | 640x480 | Rochester: A City of Quality (Part II) | 02 04 07 08 09 11 | 1 | automatic |
| [0105_Overs_and_Outs_17_00_55_12](https://archive.org/details/0105_Overs_and_Outs_17_00_55_12) | 0105_Overs_and_Outs_17_00_55_12.m4v | 640x480 | Overs and Outs | 04 06 | 1 | automatic |
| [0186_According_to_Plan_The_Story_of_Modern_Sidewalls_for_the_Homes_o_05_39_47_10](https://archive.org/details/0186_According_to_Plan_The_Story_of_Modern_Sidewalls_for_the_Homes_o_05_39_47_10) | 0186_According_to_Plan_The_Story_of_Modern_Sidewalls_for_the_Homes_o_05_39_47_10.m4v | 640x480 | According to Plan: The Story of Modern Sidewalls for the Homes of America | 01 10 11 12 | 2 | automatic |
| [0194_Two_Pay_Days_13_27_12_00](https://archive.org/details/0194_Two_Pay_Days_13_27_12_00) | 0194_Two_Pay_Days_13_27_12_00.m4v | 640x480 | Two Pay Days (Part I) | 01 02 04 05 06 07 08 09 10 11 12 13 | 3 | automatic |
| [0195_Adelante_Cubanos_14_17_57_00](https://archive.org/details/0195_Adelante_Cubanos_14_17_57_00) | 0195_Adelante_Cubanos_14_17_57_00.m4v | 640x480 | Adelante Cubanos (Part I) | 02 07 08 09 12 | 1 | automatic |
| [0200_Care_of_the_Skin_E00107_19_00_45_23](https://archive.org/details/0200_Care_of_the_Skin_E00107_19_00_45_23) | 0200_Care_of_the_Skin_E00107_19_00_45_23.m4v | 640x480 | Care of the Skin | 03 07 10 12 13 | 2 | automatic |
| [0222_This_Is_My_Railroad_17_00_40_00](https://archive.org/details/0222_This_Is_My_Railroad_17_00_40_00) | 0222_This_Is_My_Railroad_17_00_40_00.m4v | 640x480 | This Is My Railroad (Part I); This Is My Railroad (Part II) | 01 02 04 05 06 07 08 09 10 12 13 | 8 | by hand |
| [0230_To_Market_To_Market_01_39_56_00-0038](https://archive.org/details/0230_To_Market_To_Market_01_39_56_00-0038) | 0230_To_Market_To_Market_01_39_56_00-0038.m4v | 640x480 | To Market, To Market (Part II) | 02 07 08 09 10 11 | 2 | automatic |
| [0252_Foundation_Foods_E00321_23_27_36_00](https://archive.org/details/0252_Foundation_Foods_E00321_23_27_36_00) | 0252_Foundation_Foods_E00321_23_27_36_00.m4v | 640x480 | Foundation Foods | 01 04 06 08 10 | 1 | automatic |
| [0318_World_Through_Stamps_The_Stories_Behind_Postage_Stamps_The_19_26_24_00](https://archive.org/details/0318_World_Through_Stamps_The_Stories_Behind_Postage_Stamps_The_19_26_24_00) | 0318_World_Through_Stamps_The_Stories_Behind_Postage_Stamps_The_19_26_24_00.m4v | 640x480 | World Through Stamps: The Stories Behind Postage Stamps, The | 02 | 1 | automatic |
| [0355_Miss_Clark_Introduces_Panorama_09_50_05_20](https://archive.org/details/0355_Miss_Clark_Introduces_Panorama_09_50_05_20) | 0355_Miss_Clark_Introduces_Panorama_09_50_05_20.m4v | 648x486 | Miss Clark Introduces Panorama | 01 04 08 | 1 | automatic |
| [0429_Alchemist_in_Hollywood_The_00_00_52_00](https://archive.org/details/0429_Alchemist_in_Hollywood_The_00_00_52_00) | 0429_Alchemist_in_Hollywood_The_00_00_52_00.m4v | 640x480 | Alchemist In Hollywood, The (Part II) | 01 08 09 12 13 | 1 | automatic |
| [0534_Story_of_a_City_New_York_The_E01377_23_36_33_18](https://archive.org/details/0534_Story_of_a_City_New_York_The_E01377_23_36_33_18) | 0534_Story_of_a_City_New_York_The_E01377_23_36_33_18.m4v | 640x480 | Story of a City: New York | 01 04 | 1 | automatic |
| [0548_American_Engineer](https://archive.org/details/0548_American_Engineer) | 0548_American_Engineer_13_01_05_03_3mb.mp4 | 640x480 | American Engineer (Part IV) | 01 | 1 | automatic |
| [0555_Master_Hands_18_27_28_00](https://archive.org/details/0555_Master_Hands_18_27_28_00) | 0555_Master_Hands_18_27_28_00.m4v | 640x480 | Master Hands (Part IV) | 01 06 08 09 11 13 | 1 | automatic |
| [0611_Invitation_to_a_Nation_07_50_15_00](https://archive.org/details/0611_Invitation_to_a_Nation_07_50_15_00) | 0611_Invitation_to_a_Nation_07_50_15_00.m4v | 648x486 | Invitation to a Nation | 02 08 13 | 1 | automatic |
| [0623_1936_Pittsburgh_Flood_21_27_32_00](https://archive.org/details/0623_1936_Pittsburgh_Flood_21_27_32_00) | 0623_1936_Pittsburgh_Flood_21_27_32_00_3mb.mp4 | 640x480 | 1936 Pittsburgh Flood (Part II) | 03 13 | 1 | automatic |
| [0844_Flying_Businessman_10_01_00_18](https://archive.org/details/0844_Flying_Businessman_10_01_00_18) | 0844_Flying_Businessman_10_01_00_18.m4v | 640x480 | Flying Businessman | 01 02 08 | 1 | automatic |
| [0965_Golden_Gate_City_San_Francisco_01_41_34_18](https://archive.org/details/0965_Golden_Gate_City_San_Francisco_01_41_34_18) | 0965_Golden_Gate_City_San_Francisco_01_41_34_18.m4v | 640x480 | Golden Gate City | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 5 | by hand |
| [19454looktolockheedforleadershipvwr](https://archive.org/details/19454looktolockheedforleadershipvwr) | 19454 Look To Lockheed For Leadership_vwr.mov | 960x540 | Look to Lockheed for Leadership (Part I) | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 1 | automatic |
| [1956_We_Drivers_1935_edition_M00130_01_31_48_20](https://archive.org/details/1956_We_Drivers_1935_edition_M00130_01_31_48_20) | 1956_We_Drivers_1935_edition_M00130_01_31_48_20.m4v | 640x480 | We Drivers (1935 edition) | 01 05 06 07 09 10 11 12 13 | 1 | by hand |
| [200507_What_is_a_Corporation](https://archive.org/details/200507_What_is_a_Corporation) | What_is_a_Corporation_master.intros.mov | 2048x1536 | What Is A Corporation? | 01 02 05 06 08 09 10 11 12 13 | 2 | by hand |
| [2f63727970746f2f636173740a2e2f](https://archive.org/details/2f63727970746f2f636173740a2e2f) | title_t01.mp4 | 640x480 | Wheels of Progress | 07 08 11 | 1 | automatic |
| [45684AlaskasSilverMillions](https://archive.org/details/45684AlaskasSilverMillions) | 45684+Alaskas+Silver+Millions.mov | 950x540 | Alaska's Silver Millions (Part II) | 02 08 09 10 11 12 13 | 1 | automatic |
| [AJacks_Automotive_Service_Ribbon_Cutting_10-13-12](https://archive.org/details/AJacks_Automotive_Service_Ribbon_Cutting_10-13-12) | AJacks_Automotive_Service_Ribbon_Cutting_10-13-12.mp4 | 640x480 | Automotive Service | 12 | 1 | automatic |
| [Alchemis1940](https://archive.org/details/Alchemis1940) | Alchemis1940.mpeg | 640x480 | Alchemist In Hollywood, The (Part I) | 01 08 12 13 | 1 | automatic |
| [arredondo-10-20-23-what-does-progress-look-like-while-progressing-along-the-way](https://archive.org/details/arredondo-10-20-23-what-does-progress-look-like-while-progressing-along-the-way) | 10-20-23-What does progress look like while progressing along the Way？ (1_1, 10⧸2023).mp4 | 854x480 | Along the Way | 13 | 1 | automatic |
| [AutoLite1940](https://archive.org/details/AutoLite1940) | AutoLite1940.mpeg | 640x480 | Auto-Lite on Parade | 01 02 04 05 06 07 08 09 10 11 12 | 1 | by hand |
| [back_room_boy_ipod](https://archive.org/details/back_room_boy_ipod) | back_room_boy.mp4 | 640x480 | Back-Room Boy | 06 10 12 | 1 | automatic |
| [basic_typing_1](https://archive.org/details/basic_typing_1) | basic_typing_1.mpeg | 640x480 | Basic Typing, Part I: Methods (Part I) | 06 | 1 | automatic |
| [basic_typing_2](https://archive.org/details/basic_typing_2) | basic_typing_2.mpeg | 640x480 | Basic Typing, Part I: Methods (Part I); Basic Typing, Part I: Methods (Part II) | 01 04 06 12 13 | 2 | automatic |
| [BigTrain1950](https://archive.org/details/BigTrain1950) | BigTrain1950.mpeg | 640x480 | Big Train, The (Part II) | 01 02 04 05 06 08 09 10 | 1 | automatic |
| [Careofth1951](https://archive.org/details/Careofth1951) | Careofth1951.mpeg | 640x480 | Care of the Hair and Nails | 06 13 | 1 | automatic |
| [ccoro_000136](https://archive.org/details/ccoro_000136) | ccoro_000136_access.HD.mov | 720x540 | Boulder Dam | 01 03 04 05 09 10 12 | 1 | automatic |
| [CEP191](https://archive.org/details/CEP191) | CEP191.mpg | 640x480 | Horse And Carriage - Rich Lady Gets Out | 08 | 1 | automatic |
| [Chevrole1954](https://archive.org/details/Chevrole1954) | Chevrole1954.mpeg | 640x480 | [Chevrolet Sales Convention Musical] | 02 08 09 10 11 13 | 2 | automatic |
| [colvnv-The_Photographer_Who_Documented_and_Preserved_Black_Las_Vegas_History-KwV29y15fJ0](https://archive.org/details/colvnv-The_Photographer_Who_Documented_and_Preserved_Black_Las_Vegas_History-KwV29y15fJ0) | The_Photographer_Who_Documented_and_Preserved_Black_Las_Vegas_History-KwV29y15fJ0.mp4 | 270x480 | THE PHOTOGRAPHER | 04 08 13 | 1 | automatic |
| [communications_primer](https://archive.org/details/communications_primer) | communications_primer.mpeg | 640x480 | Communications Primer, A | 01 02 04 07 08 11 12 13 | 1 | by hand |
| [copper_mining_and_smelting](https://archive.org/details/copper_mining_and_smelting) | copper_mining_and_smelting.mpeg | 640x480 | Copper Mining and Smelting | 08 13 | 2 | automatic |
| [CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia](https://archive.org/details/CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia) | CSPAN3_20140914_200000_1950_Documentary_Oil_Across_Arabia.mpg | 640x480 | Oil Across Arabia | 08 | 1 | automatic |
| [CSPAN3_20161203_130000_American_Frontier](https://archive.org/details/CSPAN3_20161203_130000_American_Frontier) | CSPAN3_20161203_130000_American_Frontier.mpg | 640x480 | American Frontier (Part I) | 01 04 07 08 10 11 12 13 | 1 | automatic |
| [CSPAN3_20260829_091900_Reel_America_This_is_Coffee_-_1961](https://archive.org/details/CSPAN3_20260829_091900_Reel_America_This_is_Coffee_-_1961) | CSPAN3_20260829_091900_Reel_America_This_is_Coffee_-_1961.mpg | 640x480 | This is Coffee | 02 13 | 1 | automatic |
| [DatelineLong](https://archive.org/details/DatelineLong) | DatelineLong.mpeg | 640x480 | Dateline: Long Island (Pt 1) | 01 | 1 | automatic |
| [factvwi-Fitchburg_WI_Police_and_Fire_Commission_5-19-21](https://archive.org/details/factvwi-Fitchburg_WI_Police_and_Fire_Commission_5-19-21) | Fitchburg_WI_Police_and_Fire_Commission_5-19-21.HD.mov | 1280x720 | Fire | 01 03 07 08 09 12 | 1 | automatic |
| [fashion_favorites_2](https://archive.org/details/fashion_favorites_2) | fashion_favorites_2.mpeg | 640x480 | Fashion's Favorite (Part II) | 01 02 04 | 1 | automatic |
| [FireandP1947](https://archive.org/details/FireandP1947) | FireandP1947.mpeg | 640x480 | Fire and Police Service | 01 02 04 06 08 09 10 13 | 1 | automatic |
| [Frigidai1957](https://archive.org/details/Frigidai1957) | Frigidai1957.mpeg | 640x480 | Frigidaire Finale 1957 | 02 08 10 11 | 1 | automatic |
| [FromTree1931](https://archive.org/details/FromTree1931) | FromTree1931.mpeg | 640x480 | From Trees to Tribunes (Part III) | 01 02 04 05 06 08 09 10 12 13 | 1 | automatic |
| [FundoinC1949](https://archive.org/details/FundoinC1949) | FundoinC1949.mpeg | 640x480 | Fundo in Chile | 01 02 06 08 09 12 13 | 2 | automatic |
| [funny_or_die_video_35512e1a57](https://archive.org/details/funny_or_die_video_35512e1a57) | funny_or_die_video_35512e1a57.mp4 | 320x240 | Why Doesn't Cathy Eat Breakfast? | 01 08 | 1 | automatic |
| [getting_acquainted_with_engineering_2](https://archive.org/details/getting_acquainted_with_engineering_2) | getting_acquainted_with_engineering_2.mpeg | 640x480 | Getting Acquainted With Engineering (Part I) | 01 | 1 | automatic |
| [gov.archives.arc.1162395](https://archive.org/details/gov.archives.arc.1162395) | gov.archives.arc.1162395.mpeg | 640x480 | Small Steps...Giant Strides | 01 04 13 | 4 | automatic |
| [gov.archives.arc.13483](https://archive.org/details/gov.archives.arc.13483) | gov.archives.arc.13483.mpeg | 640x480 | Schedadxw: (pronounced cha-da-duch) | 01 13 | 1 | automatic |
| [gov.frb.chicago.mary.03](https://archive.org/details/gov.frb.chicago.mary.03) | gov.frb.chicago.mary.03.mpeg | 640x480 | Mary's Money Moment #3 | 08 | 1 | automatic |
| [gov.frb.fr62.04](https://archive.org/details/gov.frb.fr62.04) | gov.frb.fr62.04.mpeg | 640x480 | Inside the Fed | 01 02 04 05 07 08 09 10 11 12 13 | 4 | by hand |
| [gov.frb.stlouis.fr-36-f](https://archive.org/details/gov.frb.stlouis.fr-36-f) | gov.frb.stlouis.fr-36-f.mpeg | 640x480 | Where the Bankers Bank | 01 03 04 05 06 07 08 09 10 11 12 13 | 5 | by hand |
| [gov.fws.aws.1.9](https://archive.org/details/gov.fws.aws.1.9) | gov.fws.aws.1.9.mpeg | 640x480 | Pocosin Lakes National Wildlife Refuge | 08 13 | 1 | automatic |
| [gov.fws.aws.2.8](https://archive.org/details/gov.fws.aws.2.8) | gov.fws.aws.2.8.mpeg | 640x480 | Bosque del Apache National Wildlife Refuge | 02 04 05 07 08 09 10 11 12 13 | 1 | automatic |
| [gov.gsa.historic.newyork.2](https://archive.org/details/gov.gsa.historic.newyork.2) | gov.gsa.historic.newyork.2.mpeg | 640x480 | Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY | 01 02 08 11 12 13 | 3 | by hand |
| [gov.ntis.ava18223vnb1](https://archive.org/details/gov.ntis.ava18223vnb1) | gov.ntis.ava18223vnb1.mpeg | 640x480 | St. John Virgin Islands National park | 08 | 1 | automatic |
| [gov.ntis.ava19447vnb1](https://archive.org/details/gov.ntis.ava19447vnb1) | ava19447vnb1.mpeg | 640x480 | Parks as Classrooms | 01 | 1 | automatic |
| [gov.ntis.ava19470vnb1](https://archive.org/details/gov.ntis.ava19470vnb1) | ava19470vnb1.mpeg | 640x480 | Spanish Empire in the New World | 01 02 03 05 06 07 08 09 11 13 | 1 | by hand |
| [GreatAmericanChocolateFactory](https://archive.org/details/GreatAmericanChocolateFactory) | GreatAmericanChocolateFactory.m4v | 640x480 | Great American Chocolate Factory, The | 02 04 09 10 11 13 | 4 | automatic |
| [HisRoyalHighness-RareAustralianTrailer](https://archive.org/details/HisRoyalHighness-RareAustralianTrailer) | HrhTrailer.mpg | 768x576 | His Royal Highness - Rare Australian Trailer | 02 04 08 09 11 | 1 | automatic |
| [house.hbs.dvds.q_a4369167c-80.a](https://archive.org/details/house.hbs.dvds.q_a4369167c-80.a) | hrs10RES1324_060316.mpeg | 640x480 | National Wildlife Refuge System | 08 | 1 | automatic |
| [HowtoBeW1949](https://archive.org/details/HowtoBeW1949) | HowtoBeW1949.mpeg | 640x480 | How to Be Well Groomed | 10 | 1 | automatic |
| [ItTakesE1951](https://archive.org/details/ItTakesE1951) | 17729.MPG | 640x480 | It Takes Everybody to Build This Land | 01 04 | 1 | automatic |
| [kentucky_pioneers](https://archive.org/details/kentucky_pioneers) | kentucky_pioneers.mpeg | 640x480 | Kentucky Pioneers | 01 08 13 | 1 | automatic |
| [Learning1959](https://archive.org/details/Learning1959) | Learning1959.mpeg | 640x480 | Learning to Set Type | 02 | 1 | automatic |
| [letter_from_an_airline_pilot_1](https://archive.org/details/letter_from_an_airline_pilot_1) | letter_from_an_airline_pilot_1.mpeg | 640x480 | Letter From an Airline Pilot (Part I) | 01 03 05 06 07 08 11 12 13 | 1 | automatic |
| [LifeInsu1948](https://archive.org/details/LifeInsu1948) | LifeInsu1948.mpeg | 640x480 | Life Insurance Occupations | 01 02 04 06 08 10 | 5 | automatic |
| [LookingAhead](https://archive.org/details/LookingAhead) | LookingAhead.mpeg | 640x480 | Looking Ahead Through Plexiglas A | 01 02 08 12 | 1 | automatic |
| [Mainline1957](https://archive.org/details/Mainline1957) | Mainline1957.mpeg | 640x480 | Mainline U.S.A. | 04 | 1 | automatic |
| [Medicusc1939_11](https://archive.org/details/Medicusc1939_11) | Medicusc1939_11.mpeg | 640x480 | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 4) (Part I) | 01 02 05 10 13 | 2 | automatic |
| [Medicusc1939_5](https://archive.org/details/Medicusc1939_5) | Medicusc1939_5.mpeg | 640x480 | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I) | 01 07 08 09 13 | 2 | automatic |
| [Medicusc1939_8](https://archive.org/details/Medicusc1939_8) | Medicusc1939_8.mpeg | 640x480 | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part I) | 04 13 | 1 | automatic |
| [Operator1949_4](https://archive.org/details/Operator1949_4) | Operator1949_4.mpeg | 640x480 | Operator Toll Dialing: Teamwork | 05 | 2 | automatic |
| [Pennsylv1953](https://archive.org/details/Pennsylv1953) | Pennsylv1953.mpeg | 640x480 | Pennsylvania Fish Commission | 08 | 1 | automatic |
| [reasons_why_1](https://archive.org/details/reasons_why_1) | reasons_why_1.mpeg | 640x480 | Reasons Why, The (Part I) | 02 04 08 11 | 1 | automatic |
| [RenoFloo1927](https://archive.org/details/RenoFloo1927) | RenoFloo1927.mpeg | 640x480 | [Reno Flood] | 09 10 13 | 1 | automatic |
| [SafetyHarmHidesAtHome.cc](https://archive.org/details/SafetyHarmHidesAtHome.cc) | SafetyHarmHidesAtHome.cc.m4v | 640x480 | Safety: Harm Hides at Home | 01 03 05 06 07 08 09 13 | 1 | automatic |
| [ShockTro1938](https://archive.org/details/ShockTro1938) | ShockTro1938.mpeg | 640x480 | Shock Troops of Disaster: The Story of the New England Hurricane | 01 09 10 13 | 2 | automatic |
| [ShowEmth1954_2](https://archive.org/details/ShowEmth1954_2) | ShowEmth1954_2.mpeg | 640x480 | Show 'Em the Road (Part II) | 02 | 1 | automatic |
| [SixthCha1949](https://archive.org/details/SixthCha1949) | SixthCha1949.mpeg | 640x480 | Sixth Chair, The | 02 04 06 08 10 12 | 1 | by hand |
| [snafuinfinitybelmont-womans-club-tour-2009](https://archive.org/details/snafuinfinitybelmont-womans-club-tour-2009) | belmont-womans-club-tour-2009.mp4 | 640x480 | Belmont Woman's Club Tour 2009 | 13 | 1 | automatic |
| [snafuinfinityBHSociety_HoodRubber_040519_2-CL10](https://archive.org/details/snafuinfinityBHSociety_HoodRubber_040519_2-CL10) | BHSociety_HoodRubber_040519_2-CL10.mpg | 640x480 | Belmont Historical Society Presents Roger Hagopian | 04 08 12 13 | 3 | automatic |
| [Somethin1958](https://archive.org/details/Somethin1958) | Somethin1958.mpeg | 640x480 | Something New From Something Old | 01 02 04 06 07 08 11 13 | 2 | automatic |
| [something-to-sing-about-1937-james-cagney-evelyn-daw-musical-comedy](https://archive.org/details/something-to-sing-about-1937-james-cagney-evelyn-daw-musical-comedy) | Something to Sing About (1937) James Cagney, Evelyn Daw ｜ Musical Comedy ｜ Full Movie ｜ subtitles.mp4 | 1280x720 | Something to Sing About | 04 | 1 | automatic |
| [Speeding1950](https://archive.org/details/Speeding1950) | Speeding1950.mpeg | 640x480 | Speeding Speech | 01 05 08 13 | 2 | automatic |
| [SpringCo1952](https://archive.org/details/SpringCo1952) | SpringCo1952.mpeg | 640x480 | Spring Comes to a Pond | 08 13 | 1 | automatic |
| [story-of-television-1956](https://archive.org/details/story-of-television-1956) | Story Of Television - 1956.ia.mp4 | 500x280 | Story of Television | 01 02 04 06 07 08 09 10 | 2 | automatic |
| [StoryofT1956](https://archive.org/details/StoryofT1956) | StoryofT1956.mpeg | 640x480 | Story of Television, The | 05 08 10 | 2 | automatic |
| [Telephon1946](https://archive.org/details/Telephon1946) | Telephon1946.mpeg | 640x480 | Telephone and Telegraph | 01 | 1 | automatic |
| [themoneystory_202308](https://archive.org/details/themoneystory_202308) | themoneystory.m4v | 654x486 | The Money Story | 01 03 04 05 06 07 08 09 10 11 12 13 | 10 | by hand |
| [tocvaz-Chino_Valley_Town_Council_-_Study_Session_-_February_22nd_2022](https://archive.org/details/tocvaz-Chino_Valley_Town_Council_-_Study_Session_-_February_22nd_2022) | Chino_Valley_Town_Council_-_Study_Session_-_February_22nd_2022.HD.mov | 1920x1080 | Valley Town | 13 | 1 | automatic |
| [Townandt1950](https://archive.org/details/Townandt1950) | Townandt1950.mpeg | 640x480 | Town and the Telephone, The | 01 02 08 10 | 1 | automatic |
| [TwentyFo1950](https://archive.org/details/TwentyFo1950) | TwentyFo1950.mpeg | 640x480 | Twenty-Four Hours of Progress (Part I); Twenty-Four Hours of Progress (Part II) | 01 02 04 07 08 13 | 3 | automatic |
| [Usingthe1947](https://archive.org/details/Usingthe1947) | Usingthe1947.mpeg | 640x480 | Using the Bank | 01 02 03 04 05 06 07 08 09 10 11 12 13 | 2 | automatic |
| [WeldingO1942](https://archive.org/details/WeldingO1942) | WeldingO1942.mpeg | 640x480 | Welding Operator, The | 01 03 05 06 08 09 10 12 13 | 1 | automatic |
| [WhatMake1947](https://archive.org/details/WhatMake1947) | WhatMake1947.mpeg | 640x480 | What Makes a Fine Watch Fine? | 02 08 09 13 | 2 | automatic |
| [WhatsItt1955](https://archive.org/details/WhatsItt1955) | WhatsItt1955.mpeg | 640x480 | What's It to You? (Part II) | 04 06 08 10 | 1 | automatic |
| [Wherethe1955](https://archive.org/details/Wherethe1955) | Wherethe1955.mpeg | 640x480 | Where the Sun Reigns | 08 | 1 | by hand |
| [WorkingD1957](https://archive.org/details/WorkingD1957) | WorkingD1957.mpeg | 640x480 | Working Dollars | 01 13 | 2 | by hand |
| [youtube-6Y7ErmZpQZE](https://archive.org/details/youtube-6Y7ErmZpQZE) | 6Y7ErmZpQZE.mp4 | 1280x720 | Long Distance | 01 05 06 08 13 | 2 | automatic |
| [youtube-7wm1mSy8TSM](https://archive.org/details/youtube-7wm1mSy8TSM) | 7wm1mSy8TSM.mp4 | 854x480 | What Is Money? | 03 | 1 | automatic |
| [youtube-iy63PEgmm8w](https://archive.org/details/youtube-iy63PEgmm8w) | iy63PEgmm8w.mp4 | 854x480 | Steel Mill | 13 | 1 | automatic |
| [youtube-KWLMNn6RXb8](https://archive.org/details/youtube-KWLMNn6RXb8) | KWLMNn6RXb8.mp4 | 640x480 | Caribbean Islands in Peril | 08 13 | 1 | automatic |
| [youtube-uhAnA0R23dk](https://archive.org/details/youtube-uhAnA0R23dk) | uhAnA0R23dk.mp4 | 854x480 | Afghanistan | 08 | 1 | automatic |

## Removed during repair

Shots that were in a cut and were taken out for content reasons are documented in the films' notes, not all in the ledgers:

* **02 Warren Buffett (1):** six 1941 Krewe of Rex parade windows (`260b7ebc`, `c64af8dd`, `a2b68f44`, `cffe70f3`, `d6f222be`, `1c9b670c`) were cut from the reel because floats and riders showed masked or dark-faced figures that could read as racist caricature. See [02-warren-buffett-1/reel/REEL.md](../02-warren-buffett-1/reel/REEL.md), "Content fix". The final film's remaining Rex windows were checked frame by frame (602 frames).
* **03 The Oracle's Annual Report:** the *Mental Hospital* (1953) patient's hands (`4ffceaf3`) were replaced by a non-patient resting hand from *Hi Diddle Diddle* (`0f4dd907`). See [03-annual-report/reel/REEL.md](../03-annual-report/reel/REEL.md), "Revision 3".
* **Library-wide:** whole sources dropped for content: *De Joodsche invalide* (1939), *Out West* (1918), the Wathen World's Fair "Jungleland" footage, and others listed in [library/LIBRARY.md](../library/LIBRARY.md).
* **06-buck-stops-nowhere** ledger `removed_in_repair`: `8287cff3` Communications Primer, A
* **06-buck-stops-nowhere** ledger `removed_in_repair`: `e9eae2e7` THE PHOTOGRAPHER
* **06-buck-stops-nowhere** ledger `removed_in_repair`: `96beebf8` Drive-in Intermission 9

