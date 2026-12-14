# Extra 20 March visits

Neither extra 20 March visit yields a secure position, so both stay out of the orbit fits. Visit 24444 shows a weak source near the forecast. In 24450 a bright star's diffraction streak crosses the forecast. The cutouts for 24386, 24452 and 24478 have no usable pixels at the forecast. Of the seven visits, the photometry inventory lists six; 24452 appears only in the cutout archive. [All seven visits](forecast.csv) · [Measurement table](contrast.csv) · [Test plan](plan.md)

![Two reported detections and two test exposures against three different 22 March references](contrast.png)

Each row follows one sky position. The first column shows a 20 March exposure and the second shows the same position on 22 March. The remaining three show differences against three separate 22 March images. All three differences in a row use the same 20 March exposure, so they cannot show repeatability in time.

## Results

| 20 March visit | Score at forecast | Peak within 0.336″ | Difference peaks against 22 March visits 25018, 25030 and 25046 |
|---|---:|---:|---|
| 24382 · reported | 2.72 | 7.45 | 5.51, 5.45, 4.19 |
| 24424 · reported | 2.34 | 6.57 | Masks prevent all three tests |
| 24444 · extra | 2.99 | 4.10 | 4.79, 3.67, 3.28 |
| 24450 · extra | 0.22 | 13.52 | 12.70, 8.01, 16.79 |

- **24444.** The original image and all three differences peak one pixel left and one down from the forecast, and the fitted peak brightness resembles the two reported detections. The score stays below 5 even after the offset search: 17 of 1,526 comparisons reach the strongest difference peak, and 7 of 62 locations at similar distances from the bright star match or exceed the score at the forecast.
- **24450.** The center carries the unresolved-blend flag. Its score rises from 0.22 to 4.08–5.38 depending on the reference. The stronger offset peak sits on an extended ridge, and its inferred flux varies by more than a factor of two across the three differences. Allowing this flag reveals a real image feature, but the point-source fit can mistake the star's diffraction pattern for a moving source.
- **Controls.** The two reported detections produce local peaks above 6 in the unsubtracted images, but neither scores 5 at the exact prediction. This method can miss real faint sources, so the result shows only that these two visits add no usable astrometry.

## Reproduce

From this folder, with the [Subaru cutout archive](../photometry/README.md#replay-from-the-images) and the repository requirements. The second argument points to the repository root, where the script finds the [orbit code](../orbit/README.md).

~~~sh
python test.py /path/to/archive.tar ..
~~~

I used the [four-night state](state.json), which includes both MPC positions from 20 March. Each forecast uses the FITS exposure midpoint and the motion during the 200-second exposure. The script reads group 6 of the tar archive. For this diagnostic only, I allowed the detection flags and the unresolved-blend flag, and rejected other flags, nonfinite data and nonpositive variance. The star near zero-based pixel (342, 182) supplies the PSF in each exposure: I subtracted its outer sky, normalized the inner seven-pixel radius and centered the profile. I convolved each image with the other image's PSF before subtraction. The filter requires more than 99.5% of the absolute kernel weight on usable pixels.

I fitted a trailed point source and a quadratic background within six pixels of each location, requiring over 70% of the disk and all nine core pixels. Each flux unit corresponds to magnitude 25 in the image calibration. I normalized scores by 1.4826 times the median absolute deviation of fluxes at comparison points 10–140 pixels away on a six-pixel grid. The halo subset matches distance from (226, 169) to within nine pixels. Peak comparisons use the same 13 offsets within two pixels everywhere. The scores share background light and have heavy tails, so their values carry no Gaussian significance.
