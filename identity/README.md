# Prior reports, known-object screens and credits

Subaru took the images, and COIAS contributors reported the eight original positions. I propose that the three tracklets belong to one object, and I identify a fourth night in the archive. Another team may have linked the records first, and the Minor Planet Center (MPC) has not confirmed this identity. [Search for an earlier linkage](overlap/README.md)

## The original reports

The [MPC status snapshot](status.json) records the observation IDs, the original 80-column records and the submission blocks. The table gives the observing night and the MPC receipt time; neither dates public release.

| Tracklet | Subaru night (UTC) | Positions | MPC receipt (UTC) |
|---|---|---:|---|
| H376397 | 18 March 2015 | 4 | 24 November 2024, 23:20:19 |
| H414940 | 20 March 2015 | 2 | 31 January 2025, 01:38:52 |
| H414949 | 25 March 2015 | 2 | 31 January 2025, 01:56:49 |

All eight records carry station code `T09` and program code `4` in column 14. The [MPC program-code list](https://minorplanetcenter.net/iau/lists/ProgramCodes.txt) assigns this pair to S. Urakawa, whom [Subaru](https://subarutelescope.org/en/news/topics/2024/05/09/3400.html) identifies as the COIAS representative. The identifiers follow the [COIAS reporting format](https://web-coias.u-aizu.ac.jp/details/procedure). The records name the program, not the individual measurers.

On 14 December 2026 the MPC returned status `I` (isolated) and no designation for all eight positions. An isolated record can still belong to a known object. The saved snapshot keeps selected fields and may differ from later replies. To request current status from the [MPC WAMO API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/):

```sh
curl -fsS -X GET -H 'Content-Type: application/json' \
  --data '["H376397 T09","H414940 T09","H414949 T09"]' \
  https://data.minorplanetcenter.net/api/wamo
```

## Known objects in the same exposures

Three known objects appear in some of the same Subaru exposures. I compared their [54 published March 2015 positions](published.json) from the [MPC observation service](https://data.minorplanetcenter.net/api/get-obs) with the original reports, pairing measurements from the same station within two seconds. The closest pair still misses by about 4′, more than eleven times the length of the 16 March trail.

| Known object | Pairs with original reports | Smallest separation | Separation from tentative 22 March source |
|---|---:|---:|---:|
| 2015 FF490 | 7 | 258.86″ | No matching time |
| 2015 FG490 | 7 | 238.20″ | 681.55″ |
| 2015 FL563 | 8 | 439.53″ | 854.68″ |

Run `python identity/check.py` from the repository root; it needs only the standard library. The script compares positions directly, without assuming an orbit. The 22 March column tests the separate single-exposure hypothesis.

Two broader catalog screens support this check. The files record results and do not replay the full catalog search.

- **18, 20 and 25 March.** The [12 December 2026 screen](original-screen.json) tested 52,951 nominal MPC orbits from the Distant and Unusual lists. None stayed within 120″ on all three nights. The file includes the input hashes and three SkyBoT queries.
- **16 March.** The [14 December 2026 screen](march16.json) propagated nominal orbits from three lists (all 1,599,614 MPCORB solutions, plus the Distant and Unusual lists) under solar gravity. It then added planetary and lunar perturbations for the six nearest objects from each list, 17 distinct objects in all, and compared them with the forecast for nine visits, including one with an unusable image center. Of the three objects in the table, the nearest came within 158.79″. The same calculation reproduced their 54 later March positions to within 0.29″. Catalog errors and the initial solar-only propagation over eleven years could hide a match, and these checks cannot establish discovery priority.

## Data and software credits

Subaru Telescope / National Astronomical Observatory of Japan (NAOJ), Hyper Suprime-Cam Subaru Strategic Program (HSC-SSP), Public Data Release 3 Wide. The Subaru Telescope and the NAOJ Astronomy Data Center operate the HSC archive. I thank the people of Hawaiʻi for the opportunity to study the sky from Maunakea and recognize the mountain's cultural, historical and natural significance.

I acknowledge the Japanese and Taiwanese astronomy communities and Princeton University, the HSC instrument and software teams, their funders, the NAOJ Center for Computational Astrophysics, Pan-STARRS1, and the Vera C. Rubin Observatory [Science Pipelines](https://pipelines.lsst.io/). The survey gives its [full institutional and funding acknowledgement for publications](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/) and its [archive terms](https://hsc-release.mtk.nao.ac.jp/doc/index.php/data-access__pdr3/). This release serves noncommercial scientific and educational use and includes only derived measurements and figures; obtain the original images from Subaru.

- Aihara et al., [Third Data Release of the Hyper Suprime-Cam Subaru Strategic Program](https://arxiv.org/abs/2108.13045).
- Bosch et al., [The Hyper Suprime-Cam Software Pipeline](https://arxiv.org/abs/1705.06766) and [An Overview of the LSST Image Processing Pipelines](https://arxiv.org/abs/1812.03248).
