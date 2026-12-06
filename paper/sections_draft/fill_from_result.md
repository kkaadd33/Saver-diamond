# Fill paper/sections_draft/results_templates.tex from saver_atari/RESULT_a4.md

Written 6 Dec 2026 while every A4 score was blinded (RESULT_a4.md, logs/, wandb/, runs/ not opened). The line formats below
come from saver_atari/gate_a4.py lines 106-115 (fmt, report) and 186-203 (what it writes). Score sources allowed: RESULT_a4.md,
RESULT_qbert.md, the E1 job output. Never logs/, wandb/ or runs/. Login node: Read/Write/grep only; anything computed goes
through sbatch. Expected effort: about 2-3 h for one person, plus the checks in step 9.

## Step 1. Confirm the one read
- `grep -n 'G5/G6 read once' docs/RUNS.md` gives exactly one line (written by job_read_a4.sh).
- RESULT_a4.md line 3 names the job id and commit; copy both into the RUNS.md line for this paper update (step 8).

## Step 2. Sanity (stop and report if any fails)
- Line 3: `reproduced DIAMOND mean 4367.7` (same as RESULT_qbert.md line 9 and main.tex Table repro).
- Line 8: `| DIAMOND 3 steps (reproduced) | 5 | 4367.7 | 376.3 |`.
- Line 4: `Started / over per arm: dG mask 10 / a; Averaged 10 / b; Random mask 7 / c` (started counts fixed by A4.16.1).
- Line 3 `drops [...]`: every dropped label has a RUNS.md line with `listed drop: Qbert label <k>` (A4.20.3).

## Step 3. Pick the outcome from the bold verdicts on line 14 (`- G5 (`) and line 15 (`- G6 (`)

| Printed verdict (after `**`) | Table cell for `G5_verdict` / `G6_verdict` | Counts as a pass |
|---|---|---|
| `PASS (Holm step 1)` / `PASS (Holm step 2)` | Pass (step 1) / Pass (step 2) | yes |
| `not shown` | Not shown | no |
| `not shown (too few final scores, A3.5/A4.20)` | Not shown (too few runs) | no |
| `not shown (fewer than 2 final scores)` | Not shown (too few runs) | no |
| `underpowered, not shown` | Not shown (underpowered) | no (cannot occur: 10 and 10 started) |
| `exploratory: shown at one-sided 0.0125` / `exploratory: not shown` (G6 only) | Exploratory, shown / Exploratory, not shown | no |

- G5 pass and G6 pass: **O1** (blocks O1-*).
- G5 pass, G6 no pass: **O4a** (blocks O4-*, first variant in every KEEP ONE).
- G6 pass, G5 no pass: **O4b** (blocks O4-*, second variant).
- Neither passes: **O5** (blocks O5-*). An exploratory G6 is not a gate pass (A4.11.3, A4.20.2): O5 plus sentence X-expl.
- Record the row in docs/RUNS.md and docs/TODO.md the same day (DECISION_TREE.md section 4; deadline 15 Dec).

## Step 4. Replace every placeholder (57)

Copy numbers exactly as printed; never recompute. Raw values keep their sign and one decimal, in math mode (`$+535.2$`,
`$-131.6$`); means and SDs print unsigned. `*_pct` takes the signed number without the % sign (the template adds `\%`).
p values keep 4 decimals. Every % in RESULT_a4.md is of the reproduced DIAMOND mean (line 3). Line numbers assume every arm has
at least 2 final scores; if an arm row is missing from the table, lines after 8 move up by one, so match the anchor text.

Printed formats (gate_a4.py):
- L14/L15: `- G5 (na vs nb over): difference D (D%), Welch 95% [LO (LO%), HI (HI%)], 97.5% [LO (LO%), HI (HI%)], df F, one-sided p P: **VERDICT**`
- L18/L19: `- NAME (na vs nb): D (D%), Welch 95% [LO, HI], df F (report-only)` (interval in points only)
- L22/L23: `- G5: exact permutation one-sided p P; with resume count as covariate: C [LO, HI]` or `... covariate: not estimable`

| Placeholder | RESULT_a4.md line | Anchor | Field |
|---|---|---|---|
| `n_dG` | 4 | `Started / over per arm:` | number after `dG mask 10 / ` |
| `n_avg` | 4 | same | number after `Averaged 10 / ` |
| `n_rand` | 4 | same | number after `Random mask 7 / ` |
| `ref_mean` | 3 | `reproduced DIAMOND mean` | the number (must be 4367.7) |
| `ref_sd` | 8 | `\| DIAMOND 3 steps (reproduced) \|` | 4th cell (must be 376.3) |
| `dG_mean` | 9 | `\| dG mask \|` | 3rd cell |
| `dG_sd` | 9 | same | 4th cell |
| `avg_mean` | 10 | `\| Averaged \|` | 3rd cell |
| `avg_sd` | 10 | same | 4th cell |
| `rand_mean` | 11 | `\| Random mask \|` | 3rd cell |
| `rand_sd` | 11 | same | 4th cell |
| `G5_diff` | 14 | `- G5 (` | D after `difference` |
| `G5_diff_pct` | 14 | same | the (D%) after it |
| `G5_lo95` | 14 | same | first number in `Welch 95% [` |
| `G5_lo95_pct` | 14 | same | its (%) |
| `G5_hi95` | 14 | same | second number in `Welch 95% [` |
| `G5_hi95_pct` | 14 | same | its (%); also the E3 bound |
| `G5_lo975` | 14 | same | first number in `97.5% [` |
| `G5_lo975_pct` | 14 | same | its (%) |
| `G5_hi975` | 14 | same | second number in `97.5% [` |
| `G5_hi975_pct` | 14 | same | its (%) |
| `G5_p` | 14 | same | after `one-sided p` |
| `G5_verdict` | 14 | same | bold verdict, mapped by the step 3 table |
| `G5_step` | 14 | same | k in `PASS (Holm step k)`; pass only |
| `G6_diff` | 15 | `- G6 (` | D after `difference` |
| `G6_diff_pct` | 15 | same | the (D%) after it |
| `G6_lo95` | 15 | same | first number in `Welch 95% [` |
| `G6_lo95_pct` | 15 | same | its (%) |
| `G6_hi95` | 15 | same | second number in `Welch 95% [` |
| `G6_hi95_pct` | 15 | same | its (%); also the E3 bound |
| `G6_lo975` | 15 | same | first number in `97.5% [` |
| `G6_lo975_pct` | 15 | same | its (%) |
| `G6_hi975` | 15 | same | second number in `97.5% [` |
| `G6_hi975_pct` | 15 | same | its (%) |
| `G6_p` | 15 | same | after `one-sided p` |
| `G6_verdict` | 15 | same | bold verdict, mapped by the step 3 table |
| `G6_step` | 15 | same | k in `PASS (Holm step k)`; pass only |
| `dGvD_diff` | 18 | `- dG mask minus reproduced DIAMOND 3 steps (` | first number |
| `dGvD_diff_pct` | 18 | same | its (%) |
| `dGvD_lo` | 18 | same | first number in `Welch 95% [` |
| `dGvD_hi` | 18 | same | second number in `Welch 95% [` |
| `RvA_diff` | 19 | `- Random mask minus Averaged (` | first number |
| `RvA_diff_pct` | 19 | same | its (%) |
| `RvA_lo` | 19 | same | first number in `Welch 95% [` |
| `RvA_hi` | 19 | same | second number in `Welch 95% [` |
| `G5_perm_p` | 22 | `- G5: exact permutation one-sided p` | the p |
| `G5_cov` | 22 | same | C after `covariate:` (`not estimable`: write n.e. and drop the brackets) |
| `G5_cov_lo` | 22 | same | first number in `[` |
| `G5_cov_hi` | 22 | same | second number in `[` |
| `G6_perm_p` | 23 | `- G6: exact permutation one-sided p` | the p |
| `G6_cov` | 23 | same | C after `covariate:` |
| `G6_cov_lo` | 23 | same | first number in `[` |
| `G6_cov_hi` | 23 | same | second number in `[` |
| `E1_diff` | none | E1 job output (step 6) | Averaged minus reproduced DIAMOND, points |
| `E1_diff_pct` | none | same | as % of 4367.7 |
| `E1_lo` | none | same | Welch 95% lower end |
| `E1_hi` | none | same | Welch 95% upper end |

## Step 5. Keep one sentence wherever `% KEEP ONE` appears; add X sentences when their condition holds
- S3 (sensitivity): the Holm level is 0.0125 for the gate with the smaller Welch p (or a lone gate) and 0.025 for the other.
  A gate agrees when "permutation p <= its level" and "resume-adjusted lower end > 0" each match whether it passed (n.e. counts
  as agreeing). Both agree: first sentence. Otherwise: second sentence, naming the gate(s).
- RvA and E1 variants: chosen by the signs of `RvA_lo`/`RvA_hi` and `E1_lo`/`E1_hi` (above 0, includes 0, below 0).
- X-harm: a gate's `hi95` < 0. Also rewrite the O5 abstract and O5 contribution clause "gains above X% ... unlikely" for that
  gate as "the $d_G$ skip scored lower than the [control] (95% interval below 0, exploratory)".
- X-near-1: the first-step gate has 0.0125 < p <= 0.025. X-near-2: the second gate has p <= 0.025 but step 1 failed.
- X-few: verdict `not shown (too few final scores, ...)` (8 runs for dG/Averaged, 6 for random). X-expl: G6 `exploratory: ...`.

## Step 6. E1 job (not printed by gate_a4.py)
E1 (DECISION_TREE.md section 2) is Averaged minus reproduced DIAMOND, Welch 95%, points and (%). Inputs: the 10 Averaged values
(labels 30-39; 130-134 never started, A4.16.1) from the per-run table of RESULT_a4.md (rows `| Averaged | <label> |`, column
final_return_mean), and the 5 reproduced values on RESULT_qbert.md line 9 (4538.5, 4935.0, 4271.5, 4038.5, 4055.0). Use the
same formula as gate_a4.py `welch()` (lines 46-52). Run it as a short sbatch job, record job id, command and output in
docs/RUNS.md, label it exploratory (A4.9 E1). If it is not done in time, replace the E1 sentence with
`\pending{E1: averaged model minus DIAMOND}`; do not compute it by hand.

## Step 7. Paste into paper/overleaf/main.tex (line numbers as of 6 Dec; match the anchor if lines moved)
First save a copy as main.tex.bak_v11, as for v1-v10. Do not copy the `\providecommand{\VAL}` line or any `%` comment.

| Block | Place in main.tex | Action |
|---|---|---|
| O?-ABSTRACT | lines 82-83, `\pending{agent-score result of the pre-registered Qbert test` | replace (lines 71-81 stay) |
| O?-CONTRIB | lines 117-118, item `(5) A pre-registered, blinded agent-score test on Qbert` and `\pending{final contribution list` | replace |
| S2 | lines 357-358, `\textbf{Skip repair with $d_G$ (running).}` | replace |
| O?-AGENT, then any X sentence | after S2 | insert |
| S1 (table), then S3 | lines 359-360, `\pending{agent-score table (game score` | replace |
| (lines 361-365, Krull and report-only arms) | unchanged | keep |
| S4 | after line 372, `... three games do not show that the gain tracks localisation.` | insert |
| O?-DISC | lines 375-376, `\pending{discussion of the agent results` | replace |
| O?-CONCL | lines 381-384, from `Our results suggest that the return gap` to `\pending{final conclusion` | replace |

## Step 8. Consistency sweep, same day
- Limitations (main.tex 387-388) says "a lower target error has not yet been shown to raise agent score". O1: change to "a score
  gain is shown on Qbert only, and whether it comes through the lower target error is not tested". O4/O5: keep.
- Introduction (101-107), Figure 1 caption, Method (191-196): no result claim may contradict the chosen outcome.
- Title, O4/O5 only: decide whether "Repair" still fits before the 14 Jan abstract deadline.
- docs/RUNS.md: one line for this paper update (outcome row, blocks used, RESULT_a4.md job and commit, E1 job id).
  docs/TODO.md, docs/plan_20261127/PUBLICATION_AUDIT.md and any message or slide to Prof. Shen (skill write-and-check).

## Step 9. Checks before anyone reads the draft
1. `grep -n 'VAL{' paper/overleaf/main.tex` and `grep -n 'KEEP ONE' paper/overleaf/main.tex` print nothing.
2. `grep -n -i -E 'works|better|no effect|matched compute|significant|prove' paper/overleaf/main.tex`: each hit is justified
   (O1 may say "raised"; no outcome says "works" or "no effect").
3. Every sentence with a Qbert score result has 2.0$\times$ in it or in the sentence next to it.
4. Skills, in this order (DECISION_TREE.md section 3): result-to-claim on RESULT_a4.md, kill-argument on the draft,
   paper-claim-audit, then write-and-check with two fresh checkers.
5. Later reads update the same places: Krull K5/K6 (about 18 Dec), G7 (about 18-20 Dec), four games (about 30 Dec), G8 with
   G2/G3 (about 3-5 Jan).
