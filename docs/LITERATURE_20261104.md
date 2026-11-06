# Literature check, 4 Nov 2026 (web search; Tavily was not connected; one pass, not exhaustive)
Question: has anyone published our check (change of the clean-frame estimate between denoising steps)?

## Finding: yes, as a preprint
Hansen & Wang, "Hallucination in World Models is Predictable and Preventable", arXiv 2606.27326, 25 Jun 2026. No venue listed.
Their flow instability u_f: how much the denoiser's clean-target prediction moves between successive Euler substeps,
averaged over the second half of substeps. Same idea as our M1. Our PLAN.md A2 already cites this paper for inter-seed
variance and round-trip residual, but does not say the third predictor matches M1.
Differences from ours: latent space (Dreamer 4, 350M parameters, 8 substeps) vs pixel-space DIAMOND (3 steps);
they divide by per-step scene motion; AUROC 0.752 raw vs 0.868 normalized (action ignored), 0.854 vs 0.939 (scene divergent).

## What they do not do (full text read, excluding what the fetch could not show)
No repair or regeneration of predictions. No weighting or truncating of imagined rollouts. No actor-critic training
inside the world model (planning is CEM). No DIAMOND. Their use: detection, curiosity for online data collection, finetuning.

## Consequences
- M1 alone cannot be claimed as new. Cite them; tell Prof. Shen.
- Open gap to bet on: use the free check inside imagination while the agent learns, in pixel-space diffusion, scored by game score.
- Cheap test: divide M1 by scene motion. Might explain Krull 0.54 (hypothesis). Needs a Slurm job and working GPUs/nodes.
- Neighbours: IDM (NeurIPS 2021) reweights imagined trajectories with a learned uncertainty; Probabilistic Dreaming (arXiv 2603.04715) prunes them (snippets only, not read).
- Checkpoint averaging: general technique (arXiv 2404.02241, 2306.03241); no world-model test found.

# Tavily pass, 4 Nov 2026 (replaces "Tavily was not connected" above)
## Most important new paper: Events, Not Pixels, arXiv 2610.29435, 21 Oct 2026, preprint, full text read
https://arxiv.org/html/2610.29435v1
Method: replace imagined transitions with real ones and measure the drop in imagined-return error, against a budget-matched random patch.
Main numbers, medians over 44 Atari-100k pairs, H 60: event patch removes 70%, largest LPIPS patch 15%, lift +43.7 vs -0.8; only 16% of LPIPS picks are on events.
DIAMOND rows, q = coverage, Ev / Non / Rnd / lift: Boxing q 19.6: 12 / 72 / 19 / -7. Qbert q 25.3: 46 / 38 / 27 / +19. CrazyClimber q 38.2: 54 / 33 / 33 / +20. Krull q 58.5: 71 / 15 / 60 / +11. No Assault row in the table text.
Boxing is an exception under their detector; under DIAMOND's own reward head it is event-dominated.
Limits: oracle patches need real frames, so this is a diagnostic. Planning only, no agent training. Their "repair" swaps a deterministic model for a diffusion model.
Consequence: LPIPS was the wrong target for our label and repair tests. A9 frame repair no better than random fits their finding.
## Neighbours
- EAWM, ICLR 2026, arXiv 2601.19336: event prediction during world-model training, +13% on Atari 100K. Changes training, not imagination at test time.
- IDM, NeurIPS 2021, search snippet of the PDF: keeping only the trajectory evaluator to reweight imagined trajectories performed "basically similar to Dreamer". Warning for scoring alone.
- Probabilistic Dreaming, arXiv 2603.04715, ICLR 2026 workshop, partial text: pruning by learned value performed poorly.
- DreamLedger, arXiv 2608.23863: snippet only, PDF fetch failed, says ensemble disagreement truncates rollouts in model-based RL. Not read.
## Open gap, as far as these searches show (not proof)
A label-free, free self-check that finds imagined return errors at run time in a pixel diffusion model, then acts on them while the agent learns.

# paper-lookup pass, 6 Nov 2026
Name check for "SAVER-WM": arXiv API title search failed through Tavily (fetch error). OpenAlex top 10 of 4883 fuzzy matches: no exact "SAVER-WM", nothing in ML (read). Weak check: only 10 results read, arXiv not searched. Repeat at S24.
