# Check the evidence

[Primary fit](astrometry/primary.psv) · [Original positions](astrometry/original.psv) · [Original 80-column records](astrometry/original.obs) · [Follow-up](FOLLOWUP.md)

For an independent orbit, load the primary file into [Find_Orb](https://www.projectpluto.com/fo.htm). The [ADES](https://docs.minorplanetcenter.net/mpc-ops-docs/observations/ades-format/) pipe-separated rows give UTC, observatory code and decimal degrees. A common local label groups the proposed object. The original records preserve the individual report IDs. Each file stands alone. Combining overlapping files would double-count observations.

These are analysis exports. They omit submission metadata and uncertainty weights. UNK leaves the reference catalog unspecified in this simplified export. Extra digits preserve the input coordinates through conversion. They do not measure precision. Different weights, observatory models and gravitational forces can change the fit.

## Which observations enter the orbit?

[Positions and residuals](orbit/positions.csv) · [Eleven additional measurements](astrometry/additional.psv) · [Extended fit](astrometry/extended.psv) · [March 22 only](astrometry/excluded.psv)

The primary fit adds seven March 16 centers to the eight original positions. The extended fit adds the difference-image measurements for 23754, 23854, 25950 and 25974. The additional file collects all eleven new centers across both fits. Keep March 22 separate.

## How much does searching more paths help?

Run `python photometry/scramble.py` on the [saved scores](photometry/votes.npy). I compared each of the eight usable exposures with every predicted time on 81 trial orbits at 13 pixel offsets. Each assignment gets the sum of its valid scores divided by the square root of their count. I tried every wrong time order once.

| Test | Wrong orders reaching the threshold |
|---|---:|
| Fixed forecast against chronological fixed score 7.714 | 0 / 40,319 |
| Best of 1,053 choices against 7.714 | 13 / 40,319 |
| Best of 1,053 choices against chronological best 10.430 | 0 / 40,319 |

This test uses eight usable exposures and their own background estimate. The [original controls](photometry/README.md) use nine inputs including the masked visit, and rescale by comparison sky. The assignments share the source and background. This measures timing sensitivity, not how often unrelated fields yield apparent discoveries.

## How precisely can we locate the source?

[Per-exposure errors](centroids/precision.csv) come from planting 30 trails per exposure in nearby difference patches. I used the fitted flux, exposure duration, seeing and predicted rate, then repeated the same center fit. Of 240 fits, 233 landed inside the fitting window. The table reports RMS errors per axis for those fits only. Visit 23188 hit the boundary for the real object and stays out. Among the seven retained visits the median radial errors range from 0.049″ to 0.263″. This procedure assumes the fitted brightness and trail shape. It omits shared calibration errors and losses during subtraction.

To repeat with the [warp archive](photometry/README.md#replay-from-the-images), run these commands in a scratch copy. The animation uses the same eight score maps at a fixed scale from −2.7 to 4.3. Each exposure lasted 200 seconds. Subaru Telescope / NAOJ, HSC-SSP PDR3 Wide supplied the images.

```sh
python photometry/blink.py warps.tar
python photometry/scramble.py warps.tar
python centroids/precision.py warps.tar > precision-check.csv
```
