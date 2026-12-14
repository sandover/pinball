# Has someone already tracked Pinball?

**Others reported the three original nights. I found no public match linking them under one identity.** One earlier survey deserves a direct comparison with its authors. A missing match in these tests cannot establish priority.

## Search by time and position · 14 December 2026

I checked all eight original observations again with the [Minor Planet Center](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/). All eight still had isolated status and no designation, consistent with the [saved record](../status.json).

I also asked the [near-duplicate service](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/cnd/) for any label within 10 arcseconds and 60 seconds. I used Subaru's T09 and the earlier Maunakea code 568. The 25 inputs per code include eight original observations and 17 image measurements. Five image measurements revisit original exposures. The resulting 20 distinct exposures include the tentative March 22 image. The P labels in the query identify visits locally.

The service returned **only the original eight records**. It recognized all five repeat measurements by their coordinates despite the changed labels. None of our seven March 16 centers, four additional March 18 and 25 centers or the March 22 spot had a match. [Full lookup](duplicates.json) · [Request generator](query.py)

I also screened individual observations in a local 14 December MPC isolated-file snapshot, including single reports that would fail a multiple-observation filter. For March 2015 I used a moving window centered at (180.565 − 0.05d, −0.066 + 0.017d) degrees with half-widths 0.30° and 0.25°, where d counts days from MJD 57101.5. For 424 optical entries with station data, I compared 49 fitted paths from 12.25 to 24.25 au at the observation times and sites. The original eight lie within 0.27″ of a trial. The closest other entry misses by 29.93″. [Nearest 20 entries](singles.csv)

## A search of the same field

[Chen et al., Tables 1 and 2](https://arxiv.org/pdf/1705.01722) cover the same March 2015 run. They list 92 candidates in the field around 180.2°, +0.1° and nine in another field. They selected candidates with estimated orbital semimajor axes above 20 au for visual review. That selection could miss Pinball. The paper gives no individual sky positions in Table 2.

I tested all 101 March entries at Pinball's location. I kept each nominal orbit size, shape and tilt, varied the orbital phase in 0.05° steps, tried both directions across the ecliptic and accounted for Subaru's velocity. The target moved 7.69″ west and 2.60″ north per hour on March 18. The smallest vector differences were 0.36″ per hour for 20150312-0330.cand096 and 0.41″ per hour for cand099. Their nominal green magnitudes of 25.40 and 24.36 also differ from the two Pinball reports at 26.2 and 26.6. Faint-source errors, brightness changes and uncertain orbits limit these comparisons.

These are leads for checking identities. The screen ignores orbit uncertainties, light-time derivatives and small changes in apparent velocity during the night. It cannot establish either match or rule one out. The most useful missing data are the original times and sky positions for the authors' March tracks. [Motion differences](rates.csv) · [Calculation](chen.py)

## Cross-checks on the evidence

I used only our March 16, 18 and 25 image centers to predict two other nights. The best fit misses the original March 20 positions by 0.14″ and 0.35″ and the possible March 22 spot by 0.17″, about one Subaru pixel. This retrospective test uses images we located with help from the original reports. The two outer nights alone leave the intervening path poorly constrained. [All trial distances](../../extension/bridge.csv)

On March 24 the Canada–France–Hawaii Telescope took ten MegaCam images. The 19-position orbit moves the forecast by less than 0.05″ from the original prediction. After masking detector padding and subtracting background light, the green, red and i-band combination scores 2.70 times local scatter. Of 1,836 displaced paths, 16 score at least as high. The later half scores only 1.32. This falls short of our five-scatter threshold. **I count no additional night.** [CFHT comparison](cfht.csv)

## Replay and limits

Run from the repository root. The second command needs the paper as layout-preserving text from pdftotext -layout. The last command prints a request body for the MPC read-only CND lookup. The isolated-file and CFHT tables summarize separate archive tests and lack a standalone replay here.

```sh
python extension/bridge.py
python identity/overlap/chen.py /path/to/chen.txt
python identity/overlap/query.py
```
