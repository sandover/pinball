# Who reported these dots?

**Subaru took the images. Subaru/COIAS contributors reported eight positions. Brandon Harvey proposes that the three reports trace one object and identifies a fourth night in the archive.** Another team may have linked the records first. The Minor Planet Center (MPC) has yet to confirm this proposed identity.

[Did anyone already link these sightings?](overlap/README.md) The MPC lookup returns the eight original reports alone. A 2018 study searched the same field. Its published tables leave the identity open.

## The earlier reports

The [MPC status snapshot](status.json) records the observation IDs, original 80-column measurements and submission blocks. The first date below tells us when light reached Subaru. The second tells us when the MPC received the report. Neither dates public release.

| Report | Subaru night, UTC | Positions | MPC receipt, UTC |
|---|---|---:|---|
| H376397 | 18 March 2015 | 4 | 24 November 2024, 23:20:19 |
| H414940 | 20 March 2015 | 2 | 31 January 2025, 01:38:52 |
| H414949 | 25 March 2015 | 2 | 31 January 2025, 01:56:49 |

All eight lines carry Subaru station code `T09` and program code `4` in column 14. The [MPC list](https://minorplanetcenter.net/iau/lists/ProgramCodes.txt) gives S. Urakawa for this pair. [Subaru](https://subarutelescope.org/en/news/topics/2024/05/09/3400.html) identifies Seitaro Urakawa as the COIAS representative. The identifiers follow the [COIAS reporting format](https://web-coias.u-aizu.ac.jp/details/procedure). These records identify the program. They leave the individual measurers unnamed here.

On 14 December 2026, the MPC returned status `I` (isolated) and no designation for all eight positions. An isolated record can still belong to an object that astronomers know. To request current status, use the [MPC WAMO API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/). The saved snapshot keeps selected fields and may differ from later replies.

```sh
curl -fsS -X GET -H 'Content-Type: application/json' \
  --data '["H376397 T09","H414940 T09","H414949 T09"]' \
  https://data.minorplanetcenter.net/api/wamo
```

## Could these be other known objects?

Three nearby objects appear in some of the same Subaru exposures. Compare their [54 published March 2015 positions](published.json) from the [MPC observation service](https://data.minorplanetcenter.net/api/get-obs) with the original reports. For each object we paired measurements from the same station within two seconds. The closest pair still misses by about four arcminutes, over eleven times the length of Pinball’s entire March 16 trail.

| Known object | Original pairs | Smallest separation | Separation from tentative March 22 dot |
|---|---:|---:|---:|
| 2015 FF490 | 7 | 258.86″ | No matching time |
| 2015 FG490 | 7 | 238.20″ | 681.55″ |
| 2015 FL563 | 8 | 439.53″ | 854.68″ |

Run `python identity/check.py` from the repository root. Python alone suffices. The script compares the position records directly, without assuming an orbit. The March 22 column tests a separate, single-exposure hypothesis.

Two broader screens support this check. These files record results, not a complete replay of the catalog search.

- **March 18, 20 and 25.** The [12 December screen](original-screen.json) tested 52,951 nominal MPC orbits from the Distant and Unusual lists. None stayed within 120″ on all three nights. The file includes the input hashes and three SkyBoT queries.
- **March 16.** The [14 December screen](march16.json) propagated 1,599,614 nominal MPCORB solutions with solar gravity and checked the Distant and Unusual lists separately. It then added planetary and lunar gravity for the six nearest from each list, 17 distinct objects. It compared against the forecast for nine visits, including one with an unusable image center. The nearest of the three objects in the table came within 158.79″. The same calculation reproduced their 54 later March positions within 0.29″. Catalog errors and the initial solar-only approximation can hide matches, especially after eleven years. These checks cannot establish discovery priority.

## Data and software credits

Subaru Telescope / National Astronomical Observatory of Japan (NAOJ), Hyper Suprime-Cam Subaru Strategic Program (HSC-SSP), Public Data Release 3 Wide. The Subaru Telescope and NAOJ Astronomy Data Center operate the HSC archive. We thank the people of Hawaiʻi for the opportunity to study the sky from Maunakea and recognize the mountain’s cultural, historical and natural significance.

We acknowledge the Japanese and Taiwanese astronomy communities and Princeton University, the HSC instrument and software teams, their funders, the NAOJ Center for Computational Astrophysics, Pan-STARRS1, and the Vera C. Rubin Observatory [Science Pipelines](https://pipelines.lsst.io/). The survey provides its [full institutional and funding acknowledgement for publications](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/) and [archive terms](https://hsc-release.mtk.nao.ac.jp/doc/index.php/data-access__pdr3/). This release serves noncommercial scientific and educational use. It includes derived measurements and figures. Obtain original images from Subaru.

- Aihara et al., [Third Data Release of the Hyper Suprime-Cam Subaru Strategic Program](https://arxiv.org/abs/2108.13045).
- Bosch et al., [The Hyper Suprime-Cam Software Pipeline](https://arxiv.org/abs/1705.06766) and [An Overview of the LSST Image Processing Pipelines](https://arxiv.org/abs/1812.03248).
