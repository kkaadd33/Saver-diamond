Hi Prof. Shen, a short update on the self-verifying world-model project.

Reminder: the agent learns Atari inside DIAMOND's imagination. Our idea is that the world model checks its own imagined steps, flags the unreliable ones, and fixes them, with no extra trained network.

Did the method change? Same idea (check, flag, fix), but two parts changed after the offline tests:
- The fix: redrawing bad frames made them look better, but it did not beat a simple baseline (averaging the model's recent weights), and in the agent test its gain (+12%) was not significant. So instead of redrawing frames, we now skip the unreliable imagined steps when the agent learns.
- The check: we found the errors that matter happen at reward moments, not in how pixels look. The new check imagines the same future twice, with the current model and with its weight-averaged copy; where they disagree on expected reward, the step is flagged. Offline, skipping the most-flagged 31% of steps cut the error in what the agent learns from by about 50% on Qbert and 28% on Krull.

Running now: full agent training on Qbert (new method vs the averaged model and vs random skipping), plus a second game (Krull) and a control that gets the same extra compute. Results are hidden until all runs finish: Qbert around 10-13 December, Krull around 20 December.

Plan: ICML 2027 (abstract 14 Jan, paper 22 Jan); full draft by 20 December. We are also adding an analysis across all 26 Atari games using DIAMOND's released models.

If any extra GPUs are available on another account in December, it would help us finish the second game on time.
