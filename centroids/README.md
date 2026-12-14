# Measuring the moving point

The March 16 sequence contains eight usable exposures. We estimated the center of the point of light separately in each. Those centers supply the new sky coordinates in the orbit fit.

From the repository root, use the same [Subaru archive](../photometry/README.md) as the image replay.

```sh
python centroids/measure.py /path/to/archive.tar
```

[Measurement table](measured.csv) · [Starting coordinates in degrees](centers.json) · [March 22 check](check22.json)

## March 16

1. Convert each FITS exposure midpoint from its declared time scale to UTC. Use the archive sky mapping and brightness calibration. Reject invalid pixels and flags other than positive and negative source detections.
2. Take a square 21 pixels wide around the three-night prediction. Estimate the stationary sky at each pixel with the median of exposures more than 20 minutes away. This lets the object move away from its original location. Skip a frame if any central 5 × 5 pixel lacks a measurement.
3. Fit a Gaussian light profile with a width from that exposure’s reported seeing. Allow the target to trail over the exposure along the predicted velocity. Fit a constant local background, flux and two center coordinates. Start at nine different offsets, retain the lowest robust loss and flag centers within 0.01 pixel of a search boundary at ±5 pixels.
4. Use seven interior fits. Visit 23188 contributes light to the timing test, but its fitted center hits the search boundary. The midpoint predictions in centers.json use the FITS times, which differ slightly from the inventory times in the timing test.

The shared background and forecast introduce correlations. The coordinates carry extra digits to allow numerical comparisons. They lack an external reference-star calibration. The flux column uses units of a magnitude 25 source. The offset columns give coordinate differences in arcseconds near the celestial equator.

## March 22

One clean exposure, 25046, tests the four-night interpretation. I used a preliminary four-night orbit with two fitted March 16 endpoints to center the search. The three coordinates in centers.json represent the start, middle and end of the exposure. The fit allows ±3 pixels about that midpoint. I tried the original image, a median reference from March 20, and three individual reference images. Each solution lists x and y offsets in pixels, flux and background. The median reference supplies the tentative position. The public orbit test uses the seven individual March 16 points instead of the two endpoints. Neither fit includes March 22 in its primary solution.

We had already seen the March 22 feature when we ran the four-night comparison. A second image showing motion would provide much stronger evidence.
