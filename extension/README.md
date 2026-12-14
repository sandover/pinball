# Four more positions for Pinball

**The moving dot crosses the March 25 field in the right order over 96 minutes.** The two original reports that night cover only 15 minutes. I measured two earlier positions that evening and two more on March 18. These are new measurements of images we had already inspected. They extend the four-night record from 15 to 19 positions over the same nine days.

![Four Subaru images showing the dot moving up and to the right. The two bright stationary sources on the left largely disappear in the right column.](march25.png)

The rings show predictions from the original 15 positions. The first two frames contain nearby background light. On the right I subtract the median of exposures more than 20 minutes away and smooth by one pixel. The calculations use unsmoothed images. Credit Subaru Telescope / NAOJ, HSC-SSP PDR3 Wide.

## Two checks on the motion

* In the original March 25 images I measured light at all four predictions with a Gaussian weight and a local background ring. Each image favors its own time. The true order wins among all 24 assignments. Two positions already informed the predictions, so this checks consistency. [Light by frame and time](clock.csv)
* I fit a moving spot to each usable exposure separately, allowing the center to move four pixels either way along each axis. After background subtraction the four extra centers miss the forecast by 0.046–0.173 arcseconds. A straight line through the five March 18 centers gives 8.12 arcseconds per hour. Four on March 25 give 8.09. Each night has its own line. [Measurements and comparison counts](spots.csv)

The extra visits are 23754, 23854, 25950 and 25974. On March 25 the first two original images give centers about 0.8–0.9 arcseconds away because the fit can follow nearby light. Subtracting the sky matters. The score compares the response at the forecast with displaced locations in units of robust local scatter. The table skips positions with inadequate unflagged coverage. The test uses the same images and selection as the earlier search.

## How much does the orbit change?

| Input | Positions | Best distance from Sun in Earth–Sun units | Typical error in arcseconds (RMS) |
|---|---:|---:|---:|
| Original release | 15 | 13.33 | 0.138 |
| Original plus four extra centers | 19 | 12.82 | 0.131 |
| Our own centers on March 16, 18 and 25 | 16 | 12.94 | 0.063 |
| Our own centers plus two March 20 reports | 18 | 12.18 | 0.100 |

The [fits](fits.csv) count each exposure once and exclude March 22. The three-night fit tests whether the original reported coordinates drive the result. We still used those reports to locate the source. All fits favor the near end of the range. At 22 Earth–Sun distances the 19-point fit misses by 0.151 arcseconds RMS. Errors shared across images could matter at this scale. Keep both orbital directions in the search.

## March 22 remains a possible fifth night

I checked for a spot in visit 25046 within three pixels (0.50 arcseconds) of the original forecast. I used a filter shaped like a dot moving during the exposure and repeated the search on an eight-pixel grid. I required complete coverage in the target and three March 20 reference images. The brightest response stays two pixels left and one down in all six reductions.

Of 603 comparison centers, 14 beat or tied the original image peak. After subtracting the mean or median background, none did. With the three references separately, the counts were zero, zero and one. One negative fluctuation matches the median-subtracted peak in strength. The comparisons overlap and all reductions share the same exposure. We already knew about this spot. These counts give no discovery probability. Visit 25030 has no data at the predicted center and flags the nearby edge pixels as bad and interpolated. We still lack motion that night. [All six comparisons](fifth.csv)

## Replay

Use the [Subaru bundle](../photometry/README.md) and run from the repository root. The orbit comparison also runs offline from the saved measurements.

```sh
python extension/test.py "$TAR"
python extension/clock.py "$TAR"
python extension/fifth.py "$TAR"
python extension/compare.py
```
