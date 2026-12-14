# Centroid measurements

I measured the source center separately in each of the eight usable 16 March exposures and in the single 22 March exposure. The seven interior 16 March centroids supply the new positions in the primary orbit fit.

From the repository root, using the same [Subaru cutout archive](../photometry/README.md#replay-from-the-images) as the image replay:

```sh
python centroids/measure.py /path/to/archive.tar
```

[Measurement table](measured.csv) · [Starting coordinates in degrees](centers.json) · [22 March check](check22.json)

## 16 March

1. Convert each FITS exposure midpoint from its declared time scale to UTC. Use the archive WCS and photometric calibration. Reject invalid pixels and all flags except the positive and negative detection flags.
2. Take a 21-pixel square around the three-night prediction. Estimate the stationary sky at each pixel from the median of exposures more than 20 minutes away, so that the moving source does not contaminate its own background. Skip a frame if any pixel in the central 5 × 5 lacks a measurement.
3. Fit a trailed Gaussian with the exposure's reported seeing, moving along the predicted velocity during the exposure. Fit a constant local background, the flux and two center coordinates. Start from nine offsets, keep the lowest robust loss, and flag centers within 0.01 pixel of the ±5-pixel search boundary.
4. Keep the seven interior fits. Visit 23188 contributes light to the ordering test, but its fitted center hits the search boundary. The midpoint predictions in centers.json use the FITS times, which differ slightly from the inventory times in the ordering test.

The shared background and forecast correlate the errors. The coordinates carry extra digits for numerical comparison. They rely on the HSC PDR3 archive astrometric calibration, and I did not perform an independent reference-star reduction or estimate per-position astrometric uncertainties. The flux column uses units of a magnitude-25 source. The offset columns give coordinate differences in arcseconds near the celestial equator.

## 22 March

One clean exposure, visit 25046, tests the four-night interpretation. I centered the search with a preliminary four-night orbit that used two fitted 16 March endpoints. The three coordinates in centers.json give the start, middle and end of the exposure, and the fit allows ±3 pixels about the midpoint. I tried the original image, a median reference from 20 March and three individual reference images. Each solution lists x and y offsets in pixels, flux and background. The median-reference solution supplies the tentative position. The public orbit fit uses the seven individual 16 March centroids instead of the two endpoints, and no primary fit includes 22 March.

I had already seen the 22 March feature when I ran the four-night comparison. A second exposure showing motion would give much stronger evidence.
