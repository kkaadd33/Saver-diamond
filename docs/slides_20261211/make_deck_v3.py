# Team-meeting deck v3 (technical register, no glossary; facts from docs/CLAIMS.md rows), 11 Dec 2026. Facts from docs/drafts/group_teams_20261209.md (checked text) and the \pending list of paper/overleaf/main.tex.
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

DARK = RGBColor(0x1A, 0x1A, 0x1A); GREY = RGBColor(0x55, 0x55, 0x55); BLUE = RGBColor(0x1F, 0x4E, 0x79); WHITE = RGBColor(0xFF, 0xFF, 0xFF)
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)

def text(slide, x, y, w, h, lines, size=24, color=DARK, bold=False, bullet=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = ("•  " + line) if bullet else line
        r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = "Calibri"
        p.space_after = Pt(12)

def slide(title, bullets=None, notes="", size=24):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.7, 0.4, 12, 1.0, [title], size=34, color=BLUE, bold=True)
    if bullets: text(s, 0.8, 1.6, 11.8, 5.5, bullets, size=size, bullet=True)
    s.notes_slide.notes_text_frame.text = notes
    return s

def table(s, rows, x, y, w, h, size=20):
    t = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h)).table
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = val
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size); r.font.name = "Calibri"; r.font.bold = (i == 0); r.font.color.rgb = WHITE if i == 0 else DARK
            c.fill.solid(); c.fill.fore_color.rgb = BLUE if i == 0 else WHITE

# 1 title
s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.9, 2.2, 11.5, 1.6, ["Can Diffusion World Models Verify Their Own Imagination?"], size=40, color=BLUE, bold=True)
text(s, 0.9, 4.0, 11.5, 2.0, ["Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL", "Status and plan for ICML 2027", "Khaled, with Alek  ·  11 December 2026"], size=24, color=GREY)
s.notes_slide.notes_text_frame.text = ("This is the status of the DIAMOND paper for ICML 2027. I will start with the one-slide summary, then the method as it stands now, the offline and online results on Qbert with their intervals, what is running, and the plan up to 22 January. I will finish with the state of the Overleaf draft and what has to be written next.")

# 2 summary
slide("Summary", [
    "Label-free disagreement signal d_G flags unreliable imagined steps: pre-registered offline test passed on Qbert (kept-step error -50.9% vs weight averaging), replicated on Krull (-28.5%)",
    "Agent score on Qbert (pre-registered test; 10, 10, 7 and 5 runs): ours 6,350 vs weight averaging 6,028 vs random mask 4,757 vs reproduced DIAMOND 4,368",
    "Both pre-registered comparisons not shown: +322 points [-2,215, +2,860] and +1,593 points [-910, +4,097]",
    "Krull agent test is running (6 of 15 runs over on 9 Dec); Amidar is next",
    "Paper leads with the check; the score test is reported as it came out"],
    "The summary. The detection result is solid. Our disagreement signal passed the pre-registered offline test on Qbert, where the error of the kept steps is 50.9% lower than with weight averaging alone, and the same frozen rule replicated on Krull with 28.5%.\n\n"
    "The agent-score result is not there yet. On Qbert our arm has the highest mean, 6,350 against 6,028 for weight averaging, 4,757 for the random mask and 4,368 for reproduced DIAMOND. But neither of the two pre-registered comparisons is shown. Against weight averaging the difference is 322 points with a 95% interval from about minus 2,200 to plus 2,900. Against the random mask it is 1,593 points, from minus 910 to plus 4,100.\n\n"
    "Krull is running as the second agent test, and Amidar follows. Because of this, the paper leads with the check and reports the score test as it came out.", size=22)

# 3 method
slide("Method: d_G mask", [
    "Two imagined rollouts from the same frames and actions: current denoiser A, and W = recency-weighted average of its own saved checkpoints (weights 0.8^(age/5), up to 12 checkpoints)",
    "Signal per step: d_G(k) = | G^A_k - G^W_k |, the disagreement of the two imagined returns",
    "Mask: the top 31% of steps per batch (149 of 32 x 15 = 480) get no actor and no critic loss",
    "31% picked once on a DEV block of Qbert (rates 2, 5, 10, 31%; 17 eligible of 88 combinations), frozen before the test data existed",
    "Cost: 2.0x denoiser calls in imagination vs 1.0x for the controls; no extra network trained",
    "Controls: weight averaging alone (imagine with W, no mask) and a random 31% mask"],
    "The method as it runs now. For every imagination batch we roll out twice from the same starting frames with the same actions. One rollout uses the current denoiser, the other uses a weight average of the model's own saved checkpoints. That average is recency-weighted, 0.8 to the power of age over 5 epochs, over up to 12 checkpoints, and it needs no extra training.\n\n"
    "The signal is the absolute difference between the two imagined returns at each step. In each batch of 32 sequences of 15 steps we mask the 31% of steps with the largest difference, 149 of 480, in both the actor and the critic loss.\n\n"
    "The 31% rate was picked once on a development block of Qbert, among four rates and by a rule written beforehand, and it was frozen before the test data existed. No other rate was run in training.\n\n"
    "The cost is twice the denoiser calls during imagination. The two controls are weight averaging alone, which imagines with the averaged model and masks nothing, and a random mask at the same 31%. Both controls run at normal cost. One point to keep in mind: the signal uses the critic's values, so it depends on the critic.", size=21)

# 4 history
slide("What changed from the first version (SAVER)", [
    "Same idea: a check at world-model inference, label-free, no trained extra network. It runs during agent training, not at play time",
    "SAVER v1: per-frame score from the denoiser's own sampling steps; flagged frames regenerated. Agent test: +12.3% vs reproduced DIAMOND [-285, +1,356] points, 5 vs 5 runs, not shown",
    "Now: signal = return disagreement between two copies of the model; fix = mask in the actor-critic loss",
    "Planning at play time with the world model: all four variants lowered the Qbert score (-31.9% to -70.5% of the no-planning score, 20 episodes each, exploratory); stopped by its pre-set rule"],
    "How we got here. The idea has not changed: check the world model's own imagination at inference, with no labels and no trained extra network. Since the agent only imagines while it learns, the check runs during agent training and not when the trained agent plays.\n\n"
    "The first version, SAVER, scored each imagined frame from the denoiser's own sampling steps and regenerated the flagged frames. Its agent test on Qbert gave plus 12.3% over reproduced DIAMOND with 5 runs per arm, and the interval includes zero, so it was not shown. One run carried much of that gain.\n\n"
    "The current version changes both parts. The signal is the return disagreement between two copies of the model, and the fix is a mask in the actor-critic loss.\n\n"
    "We also tried planning with the world model at play time. All four variants lowered the Qbert score, between 32 and 71% of the no-planning score, in a small exploratory test of 20 episodes per variant. The pre-set kill rule stopped that direction.", size=21)

# 5 offline table
s = slide("Offline: kept-step error of the imagined return", None,
    "The offline results. The metric is the error of the imagined return on the steps that are kept, as a percentage of the error with weight averaging and no mask. For the rows against a random or position mask, the base is that mask's own kept-step error. The data are fresh real episodes, replayed through the 5 reproduced DIAMOND models per game.\n\n"
    "On Qbert, the pre-registered test: minus 50.9% against weight averaging, with an interval from minus 66 to minus 37. Against a random mask it is minus 49.8%, and against a mask by position in the rollout minus 48.2%. All three passed.\n\n"
    "On Krull, with the rule frozen from Qbert: minus 28.5%, interval minus 37 to minus 21, and a second block gave minus 25.0%. Boxing was declared in advance to decide nothing. It goes the same way, minus 25.3%, with a wide interval.\n\n"
    "The drop appears in each of the 5 models on every game. A random mask changes the kept-step error by 2% at most.\n\n"
    "The last row is an exploratory re-score: the precision of the mask against the worst 31% of steps by error. It is 0.56 on Qbert, 0.525 on Krull and 0.53 on Boxing, where chance is about 0.31.")
table(s, [["", "Qbert (pre-registered)", "Krull (replication)", "Boxing (report-only)"],
          ["d_G mask vs weight averaging", "-50.9% [-66.3, -37.2]", "-28.5% [-36.9, -20.6]", "-25.3% [-54.6, -11.5]"],
          ["d_G mask vs random mask", "-49.8% [-65.3, -36.0]", "-28.9% [-37.0, -20.6]", ""],
          ["Random mask vs weight averaging (exploratory)", "-2.1% [-4.6, +0.3]", "+0.5% [-1.1, +2.0]", "-0.2% [-1.4, +0.9]"],
          ["Precision at 31% (chance about 0.31), exploratory", "0.564 [0.505, 0.621]", "0.525 [0.491, 0.558]", "0.532 [0.417, 0.652]"]], 0.6, 1.6, 12.1, 3.2, size=17)
text(s, 0.8, 5.1, 11.8, 2.0, [
    "Fresh real episodes, 5 reproduced DIAMOND models per game; the drop holds in 5 of 5 models on each game",
    "Krull second block: -25.0% [-29.6, -20.6]. Qbert vs a position-only mask: -48.2% [-64.5, -33.7]"], size=20, bullet=True)

# 6 offline caveats
s = slide("Offline: charged error and the 26 games (exploratory)", None,
    "Two exploratory analyses that put the offline result in context.\n\n"
    "First, the charged error. The kept-step metric ignores the masked steps. If we count all steps and charge each masked step the error of the critic's own value, the picture changes. On Qbert the mask raises the error by 10.4%, and the random mask raises it by 6.5%, so we are not better than random there. On Krull it lowers the error by 3.9% and on Boxing by 9.2%. On Qbert even an oracle that masks the truly worst 31% gains only 0.6% on this count. So on Qbert there was little to gain from masking under this accounting. The charge itself is an assumption about what a masked step costs.\n\n"
    "Second, the 26 games. On DIAMOND's released checkpoints there is no weight average, so we used a related signal: the same model run twice with different noise. Errors concentrate at reward steps in 17 of the 26 games, with a median ratio of 1.52. The related signal beats a random mask on kept-step error in 23 games, is worse in MsPacman, and is unclear in Frostbite and KungFuMaster. Under the charged count its median gain is 1.1%, against 8.8% for the oracle.\n\n"
    "My reading: the signal locates the errors. Whether masking them helps the agent has to be answered by the score.")
table(s, [["Charged error, all steps (masked step charged |V - T|)", "Qbert", "Krull", "Boxing"],
          ["d_G mask", "+10.4% [+1.0, +18.0]", "-3.9% [-6.4, -1.2]", "-9.2% [-12.7, -6.0]"],
          ["Random mask", "+6.5% [+3.0, +9.3]", "-2.1%", "-3.1%"]], 0.6, 1.6, 12.1, 1.7, size=18)
text(s, 0.8, 3.6, 11.8, 3.6, [
    "Qbert: even an oracle mask of the worst 31% gives only -0.6% on this count",
    "26 games, released checkpoints, signal d_N (one model, two noise draws; no weight average exists there)",
    "Error concentrates at reward steps in 17 of 26 games (median ratio 1.52)",
    "d_N beats a random mask on kept-step error in 23 of 26 (worse in MsPacman; unclear in Frostbite, KungFuMaster)",
    "Charged, median game: d_N -1.1%, random 0.0%, oracle -8.8%"], size=20, bullet=True)

# 7 online
s = slide("Online: Qbert agent score (final checkpoint, 100 episodes)", None,
    "The agent test on Qbert. Final checkpoint, 100 test episodes per run. Our arm 6,350, weight averaging 6,028, random mask 4,757, reproduced DIAMOND 4,368. The random-mask arm has 7 runs because only 7 of its 10 had started by the pre-registered cut-off. In total 27 of the 40 planned runs started.\n\n"
    "The two pre-registered comparisons. Against weight averaging: plus 322 points, interval minus 2,215 to plus 2,860, one-sided p 0.39. Against the random mask: plus 1,593 points, interval minus 910 to plus 4,097, p 0.09. Neither is shown. Not shown does not mean no effect. The intervals are wide.\n\n"
    "The reason is the spread. The standard deviation across our 10 runs is 3,400 points, and the plan assumed between 376 and 660. Our runs go from 587 to 13,010.\n\n"
    "Against reproduced DIAMOND we are 45% higher, but that interval also includes zero, we use twice the denoiser calls, and weight averaging alone is already 38% higher. One more thing we learned: the random mask is 1,271 points below weight averaging, and that interval excludes zero. This comparison is report-only, not one of the two pre-registered tests.")
table(s, [["Arm", "Runs", "Mean", "SD", "vs reproduced DIAMOND", "Denoiser calls"],
          ["d_G mask (ours)", "10", "6,350", "3,400", "+1,983 pts (+45.4%) [-462, +4,427]", "2.0x"],
          ["Weight averaging", "10", "6,028", "1,419", "+38.0%", "1.0x"],
          ["Random mask", "7", "4,757", "989", "+8.9%", "1.0x"],
          ["Reproduced DIAMOND", "5", "4,368", "376", "baseline", "1.0x"]], 0.6, 1.6, 12.1, 2.6, size=18)
text(s, 0.8, 4.4, 11.8, 2.8, [
    "Pre-registered, ours vs weight averaging: +322 points [-2,215, +2,860], one-sided p = 0.39. Not shown",
    "Pre-registered, ours vs random mask: +1,593 points [-910, +4,097], one-sided p = 0.09. Not shown",
    "Planned SD was 376 to 660; our arm has 3,400 (runs from 587 to 13,010)",
    "Report-only: random mask vs weight averaging: -1,271 points [-2,516, -26]"], size=20, bullet=True)

# 8 online robustness
s = slide("Online: how robust is the Qbert ranking? (post hoc)", None,
    "How much should we trust the ranking? These are all post hoc.\n\n"
    "The top run of our arm scored 13,010. Without it our mean is 5,610, which is 418 below weight averaging. Without our lowest run it is 6,991. The median of our arm is 5,927 and the median of weight averaging is 6,293. So on medians we are behind.\n\n"
    "The last-11 score averages the last 11 saved checkpoints of each run, so 1,100 episodes per run. It was defined after the main read, so it is exploratory and changes no verdict. The order of the arms stays the same. Against reproduced DIAMOND our arm is 51% higher with an interval from plus 5 to plus 97%, the only interval here that excludes zero. Against weight averaging it is plus 21% and against the random mask plus 44%, and both include zero.\n\n"
    "A detail on the lowest run: its final score of 587 is a single-checkpoint snapshot. The same run averages 4,121 over its last 11 checkpoints.\n\n"
    "On the code: with the method switched off, our code trains bit for bit like official DIAMOND in a short CPU test, and weight averaging trains identically on the two code builds the arms used. That argues against a code confound. GPU type and the October baseline runs remain open.")
table(s, [["Last 11 checkpoints", "Ours", "Weight averaging", "Random mask", "Reproduced DIAMOND"],
          ["Mean (1,100 episodes per run)", "6,757", "5,819", "4,792", "4,471"],
          ["Ours minus this arm, % of DIAMOND", "", "+21.0% [-26.4, +68.3]", "+43.9% [-2.4, +90.3]", "+51.1% [+5.1, +97.1]"]], 0.6, 1.6, 12.1, 1.8, size=18)
text(s, 0.8, 3.7, 11.8, 3.5, [
    "Without our top run (13,010): mean 5,610, i.e. 418 below weight averaging. Without our lowest run: 6,991",
    "Medians: ours 5,927, weight averaging 6,293",
    "The lowest run's 587 is one checkpoint; the same run averages 4,121 over its last 11",
    "Code check: method off = official DIAMOND bit-for-bit (3 epochs, CPU, batch 8); weight averaging identical on both code builds"], size=20, bullet=True)

# 9 running
slide("Running now", [
    "Krull agent test, K5/K6: 5 runs per arm, 15 runs, 6 over on 9 Dec. Scores stay blinded until the pre-registered read",
    "By the pre-registered rule, after the Qbert outcome Krull is a second estimate and cannot support a claim by itself",
    "Amidar next: 3 runs each of d_G mask and weight averaging",
    "Equal-compute baseline, DIAMOND with 6 denoising steps (2.0x) on Qbert: 7 of 10 runs over (count of 21 Nov), not read yet, report-only",
    "Paper draft in parallel"],
    "What is running. The Krull agent test has 5 runs per arm, 15 in total, and 6 were over when I counted on 9 December. The scores stay blinded until the pre-registered read.\n\n"
    "I want to be clear about what Krull can do. Under the rule we wrote before the Qbert read, with this Qbert outcome Krull gives a second estimate. With 5 runs per arm it cannot support a claim by itself.\n\n"
    "After Krull, Amidar starts, with 3 runs each of our method and weight averaging.\n\n"
    "There is also the equal-compute baseline on Qbert, DIAMOND with 6 denoising steps, which costs the same 2.0x as our arm. 7 of its 10 runs were over at the last recorded count, on 21 November, and it has not been read. It is report-only. It matters because our arm uses twice the denoiser calls of its controls.", size=23)

# 10 plan
s = slide("Plan to 22 January", None,
    "The plan. We have had some issues with the GPU cluster, so each run date comes with a latest date.\n\n"
    "The complete draft is due on 16 December, the 18th at the latest, with Krull and the extra games marked as pending. Krull should be complete around 27 December, 3 January at the latest. Amidar around 6 January, the 10th at the latest. 10 January is our results cut.\n\n"
    "So I expect agent scores on three games: Qbert, Krull and Amidar. We first planned six. BattleZone, Frostbite and KungFuMaster will probably be incomplete at the cut, and the paper would list them as incomplete with their run counts.\n\n"
    "Title and abstract are due on 14 January and the paper on 22 January. Prof. Shen, comments on the 16 December draft by 5 January would help most.")
table(s, [["When", "What"],
          ["16 Dec (latest 18 Dec)", "Complete draft; Krull and extra games marked as pending"],
          ["Around 27 Dec (latest 3 Jan)", "Krull complete: 5 runs per arm"],
          ["Around 6 Jan (latest 10 Jan)", "Amidar: 3 runs each, d_G mask and weight averaging"],
          ["10 Jan", "Results cut"],
          ["14 Jan / 22 Jan", "Title and abstract / final paper"]], 0.8, 1.6, 11.7, 3.3)
text(s, 0.8, 5.2, 11.8, 2.0, [
    "Agent scores expected on 3 games (Qbert, Krull, Amidar), not 6",
    "BattleZone, Frostbite, KungFuMaster: probably incomplete at the cut; listed as incomplete with run counts",
    "Comments on the 16 Dec draft by 5 Jan would help most"], size=20, bullet=True)

# 11 paper
slide("Paper: framing and the Overleaf draft", [
    "Claim 1: a label-free check that flags unreliable imagined steps (pre-registered on Qbert, replicated on Krull, 26-game exploratory analysis with a related signal)",
    "Then: the pre-registered agent test on Qbert as it came out; Krull as a second estimate",
    "Working title as on slide 1; final wording after the Krull read (ICML allows title changes until 22 Jan)",
    "In the draft now: Qbert result, last-11 paragraph, working title. Not compiled yet",
    "Open (14 items): full related-work pass with verified citations (RAW-Dream, TARL, Events Not Pixels, ...), baselines table, per-run tables and appendix, human-normalised score, IQM and learning curves, Krull and new-game reads",
    "Next: compile, then related work and the baselines table"],
    "The paper. The first claim is the check: a label-free signal that flags unreliable imagined steps, pre-registered on Qbert, replicated on Krull, with an exploratory 26-game analysis of a related signal. After that the paper reports the pre-registered agent test on Qbert as it came out, and Krull as a second estimate.\n\n"
    "The title on the first slide is a working title. Two internal reviews said that 'Repair' overreaches. No score gain is shown, so the final wording waits for the Krull read. ICML lets us change the title until 22 January.\n\n"
    "The Overleaf draft has the Qbert result, the last-11 paragraph and the working title. It has not been compiled yet. 14 items are marked as open. The big ones are the related-work pass with every citation verified, where the closest papers such as RAW-Dream and TARL still have to be added, the baselines table, the per-run tables and the appendix, the standard metrics, meaning human-normalised score, IQM and learning curves, and the Krull and new-game reads.\n\n"
    "The next steps are to compile it, then write the related work and the baselines table. That is the status. Questions?", size=20)

prs.save("/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/docs/slides_20261211/team_meeting_20261211_technical.pptx")
print("saved", len(prs.slides._sldIdLst), "slides")
