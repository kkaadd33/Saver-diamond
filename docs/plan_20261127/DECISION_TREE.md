# Decision tree for the December read (frozen 27 Nov 2026, before any blinded score is read)

Filed by the chief under Khaled's delegation, at Khaled's request ("freeze it", 27 Nov). Pointer and sha256: saver_atari/PLAN_AGENT.md
Amendment A4.9. Purpose: fix now what we do for each outcome, so the December story cannot be chosen after seeing the numbers
(course: Research Design 1 p19, "document consequential design choices", "seek disconfirming evidence"; p17 "claims proportional").

Nothing here changes an arm, label, gate, test, threshold, queue place or blinding rule. Gates are read exactly as pre-registered
(A3: G1-G4; A4.7: G5, G6 with Holm; A4.8: rivals as report-only estimates). Read date: one read when every started A4 label is over
(A4.7.4, est. 9-15 Dec).

## 1. Outcomes and what follows

| Outcome (as pre-registered) | Main claim of the paper | Venue target | Next research step |
|---|---|---|---|
| O1: G5 and G6 pass (dG skip beats Averaged and random skip) | Method: a free disagreement signal finds bad imagined steps, and skipping them raises agent score at matched compute (Qbert) | ICML 2027 main track | Second game for dG skip under a new dated amendment; rivals (A4.8) as the "how is it different" section |
| O2: G2 and G3 pass, O1 does not | Method: check-guided regeneration (SAVER) raises score beyond equal compute and random flags | ICML 2027 main track | CrazyClimber SAVER arms per A3 lane rule; G4 vs Averaged reported as the cheap-baseline caveat |
| O3: O1 and O2 both pass | Both, compared; dG skip vs SAVER as an exploratory estimate | ICML 2027 main track | as O1 |
| O4: G5 passes, G6 does not (or the reverse) | No method claim. Mechanism paper: which part (averaging, removing data, choosing steps) moves score | TMLR or an ICML/ICLR workshop | Explanation checks E1-E4 below decide the follow-up |
| O5 (worst case): no gate passes | No method claim. Honest study: offline gains do not become agent score, and why | TMLR or an ICML/ICLR workshop | Idea P (decision-time use of the check) and E1-E4 |

Wording rule for every outcome: "not shown" when an interval includes 0; never "no effect"; never "works" without a passed gate.

## 2. Explanation checks (exploratory, report-only, fixed now; run at the read, whatever the outcome)
- E1. Does lower imagination error buy score at all? Averaged model (labels 30-39, 130-134) minus reproduced DIAMOND (5 runs), Welch 95%,
  game points and (%). The Averaged model has lower offline return error than DIAMOND (RESULT_a15.md), so this is a built-in
  dose-response check. Not a gate; no multiplicity claim.
- E2. Is the gain from choosing steps or from removing data? G6 (dG skip minus random skip) read beside G5; if both skip arms sit
  together, data removal offsets the cleaning.
- E3. How large could a hidden effect be? For every gate that is not shown, report the upper end of the 95% interval as the bound
  ("any gain is below X%").
- E4. Does the offline effect track reward frequency? Offline dG skip change per game (Qbert, Krull, Boxing; RESULT_a16*.md) beside each
  game's share of reward-event steps (RESULT_a14_krull.md). Descriptive only, 3 games.

## 3. Shared preparation (now, outcome-independent)
- Draft the paper in two versions from one source: "method" (O1-O3) and "study" (O4-O5). Shared: introduction, related work,
  reproduction, offline findings (reward events, dG localisation, frame repair vs weight average), limitations.
- Idea P pilot after the 1 Dec cut, inside the 7-GPU cap (docs/ceiling_card_ideaP_20261120.md); its own dated amendment first.
- Before citing "objective mismatch" (model accuracy is not control performance) in the study version: find and verify the paper
  with paper-lookup. Not cited until verified.
- Verify the current calls (ICML 2027 dates and rules, TMLR, ICLR 2027 workshops) through tavily_extract before choosing.
- After the read: run result-to-claim on the numbers, then kill-argument on the draft, before submission.

## 4. Decision date
15 Dec 2026, or two days after the read if it slips: pick the row in section 1, record it in docs/RUNS.md and docs/TODO.md.
