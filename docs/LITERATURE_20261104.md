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
- DreamLedger, arXiv 2608.23863: CORRECTED 8 Nov (S26). Not a rival. The 4 Nov snippet was wrong. Abstract read 8 Nov (arXiv API, v4): it logs world-model predictions as claims, settles them against real execution, and refuses a prediction when its credit falls below a threshold; navigation, manipulation, Franka robot deployment. RI reached the same verdict from part of the PDF (MASTER_PLAN.md line 770).
## Open gap, as far as these searches show (not proof)
A label-free, free self-check that finds imagined return errors at run time in a pixel diffusion model, then acts on them while the agent learns.

# paper-lookup pass, 6 Nov 2026
Name check for "SAVER-WM": arXiv API title search failed through Tavily (fetch error). OpenAlex top 10 of 4883 fuzzy matches: no exact "SAVER-WM", nothing in ML (read). Weak check: only 10 results read, arXiv not searched. Repeat at S24.

## S26 re-search, 8-9 Nov 2026
Exploratory literature pass, not a result. Run 8 Nov 2026, file last written 23:50:41 GST (file mtime; start time not recorded; the earlier "about 23:45-00:30" was wrong, corrected 9 Nov) by a sub-agent for S26 (MASTER_PLAN.md line 285).
Tool: Tavily was NOT used. The claude.ai Tavily connector needs OAuth sign-in in this session, which a sub-agent cannot do.
Fallback: WebFetch on the arXiv API, arxiv.org/html, ar5iv and jmlr.org, plus WebSearch. Tavily 429s: 0 (no Tavily calls).
openreview.net pages (forum, pdf, api2) all returned a browser check, so no openreview page was read.
Depth: F full text (method and results sections), A abstract (arXiv API), S search-result snippet only.
WebFetch answers through a small model, so "F" here means that model read the full page and answered set questions; numbers below are as it quoted them.

### Queries run (arXiv API unless noted; newest first)
1. abs "world model" AND diffusion AND (verif* OR rejection OR regenerat* OR resampl*): 16 hits, no rival.
2. abs DIAMOND AND "world model" (proxy for work citing DIAMOND; no citation index reachable): 10 hits, no rival.
3. abs "world model" AND (test-time scaling OR test-time adaptation OR inference-time scaling OR best-of-N): 30 of 32 read, no agent-in-imagination paper; 2609.13257 and 2605.28230 kept.
4. abs diffusion AND (self-verif* OR self-consistency OR self-evaluat*) AND (world model OR RL OR model-based): 19 hits, 2605.08638 kept.
5. abs "world model" AND (model soup* OR weight averaging OR checkpoint averaging OR EMA): 6 hits, none averages world-model weights to check rollouts.
6. abs (imagined rollouts OR imagination) AND (hallucinat* OR regenerat* OR rejection sampling OR resampl* OR model error) AND "world model": 4 hits (Density-Guided, GIRL, Pre-VLA 2605.22446, 2609.33336), none regenerates.
7. abs "diffusion world model*" AND (uncertainty OR reliab* OR trust OR hallucinat*): 3 hits, none trains an agent with it.
8. abs "Atari 100k", newest 30 of 43: only Events, Not Pixels (already in file) touches imagined-rollout repair.
9. abs diffusion AND "inference-time scaling" AND verifier/self-verif*/likelihood AND noise: 7 hits, 2605.19317 kept; BxKtDd0pY8 not on arXiv under that title.
10. WebSearch for BxKtDd0pY8, CRLA (cYksYKbf6K), DiffRS and M2AC venues.

### Rows
| Paper | Venue | What it does | Difference to SAVER | Depth |
|---|---|---|---|---|
| Diffusion Models as Intrinsic Distribution Estimators for Self-Verifying Inference-Time Scaling, openreview BxKtDd0pY8 | ICLR 2026 per the search summary, not confirmed on openreview (browser check) | The diffusion model checks its own samples at intermediate denoising steps, using the distance between the injected noise and the model output as a likelihood proxy. No external verifier. Image quality | Same family as M1: a label-free check from the denoising path, used to spend compute at sampling time. Images only, no world model, no agent, no regeneration of a flagged frame inside imagination as far as the snippet shows. Weakens "the check is new" further; it does not touch the agent-score claim | UNVERIFIED, no page fetched (WebSearch summary only; title, venue and abstract not confirmed). Keep off slides until read with paper-lookup/Tavily |
| Proprio, arXiv 2605.28230, 27 May 2026 | none listed | A frozen video generator scores the physical plausibility of its own outputs from its flow residual under latent perturbations, then refines by best-of-N. Physics-IQ, VideoPhy2-hard, TurboWan2.2 | Label-free self-score plus regeneration in a video diffusion model, no extra trained network. Closest to our mechanism. No action conditioning, no RL agent, no game score | A |
| WorldCache, arXiv 2603.06331, 6 Mar 2026 | page lists "ICML" only as a keyword; venue not confirmed | Curvature score from the backbone's last three outputs across denoising steps (acceleration norm over squared velocity norm) groups tokens; stable ones are cached, a drift signal triggers full compute. HunyuanVoyager-13B and Aether-5B, image-to-world video. Up to 3.7x speedup (3.65x on Voyager, 288.6 s vs 1053.7 s, Table 1) | Confirms the score comes from the denoising path, like M1. It spends LESS compute where the path is smooth; we spend MORE where it is unstable. No agent, no regeneration | F |
| Diffusion Rejection Sampling (DiffRS), arXiv 2405.17880 | ICML 2024, PMLR 235 (mlanthology.org listing via search, S) | At each step, accept with a likelihood-ratio probability estimated by a trained time-dependent discriminator; on reject, re-noise one step and retest, depth varies per sample, restart from the prior after K tries. CIFAR-10 35 to 64.06 NFE; ImageNet, SD v1.5 | Needs an extra trained discriminator (we need none). Images only, no world model, no agent | F |
| M2AC, Trust the Model When It Is Confident, arXiv 2010.04893 | NeurIPS 2020 (neurips.cc poster 18801 via search, S) | Ensemble of K probabilistic models; one-vs-rest KL disagreement; keeps only the least uncertain fraction w of rollout samples, reward penalty alpha 0.001 times u; optional hard stop. SAC on MuJoCo; about 5x fewer samples than model-free | Ensemble = extra trained networks; masks and does not regenerate; state-based MuJoCo, no pixels, Atari or diffusion | F (ar5iv) |
| CRLA, Qian et al., openreview cYksYKbf6K | unknown | Per MASTER_PLAN.md line 118: truncates when rare actions are likely, Atari100k on DreamerV3 | Not re-read. openreview browser check; two WebSearch queries did not find it. Row stays at the old snippet | UNVERIFIED, no page fetched (old snippet copied from MASTER_PLAN l118; no arXiv id), read FAILED 8 Nov |
| World Model Anomaly Detection with a Latent Linear Prior (LP-DreamerV3), Ikram, Zhao, Pan, Lamb, Liu, openreview VLIzLK3CfR | TMLR 2026 (jmlr.org BibTeX read) | Per the search snippet: anomaly detection in the world model with a latent linear prior; rejects some value updates; normalized human mean +9%, median +6% over DreamerV3 on Atari100k | NEW. Closest on the agent side: flags imagined states and rejects value updates on Atari100k. Latent DreamerV3, rejects and does not regenerate; whether the prior is an extra trained part is unknown | S (method not read; openreview PDF blocked) |
| Sampling headroom is not selection gain, arXiv 2609.13257, 6 Sep 2026 | none listed, 33 pages | Compute-value audit of test-time sampling for video world models: on 192 Physics-IQ scenes larger pools raise oracle quality, but the selectors tested fail to capture it | Warning paper, same as G3 and 2512.05809: random or uniform compute may match a selector. Cite it as the bar we must clear | A |
| Iterative Partial Refinement, arXiv 2605.19317 | ICLR 2026 workshop (AI with Recursive Self-Improvement) | Verifier-free: re-noises and regenerates subsets of regions given the rest; MNIST Sudoku valid rate 55.8% to 75.0% | Regeneration without a check; no world model, no agent | A |
| KeyStone, Geometry Guided Self-Consistency, arXiv 2605.08638 | none listed | Samples K diffusion action chunks, clusters, returns the medoid of the largest cluster, no extra model; up to +13.3% task success | Self-consistency over actions of a policy, not frames of a world model; no RL in imagination | A |
| Density-Guided Bootstrap Boundaries, arXiv 2610.41022 | already in MASTER_PLAN rivals | Re-found by query 6; truncates and gates, does not repair | No change | A |
| RolloutFaith, arXiv 2609.36843, 29 Sep 2026 | none listed | Audits internal edits to DIAMOND, DreamerV3, STORM over later rollouts; Crafter, Cartpole, CoinRun; proposes Delayed LoReFT | Edits DIAMOND internals with trained interventions for prediction fidelity, not agent score; no check-and-regenerate | A |
| Pre-VLA, arXiv 2605.22446 | none listed | Learned verifier, trained on safety and advantage targets, scores action chunks before execution or imagination and resamples low ones; LIBERO | Trained verifier, resamples actions not frames | A |
| Test-time adaptation of world models: 2610.35636, 2609.21740, 2606.32026, 2512.04341 | none checked | Update world-model weights online (planning-goal term, residual adapters, one gradient step per MPC replan, Bayesian posterior over models offline) | Change weights for planning or offline RL; SAVER changes no world-model weights. Covers Prof. Shen's test-time adaptation question: no overlap found | A |
| Weight or checkpoint averaging in world models | n/a | Query 5: no paper averages world-model checkpoints (EMA, soups) to check or improve imagined rollouts | Gap unchanged from 4 Nov (2404.02241 is images) | A |
| DreamLedger, arXiv 2608.23863 | none listed, v4 | Execution-settled credit gates robot predictions at deployment | Not a rival; line 36 above corrected | A |

### Scoop-risk verdict (exploratory)
Fix the framing, no scoop found. No paper found does label-free check plus regeneration inside an action-conditioned pixel diffusion world model to raise RL agent score.
Ranked risk: (1) LP-DreamerV3, TMLR 2026: same goal and benchmark (Atari100k agent score), rejects rather than regenerates; must be read before 13 Nov. (2) Proprio 2605.28230 and BxKtDd0pY8 (BxKtDd0pY8 unverified, no page fetched): same label-free self-check plus regeneration in diffusion, no agent; they make "no extra network" and "denoising-path check" prior art. (3) WorldCache: same signal, opposite use. (4) 2609.13257: a reviewer will cite it against any selector; G3 already tests this.
Consequence: the claim must rest on agent score at matched compute (G1-G3), exactly as MASTER_PLAN Section 2 says. Cite LP-DreamerV3, Proprio, WorldCache and 2609.13257; BxKtDd0pY8 only after its page is read.
Limits: Tavily not used; openreview unreadable; CRLA and LP-DreamerV3 methods unread; one pass, 9 arXiv queries, not exhaustive. Repeat on 1 Dec with Tavily signed in.

### Name verdict
arXiv title search, 8 Nov (queries: ti DreamCheck OR VeriDream OR ReDream OR Redraft OR "SAVER-WM"; ti Loupe; ti SAVE AND topic words), plus one WebSearch.
| Name | Clashes found | Verdict |
|---|---|---|
| DreamCheck | 0 arXiv titles; WebSearch found no paper. Earlier note (MASTER_PLAN): a Spanish company uses the name | Clear in ML. Use it |
| SAVER-WM | 0 arXiv titles (also 0 in the 6 Nov OpenAlex top 10) | Clear, but still sounds like SAVeR (ACL 2026). Backup |
| VeriDream | 0 arXiv titles, 0 WebSearch | Clear. Second backup |
| ReDream | 0 arXiv titles, 0 WebSearch | Clear, but close to "Dream" brand noise |
| Redraft | ReDraft, arXiv 2609.16639 (continual VLLM post-training, Sep 2026); SELF-REDRAFT, arXiv 2511.02854 (test-time scaling, code) | Taken. Drop |
| Loupe | 6 systems named Loupe (e.g. 2506.16819 image forgery detection, 2508.16663 ViT module); none in diffusion, WM or RL | Crowded. Drop |
| SAVE | SAVE, arXiv 2305.18670: diffusion video editing | Taken in diffusion. Drop |
Recommendation for Prof. Shen on 13 Nov: DreamCheck, backup SAVER-WM or VeriDream. Not checked: trademarks, GitHub, non-arXiv venues.

### S26 follow-up, 9 Nov 2026 00:50 GST (main session, Tavily signed in; paper-lookup)
| Paper | Source read | What it does | Meaning for our claim |
|---|---|---|---|
| LP-DreamerV3, "World Model Anomaly Detection with a Latent Linear Prior", Ikram, Zhao, Pan, Lamb, Liu, TMLR Aug 2026 (pp. 1-24, SCOPUS 105049013996) | READ: abstract (researchportal.hkust.edu.hk) and code README (github.com/zarifikram/lp-dreamer). openreview VLIzLK3CfR fetch failed | Adds a consistency loss so DreamerV3 latents follow a learned linear map W (h_t ~ W h_{t-1}, K=32 look-ahead); flags imagined transitions with z > 1.645 and zeroes the critic loss on them. Atari100k: human-normalised mean +9% over DreamerV3 with < 90% of value updates | Closest rival on the agent side: same benchmark, same goal (stop the agent learning from bad imagined states), flag-then-act inside imagination. Differences: latent model, adds a training loss and a learned matrix, and it REJECTS instead of regenerating. Expect a reviewer to ask for a "flag-and-mask" arm (our check plus zeroed critic loss, about 1.0x calls) next to SAVER. Not in A3; any such arm needs a dated amendment and Prof. Shen. |
| BxKtDd0pY8, "Diffusion Models as Intrinsic Distribution Estimators for Self-Verifying Inference-Time Scaling", H. Song et al. | SNIPPET only (Tavily search snippet of the openreview page: "Self-Verify, a diffusion sampling framework that enhances output quality through inference-time scaling without external verifiers"). openreview forum and pdf fetch failed; not on arXiv under this title (arXiv API ti: query failed) | Label-free self-check of diffusion samples for inference-time scaling | Venue still unconfirmed. Do not put on a slide or cite until the page is read. |
| CRLA, openreview cYksYKbf6K | Not found (one Tavily search, no hit) | unknown | Still UNVERIFIED; keep off slides. |
Limits: 4 Tavily searches/extracts, 0 errors 429; openreview pages blocked through Tavily too.

## 9 Nov 2026: rival search for A16 dG mask (two-model return disagreement), paper-lookup via Tavily, pages read by a sub-agent
Verdict: partially covered, not scooped. Mask shape = M2AC; signal close to STEVE. Delta left: return-space disagreement from a FREE
second model (weight average of the same model's recent checkpoints, no trained ensemble), hard mask of actor+critic loss in pixel diffusion imagination.
- M2AC, Pan, He, Tu, He, NeurIPS 2020, https://arxiv.org/abs/2010.04893 (abstract + Alg. 2): keeps only the lowest-uncertainty fraction w of model transitions, One-vs-Rest disagreement over K trained dynamics models; reward penalty. Closest mask.
- STEVE, Buckman, Hafner, Tucker, Brevdo, Lee, https://arxiv.org/abs/1807.01675 (venue per arXiv comment "NeurIPS ... pp. 8224-8234"; year not confirmed on proceedings page): weights horizons of value targets by inverse ensemble variance. Closest signal; no masking.
- LP-DreamerV3, README https://github.com/zarifikram/lp-dreamer ("TMLR '26", venue/authors unconfirmed): zeroes critic loss on z > 1.645 latent anomalies, single model.
- WIMLE, Aghabozorgi et al., ICLR 2026 (arXiv comment), https://arxiv.org/abs/2602.14351: soft confidence weights from ensemble disagreement.
- MACURA, Frauenknecht et al., ICML 2024, https://proceedings.mlr.press/v235/frauenknecht24a.html: uncertainty-adaptive rollout length (mechanism detail unverified). Infoprop https://arxiv.org/abs/2501.16918 (venue unconfirmed).
- MOReL https://arxiv.org/abs/2005.05951 (halt on max pairwise ensemble gap), MOPO https://arxiv.org/abs/2005.13239 (uncertainty reward penalty), both NeurIPS 2020 per arXiv comment; offline RL.
- LucidWM https://arxiv.org/abs/2609.37156, ELVIS https://arxiv.org/abs/2605.04709: preprints, abstracts read; trust-weighted returns / critic-ensemble lambda.
- Not checked: COPlanner (rate limit). OpenReview blocked.
Reviewer risk: "M2AC's mask with STEVE's signal". Novelty must rest on the free averaged-copy second model + an agent-score result.
