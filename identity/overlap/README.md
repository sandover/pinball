# Search for an earlier linkage

I found no public record that links the three tracklets under one identity. One earlier survey of the same field (Chen et al.) merits a direct comparison with its authors. The absence of a match in these tests cannot establish priority.

## MPC lookups, 14 December 2026

I rechecked all eight original observations with the [MPC WAMO service](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/). All eight still had status `I` and no designation, matching the [saved record](../status.json).

I also queried the MPC [near-duplicate service](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/cnd/) for any record within 10″ and 60 seconds, under both station T09 and the earlier Maunakea code 568. The 25 inputs per code comprise the eight original observations and 17 of my measurements, five of which remeasure original exposures, for 20 distinct exposures including the tentative 22 March image. The P labels in the query identify visits locally.

The service returned **only the eight original records**. It matched all five remeasured exposures by their coordinates despite the changed labels, and it found no match for my seven 16 March centroids, my four extra 18 and 25 March centroids or the 22 March source. [Full lookup](duplicates.json) · [Request generator](query.py)

I also screened individual observations in a local 14 December 2026 snapshot of the MPC isolated-observation file, including single reports that a multiple-observation filter would drop. For March 2015 I used a moving window centered at (180.565 − 0.05d, −0.066 + 0.017d) degrees with half-widths of 0.30° and 0.25°, where d counts days from MJD 57101.5. For the 424 optical entries with station data, I compared 49 fitted orbits from 12.25 to 24.25 au at each observation time and site. The original eight lie within 0.27″ of a trial, and the closest other entry misses by 29.93″. [Nearest 20 entries](singles.csv)

## Chen et al. survey of the same field

[Chen et al., Tables 1 and 2](https://arxiv.org/pdf/1705.01722) cover the same March 2015 run. They list 92 candidates in a field around (180.2°, +0.1°) and nine in another field. They selected candidates with estimated semimajor axes above 20 au for visual review, a cut that could miss this object, and Table 2 gives no individual sky positions.

I tested all 101 March entries at this object's position. I kept each nominal semimajor axis, eccentricity and inclination, varied the orbital phase in 0.05° steps, tried both directions across the ecliptic and included Subaru's velocity. On 18 March the target moved 7.69″ per hour west and 2.60″ per hour north. The smallest rate differences were 0.36″ per hour for 20150312-0330.cand096 and 0.41″ per hour for cand099. Their nominal g magnitudes of 25.40 and 24.36 also differ from the two g-band reports at 26.2 and 26.6. Faint-source errors, brightness variation and uncertain orbits limit these comparisons.

These two candidates are leads for an identity check. The screen ignores orbit uncertainties, light-time derivatives and small changes in apparent rate during the night, so it can neither confirm nor rule out a match. The most useful missing data are the original times and positions of the authors' March tracks. [Rate differences](rates.csv) · [Calculation](chen.py)

## Cross-checks on the evidence

Using only my 16, 18 and 25 March centroids, the best fit misses the two 20 March MPC positions by 0.14″ and 0.35″ and the possible 22 March source by 0.17″, about one HSC pixel. This test is retrospective, because I found the images with help from the original reports, and the outer nights alone leave the intervening path poorly constrained. [All trial distances](../../extension/bridge.csv)

On 24 March, the Canada–France–Hawaii Telescope took ten MegaCam images of the field. The 19-position orbit moves the forecast by less than 0.05″ from the original prediction. After masking detector padding and subtracting background, the combined g, r and i score is 2.70 times the local scatter. Of 1,836 displaced paths, 16 score at least as high, and the later half of the sequence scores only 1.32. This falls short of the threshold of 5, so **I count no additional night.** [CFHT comparison](cfht.csv)

## Three apparent 2019 matches fail a second date

I fit the 19 positions from 2015 with one date from each 2019 group, including planetary gravity. I then predicted the observations under the same identifier on the other date. H258699 misses April 5 by 379″ after fitting April 4. HmZr2Wg and HmZr1tV miss May 4 by 115″ and 98″ after fitting May 5. These are root mean square separations. I exclude all three from the orbit. The [observations and residuals](holdout.json) include separate trials that fit both dates together. The latter trial for HmZr2Wg did not converge. All three prediction trials converged.

## Reproduce

Run from the repository root. `chen.py` needs the paper as layout-preserving text: download the PDF from [arXiv:1705.01722](https://arxiv.org/abs/1705.01722) and convert it with `pdftotext -layout`. `query.py` prints a request body for the read-only MPC near-duplicate lookup. The isolated-file and CFHT tables summarize separate archive tests and have no standalone replay here.

```sh
python extension/bridge.py
python identity/overlap/chen.py /path/to/chen.txt
python identity/overlap/query.py
```
