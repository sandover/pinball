# Diurnal parallax

Diurnal parallax favors a heliocentric distance near 13 au, but the full 12–24 au range remains open. This check uses the same 15 positions as the primary orbit fit, so it adds no observations. A smaller parallax at the far end of the range remains plausible. I exclude the 22 March position throughout.

The diurnal parallax amplitude scales with inverse geocentric distance. On 16 March the source moved west at 7.68″ per hour, of which Earth's rotation contributes 0.165″ per hour at 12 au geocentric distance or 0.086″ per hour at 23 au. [Rates by night](rates.csv)

![Daily motion and sensitivity to leaving out one night](rotation.png)

The left panel shows eastward offsets; the fit uses both coordinates. The right panel shows ±1 formal standard error. The dotted green and dashed gray lines show synthetic orbits at 13.33 and 24.25 au heliocentric distance. The right panel's horizontal axis gives inverse geocentric distance in au⁻¹, so larger values mean a closer object.

## Method

1. **Bound-orbit speed limit.** At each trial range, I remove the diurnal term and estimate the smooth angular velocity at mid-arc. Multiplying by range and adding Earth's projected orbital velocity gives the transverse heliocentric speed. Where that alone exceeds local escape speed, no radial velocity can bind the body to the Sun. This approximate [speed test](bound.json) admits 12.1–24.6 au heliocentric distance. It neglects small perspective and light-time corrections.
2. **Parallax scale.** I fit a cubic in time to each coordinate, subtract a cubic of the same form from Subaru's projected topocentric offset, and fit one shared scale to the residuals. That scale estimates inverse geocentric distance: 0.0844 ± 0.0189 au⁻¹, or about 11.85 au. The object lay near opposition in March 2015, so the heliocentric distance is about 1 au larger. [Sensitivity to polynomial order and omitted nights](sensitivity.csv)

## Reliability

- Four [synthetic orbits](controls.csv) at the observed times recover the correct inverse distance to within 0.00004 au⁻¹ with the cubic fit. Replacing Subaru with the geocenter leaves less than 0.00003 au⁻¹. A quadratic fails these controls because it cannot follow the curvature over nine days.
- Omitting any one night leaves the cubic result between 0.0813 and 0.0863 au⁻¹. Substituting the [paired measurements](endpoints.json) on 16, 18 and 25 March gives 0.0805 au⁻¹. A free position offset for every night removes almost all the information. [Alternate reductions](reductions.csv)
- A 24.25 au orbit differs from the measured scale by about 2.2 formal errors when I estimate a common per-coordinate scatter from the fit. With 0.15″ of independent error per position plus 0.10″ shared within each night, the difference falls to 1.6 errors. These [illustrative noise models](calibration.csv) cannot replace an independent calibration, and image selection near the old forecast and shared sky templates can correlate errors.

## Reproduce

Run `python reflex.py` in this folder with NumPy, SciPy, Astropy and Matplotlib. The script reads orbit/positions.csv, imports orbit/fit.py for the synthetic tracks, and makes no archive calls. The geometric fit uses a constant inverse range to first order, a fixed tangent plane and MPC station T09. The synthetic checks include light time and two-body gravity.
