# Four extra positions

My centroids from four extra visits extend the record from 15 to 19 positions over the same nine days, and the 25 March sequence now spans 96 minutes. The two MPC positions that night span 15 minutes. I added two earlier visits on 25 March (25950 and 25974) and two on 18 March (23754 and 23854). I had already inspected these images during the earlier search.

![Four Subaru images showing the source moving up and to the right. The two bright stationary sources on the left largely disappear in the right column.](march25.png)

The rings show predictions from the 15-position fit. The first two frames contain nearby background light. The right column subtracts the median of exposures more than 20 minutes away and smooths by one pixel. The calculations use unsmoothed images. Credit: Subaru Telescope / NAOJ, HSC-SSP PDR3 Wide.

## Motion checks

- In the four 25 March images I measured light at all four predicted positions with a Gaussian weight and a local background annulus. Each image peaks at its own time, and the chronological order wins among all 24 assignments. Two of these positions informed the predictions, so this checks consistency only. [Light by frame and time](clock.csv)
- I fitted a moving point source to each usable exposure separately, letting the center move up to four pixels along each axis. After background subtraction the four extra centroids lie 0.046–0.173″ from the forecast. A linear fit to the five 18 March centroids gives 8.12″ per hour, and the four 25 March centroids give 8.09″ per hour. [Measurements and comparison counts](spots.csv)

In the two extra 25 March images (25950 and 25974), centroids from the unsubtracted images fall 0.75–0.90″ from the forecast because the fit follows nearby light. Background subtraction removes this offset. The score compares the response at the forecast with displaced locations, in units of robust local scatter. The table omits positions without adequate unflagged coverage. These measurements use the same images and selection as the earlier search.

## Effect on the orbit

| Input | Positions | Best heliocentric distance (au) | RMS (″) |
|---|---:|---:|---:|
| Primary fit (v1.0.0) | 15 | 13.33 | 0.138 |
| Primary plus four extra centroids | 19 | 12.82 | 0.131 |
| My centroids on 16, 18 and 25 March | 16 | 12.94 | 0.063 |
| My centroids plus the two 20 March MPC positions | 18 | 12.18 | 0.100 |

The [fits](fits.csv) count each exposure once and exclude 22 March. The 16-position fit tests whether the MPC coordinates drive the result, although I still used those reports to locate the source. All four fits favor the near end of the range. At 22 au the 19-position fit has 0.151″ RMS. Errors shared across images could matter at this level, so both orbital directions remain open.

## 22 March

I searched visit 25046 within three pixels (0.50″) of the original forecast with a trailed point-source filter, and repeated the search on an eight-pixel grid. I required complete coverage in the target image and in three 20 March reference images. The brightest response lies two pixels left and one pixel down in all six reductions.

Of 603 comparison centers, 14 match or exceed the peak in the unsubtracted image. After subtracting the mean or median reference, none do. With each of the three references separately, the counts are zero, zero and one. One negative fluctuation matches the median-subtracted peak in strength. The comparisons overlap, all reductions share one exposure, and I knew about this source beforehand, so these counts give no false-alarm probability. Visit 25030 has no data at the predicted position and flags the nearby edge pixels as bad and interpolated, so the night still lacks a second exposure showing motion. [All six comparisons](fifth.csv)

## Reproduce

Run from the repository root with the [Subaru cutout archive](../photometry/README.md#replay-from-the-images). `compare.py` runs offline from the saved measurements.

```sh
python extension/test.py /path/to/archive.tar
python extension/clock.py /path/to/archive.tar
python extension/fifth.py /path/to/archive.tar
python extension/compare.py
python extension/bridge.py
```

`bridge.py` predicts 20 March and 22 March from my 16, 18 and 25 March centroids alone ([results](bridge.csv), discussed in [identity/overlap](../identity/overlap/README.md)).
