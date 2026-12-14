# Pinball · A fourth night in Subaru images

**Eight Subaru photographs from March 16, 2015 show light moving along the path we forecast from March 18, 20 and 25.** The dot travels about 21 arcseconds over 152 minutes. A single March 22 exposure also shows light near the forecast. Keep March 22 tentative. The archive images alone cannot tell us who first measured the object or whether someone has already linked these nights.

![Eight March 16 exposures and the March 22 comparison](march.png)

[Replay the ordering test offline](Replay.ipynb) · [Rebuild from Subaru images](#replay-from-the-images) · [Check the forecast](#check-the-forecast)

## How well does the motion fit?

We tried all 40,320 ways to assign the eight forecast positions to eight usable images. The actual order gives the highest total score. Seven of the eight frames give their strongest signal at the correct position among those eight choices. This test uses the original best orbit without nudging the predictions toward the bright spots. The true order also wins in each of eight trials that remove one corresponding row and column from the score table. The orders share measurements and the frames share backgrounds, so the ranking gives no discovery probability. [Scores](order.csv) · [Ranking](order.json)

![The correct sequence makes a bright diagonal](order.png)

## Independent checks

We used the [eight existing measurements](../README.md) from H376397, H414940 and H414949 to predict positions for [81 sample orbits](tracks.csv) before inspecting the pixels. The dates and filters come from Subaru HSC-SSP PDR3 Wide. We compared the same motion at up to 136 other positions on the same sky. Scores measure the signal relative to the typical scatter among controls. They have long tails. [Test plan](plan.md) · [Per-image values](frames.csv) · [Nightly values](summary.csv) · [Follow-up tests](validation.csv)

| March 2015 UTC | Result |
|---|---|
| 16 · z | Eight usable images give a combined score of 7.99 at the original prediction. None of 136 controls reached that value. Visit 23170 lacks usable pixels at the predicted spot. |
| 18 · r | The original night scores 15.10. Testing only extra visits gives 10.25. Visits 23754 and 23854 contribute, while pixel flags prevent a measurement in 23784. |
| 20 · i | Visit 24382 shows the known dot. The simple subtraction fails across a bright background source. Visit 24444 contributes a deep negative residual, 24424 and 24450 carry flags for blended light, and two other visits lack coverage. Avoid using this night's stacked score to assess the link. |
| 22 · i | Visit 25046 gives a provisional signal. Masked pixels and a detector edge prevent a check in visit 25030. |
| 25 · g | The original night scores 8.67. Extra visits 25950 and 25974 alone score 7.98 together. |
| 29 · Y | Only one visit supplies a usable score on the original path. Three nominal spots fall in gaps and three suffer electronic crosstalk flags. No useful repeat. |

**March 16 controls.** The wider search over all orbits and offsets improves the peak to 10.79. One of 136 [control searches](controls16.csv) beats it, so this particular statistic misses the original strict criterion. That control gets its strength from one image scoring 62.4 while every other image scores below 2. In contrast, all eight usable Pinball images contribute positively. As a follow-up, limiting each frame's contribution to ±4 gives 10.21 with no equal control. At the original forecast the first four and last four score 5.85 and 4.37. Alternating images score 5.37 and 4.49. Each split uses only its own images to subtract background light. These tests support a fourth night. See the [separate measurements](../centroids/) and [orbit fits](../orbit/).

**March 22 comparison.** We subtracted three March 20 images of the same sky from visit 25046. The [result](crossnight.csv) gives 4.19 at the original forecast and 6.30 at the best nearby point, with no equal peak among 136 translated searches. Without the subtraction, six comparison spots reach the 6.01 peak. The simple subtraction smooths all images with the same Gaussian but makes no correction for different atmospheric blur. A single dot cannot show motion.

## Check the forecast

We checked 28,021 detector rows from 284 visits in a local March inventory. We kept any detector where a sample orbit came within 3 arcseconds of its polygon or landed inside it. This returned 35 candidate exposures including all eight original times within 1.4 seconds. [Detector rows](chips.csv) · [Forecast table](detectors.csv) · [Subaru cutout list](archive-centers.txt)

For each night we reject flagged pixels except positive and negative detection flags, match the widths of stars, subtract the mean of usable images at each pixel, and filter for a point moving during the exposure. We evaluate the response along each trial path and within two pixels (0.336 arcseconds) of it. We add individual standardized scores and divide by the square root of the number of usable measurements, with a minimum of two. We scale the sum by the robust scatter of the control sums. The control peak search uses the same trial grid as the target. The figure shows filtered images on a common sky grid and treats the eight usable March 16 frames separately from the ninth frame.

The image analysis starts from [81 trial states](trials.csv) of an object orbiting the Sun. The inputs use the [original three nights](../orbit/original.json). Each row gives a trial heliocentric radius in astronomical units (au), epoch in modified Julian days on the TDB time scale, root-mean-square angular error in arcseconds, speed as a fraction of local escape speed and equatorial Cartesian coordinates in au and au per day. We kept bound fits with error at most 0.25 arcseconds. The first row minimizes that error among the sampled states. It sets the nominal forecast. The uneven spacing of the trials carries no probability information.

From this folder, run these checks without an archive account. The first command uses only standard Python. The second uses the [scientific packages](../requirements.txt).

~~~sh
python replay.py
python predict.py
~~~

The first command replays the eight-image timing and control comparisons. The second integrates each trial under solar gravity, corrects for light travel time and accounts for the position of Subaru on the rotating Earth. It checks all 2,835 saved positions at the inventory midpoints. The image tests keep those original forecasts. The [frame table](frames.csv) records differences in seconds between the FITS midpoints and the inventory times.

## Replay from the images

The Subaru Telescope and Hyper Suprime-Cam Subaru Strategic Program supplied these images through [HSC-SSP PDR3](https://hsc-release.mtk.nao.ac.jp/). The repository includes measurements and processed illustrations. Obtain the survey files from Subaru using an archive account.

1. Open [DAS Cutout](https://hsc-release.mtk.nao.ac.jp/das_cutout/pdr3/) and use **Upload list**.
2. Choose [archive-centers.txt](archive-centers.txt) with the header and row order intact. Choose **PDR3 wide**, **warp** and all three layers, image, mask and variance. Each row requests a 30 arcsecond half-width and half-height. Keep the resulting tar file intact.
3. Run the command below from this folder using Python 3.13 and the repository requirements.

~~~sh
python replay.py /path/to/archive.tar
~~~

The replay runs [nightly measurements](measure.py), [controls and splits](validate.py), [time ordering](order.py), [March 22 comparison](crossnight.py) and [figures](plot.py) in a temporary directory. It compares all seven tabular or JSON outputs with the release, including individual FITS hashes. Warnings about empty slices arise where masks leave no samples. To inspect differences, run those five scripts in order in a spare copy of this folder, giving each the tar path. A change in archive packaging, file headers or floating-point rounding can break an exact comparison. Check the numerical differences before drawing a conclusion.

Our tar file had SHA-256 a7a51a8aef9a8bcbaf006f3375cd944f00ccb23b619dab95271dd3f120fa7220. The archive can assign a different folder name to a later request. The original March inventory had SHA-256 b1492d9ce96f9f480bb6b8c5b0d04f14f7d6a032bb4ae64d361ab7dd1859c770. This replay starts with the selected exposures. It does not repeat the initial inventory search.
