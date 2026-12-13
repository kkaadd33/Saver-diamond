# Team-meeting deck v2 (more detail), 11 Dec 2026. Facts from docs/drafts/group_teams_20261209.md (checked text) and the \pending list of paper/overleaf/main.tex.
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
text(s, 0.9, 2.3, 11.5, 1.6, ["Can Diffusion World Models Verify Their Own Imagination?"], size=40, color=BLUE, bold=True)
text(s, 0.9, 4.0, 11.5, 2.0, ["Label-Free Checking and Repair of Imagined Rollouts for Model-Based RL", "Progress and plan for ICML 2027", "Khaled, with Alek  ·  11 December 2026"], size=24, color=GREY)
s.notes_slide.notes_text_frame.text = "Hi everyone. This is an update on the world-model paper for ICML. I will go through where we are, what we did, the results, what is running now, and then the plan and the paper draft."

# 2 where we are
slide("Where we are", [
    "Our check flags the steps where the world model's imagination is unreliable",
    "It passed an offline test fixed in advance on Qbert, and Krull repeated it",
    "Game score on Qbert: our method has the highest average, but the spread between runs is large and the lead over the two controls is not statistically clear",
    "Krull is running as the second score test"],
    "Four things to remember. Our check flags the steps where the world model's imagination is unreliable. That is the detector part: it passed an offline test we fixed in advance on Qbert, and Krull repeated it.\n\n"
    "On game score, our method has the highest average on Qbert. But the runs vary a lot, so its lead over the two controls is not statistically clear.\n\n"
    "Krull is running now as the second score test.", size=26)

# 3 terms
slide("Terms I will use", [
    "Quick tests (offline): take trained models and measure how wrong their imagined futures are. Hours to a few days",
    "Training runs (online): train a new agent from scratch and give the game score. Several days each",
    "Error: for each imagined step, the gap between the return the agent learns from in imagination and the same return from the real game",
    "Two controls: weight averaging alone (no step skipped), and random skipping",
    "Fixed in advance: written down and dated before we had seen any of the numbers",
    "Exploratory: not one of those tests. It decides nothing and is not a claim by itself"],
    "A few terms first, so the results are clear.\n\n"
    "Quick tests, or offline tests, take models that are already trained and measure how wrong their imagined futures are. They take hours to a few days. Training runs, or online, train a new agent from scratch and give the game score. Each one takes several days.\n\n"
    "Error is, for each imagined step, the gap between the return the agent learns from in imagination and the same return computed from the real game. We have the real one because the world model imagines from new real episodes with the same actions.\n\n"
    "We have two controls. Weight averaging alone, where the agent learns from a world model whose weights are an average of its recent checkpoints and no step is skipped. And random skipping, where random steps are skipped instead of the flagged ones.\n\n"
    "Fixed in advance means written down and dated before we had seen any of the numbers. Exploratory means it is not one of those tests. It decides nothing and is not a claim by itself.", size=21)

# 4 what we did
slide("What we did", [
    "Reproduced DIAMOND",
    "Finished the main Qbert test: all 27 new training runs (of 40 planned) that started before our cut-off date, plus 5 reproduced DIAMOND runs",
    "Krull offline test: done and passed",
    "Error analysis on all 26 Atari 100k games",
    "Short test: our code with the method off trains bit-for-bit like the official DIAMOND code",
    "The Qbert result is in the paper draft"],
    "What is finished. I reproduced DIAMOND. The main Qbert test is done: all 27 new training runs that started before the cut-off date we had set, plus the 5 reproduced DIAMOND runs. We had planned 40.\n\n"
    "The Krull offline test is done and passed. The error analysis covers all 26 Atari 100k games.\n\n"
    "In a short test, our code with the method switched off trains bit for bit like the official DIAMOND code. That argues against the code as a cause of differences between the Qbert groups. And the Qbert result is already in the paper draft.")

# 5 method
slide("The method", [
    "The world model imagines the same future twice: with its current weights, and with an average of its recent weights",
    "Flagged steps: the 31% of steps in each batch where the two disagree most on the return",
    "The agent leaves the flagged steps out of its learning",
    "31% was picked among four rates on a first block of Qbert data, before the test data existed",
    "No labels, no extra network. Cost: twice the world-model calls in imagination"],
    "The method. The world model imagines the same future twice. Once with its current weights, and once with an average of its recent weights. That average is over its recently saved checkpoints, with newer ones weighted more.\n\n"
    "Then we look at where the two disagree most on the return. The 31% of steps in each batch with the largest disagreement are the flagged steps, and the agent leaves them out of its learning.\n\n"
    "We picked 31% among four rates on a first block of Qbert data, before the test data existed. We train no extra network, but imagination needs twice the world-model calls.")

# 6 where the check runs / what changed
slide("When the check runs, and what changed from the first version", [
    "The check runs at world-model inference: while the world model imagines, with no labels and no trained extra network",
    "The agent only uses imagination while it learns, so the check runs during agent training, not when the trained agent plays",
    "First version: scored each imagined frame from the model's own denoising steps, and regenerated the flagged frames",
    "Current version: compares two copies of the model, and the agent skips the flagged steps"],
    "As in our original idea, the check runs at world-model inference. That means while the world model imagines, with no labels and no trained extra network. The agent only uses imagination while it learns, so the check runs during agent training, not when the trained agent plays.\n\n"
    "Both the signal and the fix changed. The first version scored each imagined frame from the model's own denoising steps and regenerated the flagged frames. The current version compares two copies of the model and has the agent skip the flagged steps.")

# 7 offline main
s = slide("Results, quick tests (offline): the check picks out bad steps", None,
    "Now the results, starting with the quick tests.\n\n"
    "When the flagged steps are left out, the average error of the remaining steps is about 50% lower on Qbert, 28% on Krull and 25% on Boxing than the error with weight averaging and no skipping. This holds for each of the 5 reproduced DIAMOND models on every game. Leaving out random steps barely changes the error.\n\n"
    "We fixed the Qbert test in advance and it passed. Krull repeated it. Boxing was an extra check.\n\n"
    "The second row is an exploratory re-analysis. A little over half of the steps the check flags are among the worst 31% of steps by error. A random pick gets 31%.")
table(s, [["", "Qbert", "Krull", "Boxing"],
          ["Error of the kept steps, vs weight averaging with no skipping", "about -50%", "about -28%", "about -25%"],
          ["Flagged steps that are among the worst 31% by error (random pick: 31%)", "56%", "52.5%", "53%"],
          ["Status", "fixed in advance, passed", "repeated it", "extra check"]], 0.8, 1.6, 11.7, 2.8, size=19)
text(s, 0.8, 4.8, 11.8, 2.3, [
    "Holds for each of the 5 reproduced DIAMOND models on every game",
    "Leaving out random steps barely changes the error",
    "Second row is an exploratory re-analysis"], size=22, bullet=True)

# 8 offline 26 games + caveat
slide("Results, quick tests (offline): 26 games, and one caveat", [
    "DIAMOND's released models, all 26 games: imagination errors concentrate at reward steps in 17 games",
    "A related check (same model run twice with different random noise) beats a random pick in 23 of 26 games. Exploratory",
    "It is not our check: a released model has no weight average",
    "Caveat: the numbers so far count only the steps we keep",
    "Counting all steps: skipping makes the Qbert error about 10% worse, no better than random skipping. On Krull and Boxing it helps a little (about 4% and 9%)",
    "26 games, all steps: related check about 1% lower error in the median game; random skipping 0%"],
    "We also looked at all 26 games, using DIAMOND's released models. Imagination errors concentrate at reward steps, meaning steps where the real game gives a reward, in 17 games. A related check, which runs the same model twice with different random noise, beats a random pick in 23 games. It is not our check, because a released model has no weight average. This analysis is exploratory.\n\n"
    "One caveat on all these numbers. They count only the steps we keep. We can also count the error on all steps. A skipped step is then charged the error of the agent's own value estimate, because the agent learns nothing there. On this count, skipping makes the Qbert error about 10% worse. That is no better than skipping random steps. On Krull and Boxing it helps a little, about 4% and 9%. Across the 26 games the related check lowers the error by about 1% in the median game, and random skipping by 0%.\n\n"
    "So the check tells us where the errors are. Whether skipping them helps is a question for the game score.", size=21)

# 9 online table
s = slide("Results, training runs (online): Qbert game score", None,
    "Now the training runs on Qbert. Each run's final agent plays 100 test episodes of the real game. Our method averages 6,350, weight averaging alone 6,028, random skipping 4,757, and reproduced DIAMOND 4,368. Random skipping has 7 runs because only 7 of its 10 planned runs had started by the cut-off.\n\n"
    "We fixed two comparisons in advance: against weight averaging, where we are 322 points ahead, and against random skipping, where we are 1,593 points ahead. Neither passed. Our runs ranged from 587 to 13,010, far more than I had planned for, so both intervals include zero.")
table(s, [["Method", "Runs", "Average score", "vs reproduced DIAMOND"],
          ["Ours (skip flagged steps)", "10", "6,350", "+45%"],
          ["Weight averaging alone", "10", "6,028", "+38%"],
          ["Random skipping", "7", "4,757", "+9%"],
          ["Reproduced DIAMOND", "5", "4,368", "baseline"]], 0.8, 1.6, 11.7, 2.6)
text(s, 0.8, 4.5, 11.8, 2.7, [
    "Score: each run's final agent plays 100 test episodes of the real game",
    "Fixed in advance: ours vs weight averaging (+322 points) and vs random skipping (+1,593 points). Neither passed",
    "Our runs ranged from 587 to 13,010, so both intervals include zero"], size=22, bullet=True)

# 10 online reading
s = slide("Reading the Qbert score honestly", None,
    "How to read this. The top run lifts our average. Without it our method would be at about 5,600, about 420 points below weight averaging. Without its lowest run it would be at about 6,990.\n\n"
    "Our method is 45% above reproduced DIAMOND. That interval also includes zero, our method needs twice the world-model calls in imagination, and weight averaging alone is already 38% above reproduced DIAMOND.\n\n"
    "I also averaged each run's last 11 saved checkpoints, which rests on 11 times more test episodes per run. The order stays the same. On this score our method is 51% above reproduced DIAMOND, with a 95% interval from plus 5 to plus 97%. The gaps to the two controls still include zero. I computed this score after seeing the result, so it is exploratory.")
text(s, 0.8, 1.6, 11.8, 2.6, [
    "The top run lifts our average: without it about 5,600, about 420 points below weight averaging. Without the lowest run: about 6,990",
    "+45% vs reproduced DIAMOND also includes zero; we use twice the world-model calls; weight averaging alone is already +38%"], size=22, bullet=True)
table(s, [["Last 11 checkpoints (exploratory)", "Ours", "Weight averaging", "Random skipping", "Reproduced DIAMOND"],
          ["Average score", "6,757", "5,819", "4,792", "4,471"]], 0.8, 4.3, 11.7, 1.1, size=18)
text(s, 0.8, 5.7, 11.8, 1.5, [
    "Ours vs reproduced DIAMOND: +51%, 95% interval +5% to +97%. Gaps to the two controls still include zero"], size=22, bullet=True)

# 11 side results
slide("Two side results", [
    "First version of the method (regenerates flagged steps): 12% above reproduced DIAMOND on Qbert, 5 runs each, not statistically clear",
    "Letting the agent plan with the world model while it plays: lowered the score in all four versions we tried, so we stopped that idea"],
    "Two side results. The first version of the method, which regenerates flagged steps, scored 12% above reproduced DIAMOND on Qbert. That is 5 runs each and not statistically clear.\n\n"
    "We also tried letting the agent plan with the world model while it plays. That lowered the score in all four versions we tried, so we stopped that idea.", size=26)

# 12 now
slide("What we are doing now", [
    "Krull score test: 5 runs per method, 6 of 15 runs finished (count of 9 Dec)",
    "Next in the queue: Amidar, 3 runs each of our method and of weight averaging",
    "DIAMOND on Qbert with the same extra compute as our method: 7 of 10 runs finished, goes into the paper",
    "Writing the paper draft"],
    "What is running. Krull is the same score test on a second game, 5 runs per method. When I last counted on 9 December, 6 of its 15 runs were finished. After Krull comes Amidar, the first extra game, with 3 runs each of our method and of weight averaging.\n\n"
    "There is also a separate set of runs, DIAMOND on Qbert with the same extra compute as our method. 7 of 10 are finished and they go into the paper. The paper draft is being written in parallel.", size=26)

# 13 plan
s = slide("Plan", None,
    "The plan. We have had some issues with the GPU cluster, so the draft and run dates come with a latest date.\n\n"
    "Complete draft on 16 December, the 18th at the latest, with Krull and the extra games marked as pending. Krull around 27 December, latest 3 January. Amidar around 6 January, latest 10 January.\n\n"
    "So I expect scores on three games, Qbert, Krull and Amidar, not the six we first planned. BattleZone, Frostbite and KungFuMaster will probably not be complete by 10 January. The paper would list them as incomplete, with their run counts.\n\n"
    "Title, abstract and full author list on 14 January, final paper on 22 January. Prof. Shen, your comments on the 16 December draft by 5 January would help most.")
table(s, [["When", "What"],
          ["16 Dec (latest 18 Dec)", "Complete draft, Krull and extra games marked as pending"],
          ["Around 27 Dec (latest 3 Jan)", "Krull, 5 runs per method"],
          ["Around 6 Jan (latest 10 Jan)", "Amidar, 3 runs each of our method and weight averaging"],
          ["14 Jan", "Title, abstract, full author list"],
          ["22 Jan", "Final paper"]], 0.8, 1.6, 11.7, 3.3)
text(s, 0.8, 5.2, 11.8, 2.0, [
    "Expected: scores on 3 games (Qbert, Krull, Amidar), not the 6 first planned",
    "BattleZone, Frostbite, KungFuMaster: probably not complete by 10 Jan, listed as incomplete with their run counts",
    "Comments on the 16 Dec draft by 5 Jan would help most"], size=20, bullet=True)

# 14 paper story
slide("The paper: what it says", [
    "Leads with what the results support: a check that needs no labels and flags unreliable imagined steps",
    "Shown in an offline test fixed in advance on Qbert and repeated on Krull",
    "Supported by an exploratory analysis of a related check on all 26 games (beats a random pick in 23)",
    "Then reports the game-score test on Qbert as it came out",
    "Krull repeats that test: with 5 runs per method it is a second estimate, and by our rule it cannot support a claim by itself",
    "Working title: the one on the first slide. Final wording after the Krull result; ICML allows title changes until 22 January"],
    "What the paper says. It leads with what the results support: a check that needs no labels and flags unreliable imagined steps. We show it in an offline test fixed in advance on Qbert and repeated on Krull. An exploratory analysis of a related check on all 26 games supports it.\n\n"
    "The paper then reports the game-score test on Qbert as it came out. The Krull score test repeats that test on a second game. With 5 runs per method it gives a second estimate, and by the rule we set in advance it cannot support a claim by itself.\n\n"
    "The title on the first slide is a working title. The final wording comes after the Krull result. ICML allows title changes until 22 January.", size=22)

# 15 overleaf
slide("The Overleaf draft: where it is and what is next", [
    "In the draft now: the Qbert result and the working title",
    "14 items still marked as open",
    "Open: full related-work pass, every citation to be checked against the paper itself",
    "Open: per-run tables and the appendix; the baselines table",
    "Open: standard Atari metrics and learning curves for the Qbert methods",
    "Open: Krull and the extra games, when their runs are over",
    "First thing to do now: compile the draft"],
    "The Overleaf draft. It has the Qbert result and the working title. 14 items are still marked as open.\n\n"
    "The main ones: the related work, with every citation checked against the paper itself. The per-run tables and the appendix. The baselines table. The standard Atari metrics and learning curves for the Qbert methods. And the Krull and extra-game numbers when their runs are over.\n\n"
    "It also has not been compiled yet, so that is the first thing to do.\n\n"
    "That is where we are. Happy to take questions.", size=23)

prs.save("/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/docs/slides_20261211/team_meeting_20261211_detailed.pptx")
print("saved", len(prs.slides._sldIdLst), "slides")
