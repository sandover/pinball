# Pinball · Can we recover two more positions on March 20?

Visit 24444 gives a hint of light near the forecast. A bright star throws a diagonal streak across the forecast in 24450. **Keep both positions out of the orbit fit.** Subaru supplied no usable pixels in the March 20 cutouts for 24386, 24452 or 24478. [All seven visits](forecast.csv) · [Measurement table](contrast.csv) · [Initial test](plan.md)

![Two reported sightings and two test exposures against three different March 22 references](contrast.png)

Each row follows one sky position. The first column shows a March 20 exposure. The second shows the same position two days later. The remaining three show differences against three separate March 22 images. All three differences in each row use the same March 20 exposure, so they cannot establish repeatability in time.

## What drove the decision

| March 20 visit | Score at forecast | Peak within 0.336″ | Difference peaks against March 22 visits 25018, 25030 and 25046 |
|---|---:|---:|---|
| 24382 · reported | 2.72 | 7.45 | 5.51, 5.45, 4.19 |
| 24424 · reported | 2.34 | 6.57 | Masks prevent all three tests |
| 24444 · extra | 2.99 | 4.10 | 4.79, 3.67, 3.28 |
| 24450 · extra | 0.22 | 13.52 | 12.70, 8.01, 16.79 |

- **24444.** The original and all three differences peak one pixel left and down from the forecast. The fitted peak brightness resembles that of the two reported detections. The score falls short of five even after searching offsets. For example, 17 of 1,526 comparisons reach at least the strongest difference peak. Seven of 62 locations at similar distances from the bright star match or exceed the corresponding score at the forecast.
- **24450.** The center carries Subaru's unresolved-blend flag. Its score goes from 0.22 to 4.08–5.38 depending on the reference. The stronger offset peak sits on an extended ridge. Its inferred flux varies by more than a factor of two across the three differences. Allowing this flag reveals a real image feature, but the point source fit can mistake the star's diffraction pattern for moving light.
- **Controls.** The two existing observations produce local peaks above six on native images. Neither gives a score of five at the exact prediction. The experiment can miss real faint sources. The negative verdict concerns the value of these measurements for astrometry.

## How to check

Use the six-request [PDR3 Wide archive](../photometry/README.md) and [public orbit code](../orbit/README.md). Run from this directory with the public Python requirements.

~~~sh
python test.py /path/to/arch-261214-203643.tar ..
~~~

We used the [four-night state](state.json), which includes both original March 20 positions. Each forecast uses the FITS exposure midpoint and the motion during the 200-second exposure. We used group 6 of the tar archive. We allowed detection flags and the unresolved-blend flag for this diagnostic only. We rejected other flags, nonfinite data and nonpositive variance. The star near zero-based pixel (342, 182) provides the point spread profile in each exposure. We subtracted its outer sky, normalized the inner seven pixels in radius and centered the profile. We convolved each image with the other image's profile before subtraction. The filter requires more than 99.5% of absolute kernel weight on usable pixels.

We estimated a trailed point source and quadratic background within six pixels of each location. We required over 70% of the disk and all nine core pixels. Each flux unit corresponds to magnitude 25 using the image calibration. We normalized scores using 1.4826 times the median absolute deviation of fluxes at comparison points 10–140 pixels away on a six-pixel grid. The halo subset matches distance from (226, 169) within nine pixels. For peak comparisons we searched the same 13 offsets within two pixels everywhere. Scores share background light and have heavy tails. Their numerical values carry no Gaussian significance.
