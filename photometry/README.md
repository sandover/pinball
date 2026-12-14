# 16 March detection in Subaru images

Eight HSC z-band exposures from 16 March 2015 show a source moving along the path predicted from the 18, 20 and 25 March tracklets. It moves about 21″ in 152 minutes. A single 22 March exposure also shows a source near the forecast, which I treat as tentative. The images alone cannot show who first measured the object or whether someone has already linked these nights.

![Eight 16 March exposures and the 22 March comparison](march.png)

[Replay the ordering test offline](replay.py) · [Rebuild from Subaru images](#replay-from-the-images) · [Check the forecast](#forecast)

This folder holds the detection test, not brightness photometry.

## Ordering test

I tried all 40,320 ways to assign the eight forecast positions to the eight usable exposures. The chronological order gives the highest total score, and seven of the eight exposures peak at their own position among the eight. The test uses the original best orbit without shifting predictions toward bright pixels. The chronological order also wins in each of eight trials that drop one row and its matching column from the score table. The assignments share measurements and the exposures share backgrounds, so the ranking gives no false-alarm probability. [Scores](order.csv) · [Ranking](order.json) · [Notebook version](Replay.ipynb), which needs Jupyter

![The chronological sequence makes a bright diagonal](order.png)

## Nightly scores and controls

Before inspecting the pixels, I used the [eight MPC positions](../orbit/original.json) to predict positions for [81 trial orbits](tracks.csv). The dates and filters come from HSC-SSP PDR3 Wide. I compared the target with the same motion at up to 136 other positions on the same sky. Each score gives the signal relative to the robust scatter of the controls, and the scores have long tails. [Test plan](plan.md) · [Per-exposure values](frames.csv) · [Nightly values](summary.csv) · [Follow-up tests](validation.csv)

| March 2015 · band | Result |
|---|---|
| 16 · z | Eight usable exposures give a combined score of 7.99 at the original forecast. None of 136 controls reaches it. Visit 23170 lacks usable pixels at the forecast. |
| 18 · r | The reported visits score 15.10. The extra visits 23754 and 23854 alone score 10.25. Pixel flags prevent a measurement in 23784. |
| 20 · i | Visit 24382 shows the reported source. The simple subtraction fails across a bright background source, 24444 contributes a deep negative residual, 24424 and 24450 carry blend flags, and 24386 and 24478 lack coverage. I do not use this night's stacked score to assess the linkage. See [contrast/](../contrast/README.md) for a dedicated test. |
| 22 · i | Visit 25046 gives a provisional signal. Masked pixels and a detector edge prevent a check in visit 25030. |
| 25 · g | The reported visits score 8.67. The extra visits 25950 and 25974 alone score 7.98. In the wider search, one of 136 controls matches or exceeds the 8.69 peak. |
| 29 · Y | Only one visit supplies a usable score. Three nominal positions fall in chip gaps and three carry crosstalk flags. |

**16 March controls.** The wider search over all trial orbits and offsets raises the peak to 10.79, and one of 136 [control searches](controls16.csv) matches or exceeds it. That fails the plan's requirement of no comparable control maximum. The control draws its strength from one exposure scoring 62.4 while every other exposure scores below 2, whereas all eight usable target exposures contribute positively. After seeing that control, I capped each exposure's contribution at ±4. The capped search gives 10.21 with no equal control, but because I chose the cap afterward, it does not count as a test of the plan. At the original forecast, the first and last four exposures score 5.85 and 4.37, and alternating exposures score 5.37 and 4.49. Each split subtracts background using only its own exposures. The [centroids](../centroids/README.md) and [orbit fit](../orbit/README.md) give independent support.

**22 March comparison.** Subtracting three 20 March images of the same sky from visit 25046 gives 4.19 at the original forecast and 6.30 at the best nearby point, with no equal peak among 136 translated searches ([results](crossnight.csv)). Without the subtraction, six comparison positions reach the 6.01 peak. The subtraction smooths all images with the same Gaussian and does not match seeing between them. A single exposure cannot show motion.

## Forecast

I checked 28,021 detector rows from 284 visits in a local March inventory. I kept any detector where a trial orbit came within 3″ of its polygon or landed inside it. This returned 35 candidate exposures, including all eight MPC observation times to within 1.4 seconds. [Detector rows](chips.csv) · [Forecast table](detectors.csv) · [Subaru cutout list](archive-centers.txt)

For each night I reject flagged pixels except the positive and negative detection flags, match stellar widths, subtract the per-pixel mean of usable images, and apply a trailed point-source filter. I evaluate the response along each trial path and within two pixels (0.336″) of it. I sum the standardized scores, divide by the square root of the number of usable measurements (minimum two), and scale by the robust scatter of the control sums. The control peak search uses the same trial grid as the target. The figure shows filtered images on a common sky grid and treats the eight usable 16 March exposures separately from the ninth.

The search starts from [81 trial orbits](trials.csv) fitted to the [three MPC nights](../orbit/original.json). Each row gives the trial heliocentric distance in au, the epoch in MJD (TDB), the RMS in arcseconds, the speed as a fraction of local escape speed, and the equatorial Cartesian state in au and au per day. I kept bound fits with RMS at most 0.25″. The first row has the lowest RMS and sets the nominal forecast. The uneven spacing of the trials carries no probability information.

From this folder, these checks need no archive account. `replay.py` needs only the standard library, and `predict.py` needs the packages in [requirements.txt](../requirements.txt).

~~~sh
python replay.py
python predict.py
~~~

`replay.py` repeats the ordering and control comparisons. `predict.py` integrates each trial under solar gravity with light-time correction and Subaru's topocentric position, and checks all 2,835 saved positions at the inventory midpoints. The image tests use those original forecasts. The [frame table](frames.csv) records the differences in seconds between FITS midpoints and inventory times.

## Replay from the images

The images come from the Subaru Telescope and HSC-SSP through [PDR3](https://hsc-release.mtk.nao.ac.jp/). The repository holds measurements and processed illustrations, so you need an archive account to obtain the survey files.

1. Open [DAS Cutout](https://hsc-release.mtk.nao.ac.jp/das_cutout/pdr3/) and use **Upload list**.
2. Upload [archive-centers.txt](archive-centers.txt) with its header and row order intact. Choose **PDR3 wide**, **warp** and all three layers: image, mask and variance. Each of the six rows requests a 30″ half-width and half-height. Keep the resulting tar file intact.
3. From this folder, run the command below with Python 3.13 and the repository requirements.

~~~sh
python replay.py /path/to/archive.tar
~~~

The replay runs the [nightly measurements](measure.py), [controls and splits](validate.py), [ordering test](order.py), [22 March comparison](crossnight.py) and [figures](plot.py) in a temporary directory. It compares all seven tabular and JSON outputs with the release, including individual FITS hashes. Warnings about empty slices come from masks that leave no samples. To inspect differences, run those five scripts in order in a spare copy of this folder, passing the tar path to each. Changes in archive packaging, file headers or floating-point rounding can break an exact match, so check the numerical differences before drawing a conclusion.

My tar file had SHA-256 a7a51a8aef9a8bcbaf006f3375cd944f00ccb23b619dab95271dd3f120fa7220, and the archive may assign a different folder name to a later request. The original March inventory had SHA-256 b1492d9ce96f9f480bb6b8c5b0d04f14f7d6a032bb4ae64d361ab7dd1859c770. The replay starts from the selected exposures and does not repeat the inventory search.
