# Observation and credit record

All observing times are UTC. The 2015 dates give when Subaru took the exposures, and the 2024–2026 dates give when reports and claims appeared.

| March 2015 | Evidence | Role in the fits |
|---|---|---|
| 16 | [Eight usable Subaru exposures](photometry/frames.csv) over 152 minutes | Seven centroids in the primary fit. The fit for visit 23188 reached the edge of its search box. |
| 18 | H376397, four positions, plus extra visits 23754 and 23854 | Four MPC positions in the primary fit. The two extra centroids enter only the 19-position fit. |
| 20 | H414940, two positions | Two MPC positions in the primary fit. Extra visits 24444 and 24450 add no secure position. |
| 22 | One source in HSC visit 25046 | Tentative. Excluded from every fit. |
| 24 | Weak signal in Canada–France–Hawaii Telescope MegaCam images | Excluded. Background subtraction and empty detector rows affect the result. |
| 25 | H414949, two positions, plus extra visits 25950 and 25974 | Two MPC positions in the primary fit. The two extra centroids enter only the 19-position fit. |
| 29 | Poor detector coverage and flags | Excluded. No reliable moving sequence. |

## Contributions

- **2015:** Subaru Telescope observed this field with Hyper Suprime-Cam.
- **24 November 2024 and 31 January 2025:** the MPC received the COIAS submissions now carrying the three tracklet identifiers ([records](orbit/original.json)). Each identifier labels one night's tracklet and does not link the three.
- **14 December 2026:** I released v1.0.0, which proposed the linkage and the 16 March recovery. OpenAI Codex assisted with software, archive searches, analysis and writing.
- **14 December 2026, later the same day:** I compared prograde and retrograde solutions, measured diurnal parallax, added four extra positions and revisited 20, 22 and 29 March. These tests add no confirmed night.

I have not submitted the new positions to the MPC. The GitHub releases date this proposal, and the question of discovery credit remains open.

## What would change the conclusion

- An earlier report linking these tracklets would settle priority.
- A known orbit that reproduces the positions and rates would settle the identity.
- A fresh reduction against reference stars could show that one night misses the others.
- A recovery weeks or months away from March 2015 could distinguish the distances that the nine-day arc allows.
