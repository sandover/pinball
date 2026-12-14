# 16, 22 and 29 March image search plan

I wrote this plan before measuring pixels at the forecast positions. I first committed it together with its results (commit 073f0fa), so the git history cannot show that it came first.

- Use the 81 bound three-night trial orbits with RMS at most 0.25″. The best trial sets the nominal forecast.
- First recover the reported detections on 18, 20 and 25 March. Score extra visits separately from the eight MPC positions.
- On 16, 22 and 29 March, compare the nominal track with parallel control tracks through nearby sky. Also search the full trial family with a 0.34″ tolerance.
- Flag a new night only if the score reaches 5, at least two exposures score positive, and no translated control track reaches a comparable maximum.
- Before linking, check masks, interleaved splits where available, and stationary light.
- Treat masked visits as missing evidence.
