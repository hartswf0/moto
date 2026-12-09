# Archive ledger: candidates, not clearances

Every item below was found through the archive.org and loc.gov search APIs on 2026-12-09.

* **Prelinger items.** Listed only where archive.org's own metadata carries `licenseurl = creativecommons.org/licenses/publicdomain`.
* **LoC items.** Farm Security Administration / Office of War Information photographs: US-government work. The LoC states there are no known restrictions on publication for this collection.

**Status of every row: candidate.** Before a frame of an item is used, record a rights check in that film's `source-ledger.json`: who verified it, how, and on what date. Metadata is a lead, not a clearance.

**Not fetched.** This session's network policy blocks archive.org's download servers (`*.archive.org` data nodes), so no footage has been downloaded or inspected. Shot selection inside each item is still to be done by viewing.

| film | id | title | year | source | use |
|---|---|---|---|---|---|
| 01 | LoC 2017762791 | Freight car and grain elevators. Omaha, Nebraska | 1938 | loc.gov/item/2017762791 | stratum plate, engraved |
| 01 | LoC 2017762716 | Grain elevators along railroad tracks. Omaha, Nebraska | 1938 | loc.gov/item/2017762716 | stratum plate |
| 01 | LoC 2017762787 | Grain elevators and houses. Omaha, Nebraska | 1938 | loc.gov/item/2017762787 | "just the little house" plate (an anonymous 1938 house, not the 1958 one) |
| 01, 11 | American1955 | American Harvest (Part I) | 1955 | archive.org/details/American1955 | grain motion |
| 01 | MidwestH1952 | Midwest Holiday (Part I) | 1952 | archive.org/details/MidwestH1952 | Midwest plates |
| 02 | WorkingD1957 | Working Dollars | 1957 | archive.org/details/WorkingD1957 | ticker streamers, cut to paper |
| 02 | big_board | The Big Board | n.d. | archive.org/details/big_board | exchange floor, cut to paper |
| 03 | LaborOfThyHa | Labor of Thy Hands | 1950 | archive.org/details/LaborOfThyHa | right-panel worker hands (replacing the drawn hands) |
| 03 | CurtissW1944 | Curtiss-Wright Shorts (7 Subjects) | 1944 | archive.org/details/CurtissW1944 | press/factory hands |
| 03 | LooktoLo1940_2 | Look to Lockheed for Leadership (Part II) | 1940 | archive.org/details/LooktoLo1940_2 | night-shift factory |
| 05 | communications_primer | A Communications Primer | 1953 | archive.org/details/communications_primer | relay inserts. **Flag:** an Eames Office film; confirm the PD status independently before use |
| 05 | Nationat1951 | The Nation at Your Fingertips | 1951 | archive.org/details/Nationat1951 | telephone switching relays |
| 06 | basic_typing_2 | Basic Typing, Part I: Methods (Part II) | 1944 | archive.org/details/basic_typing_2 | grey office back wall |
| 06 | Powersof1947 | Powers of Congress | 1947 | archive.org/details/Powersof1947 | stamps, filing |
| 07 | YourSoci1940 | Your Social Security | 1940 | archive.org/details/YourSoci1940 | burning "evidence" plates |
| 07 | HopeIsin1950 | Hope Is in Your Hand | 1960 (sic: the metadata says 1950/1960) | archive.org/details/HopeIsin1950 | burning plates |
| 09 | Medicusc1939_6 | Medicus collection: New York World's Fair 1939–40 (Reel 6, Pt I) | 1939 | archive.org/details/Medicusc1939_6 | refracted in the shards |
| 10 | GreatRai1942 | A Great Railroad at Work (Part I) | 1942 | archive.org/details/GreatRai1942 | the railroad floor of the maquette |
| 10 | TwentyFo1950 | Twenty-Four Hours of Progress (Part I) | 1950 | archive.org/details/TwentyFo1950 | subsidiary rooms |
| 11 | AnotherCupOf | Another Cup of Coffee | 1948 | archive.org/details/AnotherCupOf | diner plate, breakfast |
| 12 | NewsMaga1957 | News Magazine of the Screen (1957) | 1957 | archive.org/details/NewsMaga1957 | flashbulb/press-pack strobe frames only; no subject identified as Buffett |
| 12 | news_parade_of_1945 | News Parade of 1945 | 1945 | archive.org/details/news_parade_of_1945 | press strobe |
| 13 | sIvanBes1938_9 | Ivan Besse collection: Britton, South Dakota 1938–39 (Part IX) | 1938 | archive.org/details/sIvanBes1938_9 | natural-light prairie |
| 13 | HenryBro1942 | Henry Browne, Farmer | 1942 | archive.org/details/HenryBro1942 | dawn work routine (treat with the film's own dignity, not as ironic material) |

## Deliberately absent

* **Footage or photographs of Warren Buffett, Berkshire annual meetings, CNBC or other broadcast material, and press photos of the Farnam Street house.** None of it is cleared. Using it is a fair-use commentary decision for the producer and counsel, not something a swarm may assume.
* **Any synthetic "archival" footage of a real person.** See BIBLE rule 2.

Raw search output: run `src/` queries again, or see the session notes. Queries used the archive.org `advancedsearch` API with `collection:prelinger AND licenseurl:*publicdomain*`.
