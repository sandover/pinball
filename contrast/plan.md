# 20 March extra-visit plan

I wrote this plan before inspecting the difference images. I first committed it together with its results (commit cdf93f0), so the git history cannot show that it came first.

- Test visits 24444 and 24450 against 22 March images of the same sky. Use reported visits 24382 and 24424 as recovery checks.
- Keep 24450 and 24424 separate, because detector flag 2048 marks unresolved blends there.
- Treat any coverage gap as missing evidence.
- Predict positions from the public four-night fit before inspecting differences. Exclude the expected source from all kernel fits.
- Prefer a positive score at the predicted position, consistent estimates across reference exposures, and no comparable stationary residuals nearby.
- Look for motion consistent with 24382 and 24424. Require a score above 5 to add a position.
- Keep masked results provisional.
