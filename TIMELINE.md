# Observation and credit record

All observing dates use UTC. The 2015 dates describe when Subaru took the photographs. The analysis dates describe when the project made its claims.

| March 2015 | Evidence | Role in primary orbit |
|---|---|---|
| 16 | [Eight usable Subaru exposures](photometry/frames.csv) over 152 minutes | Seven new position estimates. One fit reached the edge of the search. |
| 18 | H376397, four observations | Four original positions |
| 20 | H414940, two observations | Two original positions |
| 22 | One point in HSC visit 25046 | Tentative. Exclude from primary orbit. |
| 24 | Weak signal in Canada–France–Hawaii Telescope images | Exclude. Background subtraction and empty detector rows affect the result. |
| 25 | H414949, two observations | Two original positions |
| 29 | Poor detector coverage and flags | Exclude. No reliable moving sequence. |

Additional exposures on March 18 and 25 support the motion on those nights. We count them in neither the original eight nor the seven new positions. A search on one possible path through Roman images in 2026 gave no secure recovery. The images could miss a source this faint. This release focuses on the Subaru evidence.

## Who contributed what?

- **2015** — Subaru Telescope observed this field with Hyper Suprime-Cam.
- **24 November 2024 and 31 January 2025** — The [MPC records](orbit/original.json) list earlier submissions of the observations now carrying the three identifiers. The identifiers label short trails. They do not establish that the three belong together.
- **14 December 2026** — Brandon Harvey published this evidence for linking the three trails and recovering the March 16 sequence. The March 22 position remains a separate hypothesis. OpenAI Codex assisted with software, archive searches, analysis and writing.

After the [first release](https://github.com/sandover/pinball/releases/tag/v1.0.0) on December 14, I compared prograde and retrograde orbits, checked the effect of Earth's rotation and revisited [March 20](contrast/README.md) and March 29. [Those tests](direction/README.md) add no confirmed dates.

## What would change the conclusion?

An earlier report linking these trails would change the priority assessment. A known orbit that reproduces the positions and rates could settle the identity. A fresh measurement against reference stars could show that one night misses the others. A recovery weeks or months away could distinguish the many distances allowed by the nine-day span.

I have not submitted these new positions to the Minor Planet Center as of version 1.0.0. The GitHub release dates this proposal. The astronomical discovery credit question remains open.
