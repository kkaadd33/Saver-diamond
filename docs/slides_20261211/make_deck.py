# Team-meeting deck, 11 Dec 2026. Facts from docs/drafts/group_teams_20261209.md (checked text) and paper/overleaf/main.tex \pending list.
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

DARK = RGBColor(0x1A, 0x1A, 0x1A); GREY = RGBColor(0x55, 0x55, 0x55); BLUE = RGBColor(0x1F, 0x4E, 0x79)
prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)

def text(slide, x, y, w, h, lines, size=24, color=DARK, bold=False, bullet=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = ("•  " + line) if bullet else line
        r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = "Calibri"
        p.space_after = Pt(14)

def slide(title, bullets=None, notes="", size=26):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    text(s, 0.7, 0.45, 12, 1.0, [title], size=36, color=BLUE, bold=True)
    if bullets: text(s, 0.8, 1.7, 11.8, 5.3, bullets, size=size, bullet=True)
    s.notes_slide.notes_text_frame.text = notes
    return s

def table(s, rows, x, y, w, h, size=20):
    t = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h)).table
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = val
            for p in c.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size); r.font.name = "Calibri"; r.font.bold = (i == 0)
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
            c.fill.solid(); c.fill.fore_color.rgb = BLUE if i == 0 else RGBColor(0xFF, 0xFF, 0xFF)

N = {}
N[1] = "Hi everyone. This is a short update on the world-model paper for ICML. I will go through where we are, what we did, what is running now, and then the plan and the paper draft."
N[2] = ("Three things to remember. First, our check works as a detector. It finds the steps where the world model's imagination is unreliable. We fixed that test in advance on Qbert, it passed, and Krull repeated it.\n\n"
        "Second, the game score. Our method has the highest average on Qbert. But the runs vary a lot, so the lead over the two controls is not statistically clear.\n\n"
        "Third, Krull is running now as the second score test.")
N[3] = ("What is finished. I reproduced DIAMOND. The main Qbert test is done: 27 new training runs plus the 5 reproduced DIAMOND runs. We planned 40 and 27 started before our cut-off date.\n\n"
        "The error analysis covers all 26 Atari 100k games. In a short test, our code with the method switched off trains bit for bit like the official DIAMOND code. And the Qbert result is already in the paper draft.")
N[4] = ("The method in one picture. The world model imagines the same future twice. Once with its current weights, once with an average of its recent weights. Where the two disagree most on the return, we flag the step. The agent leaves the flagged steps, 31% of each batch, out of its learning.\n\n"
        "No labels and no extra network. The cost is that imagination needs twice the world-model calls. The check runs while the world model imagines, so during agent training, not when the trained agent plays.")
N[5] = ("These are the quick tests on trained models, the offline ones. Error means the gap between the return the agent learns from in imagination and the same return from the real game.\n\n"
        "When we leave out the flagged steps, the error of the remaining steps drops by about 50% on Qbert, 28% on Krull and 25% on Boxing, compared with weight averaging and no skipping. Qbert was fixed in advance and passed. Krull repeated it. Boxing was an extra check.\n\n"
        "A little over half of the flagged steps are among the worst 31% by error. A random pick gets 31%. That part is exploratory. And on DIAMOND's released models, a related check beats a random pick in 23 of the 26 games.\n\n"
        "One caveat. These numbers count only the steps we keep. If we count all steps, skipping makes the Qbert error about 10% worse, and helps a little on Krull and Boxing. So the check tells us where the errors are. Whether skipping helps is a question for the game score.")
N[6] = ("Now the training runs on Qbert, the online part. Each run's final agent plays 100 test episodes. Our method averages 6,350, weight averaging alone 6,028, random skipping 4,757, and reproduced DIAMOND 4,368.\n\n"
        "We fixed two comparisons in advance, against weight averaging and against random skipping. Neither passed. Our runs ranged from 587 to 13,010, much more than I planned for, so both intervals include zero. The top run lifts our average.\n\n"
        "Our method is 45% above reproduced DIAMOND, but that interval also includes zero, we use twice the world-model calls, and weight averaging alone is already 38% above.\n\n"
        "I also averaged each run's last 11 checkpoints. The order stays the same, and there our method is 51% above reproduced DIAMOND with an interval from plus 5 to plus 97%. I computed that after seeing the result, so it is exploratory.")
N[7] = ("What is running. Krull is the same score test on a second game, 5 runs per method. When I last counted on 9 December, 6 of its 15 runs were finished. After Krull comes Amidar, the first extra game.\n\n"
        "There is also a separate set of DIAMOND runs on Qbert with the same extra compute as our method. 7 of 10 are finished and they go into the paper. And the paper draft is being written in parallel.")
N[8] = ("The plan. We have had some issues with the GPU cluster, so the run dates come with a latest date.\n\n"
        "Complete draft on 16 December, the 18th at the latest. Krull around 27 December, latest 3 January. Amidar around 6 January, latest 10 January. So I expect scores on three games, Qbert, Krull and Amidar, not the six we first planned. The other three will probably not be complete and the paper would list them as incomplete.\n\n"
        "Title, abstract and author list on 14 January, final paper on 22 January. Prof. Shen, your comments on the 16 December draft by 5 January would help most.")
N[9] = ("The paper leads with what the results support: a check that needs no labels and flags unreliable imagined steps. Then it reports the Qbert score test as it came out, and Krull as a second estimate.\n\n"
        "The Overleaf draft has the Qbert result and the working title. 14 items are still marked as open. The main ones: the related work with every citation checked, the per-run tables and appendix, the baselines table, the standard Atari metrics and learning curves, and the Krull and extra-game numbers when they arrive. It also has not been compiled yet, so that is the first thing to do.\n\n"
        "That is where we are. Happy to take questions.")

s = prs.slides.add_slide(prs.slide_layouts[6])
text(s, 0.9, 2.3, 11.5, 1.6, ["Can Diffusion World Models Verify Their Own Imagination?"], size=40, color=BLUE, bold=True)
text(s, 0.9, 4.3, 11.5, 1.2, ["Progress and plan for ICML 2027", "Khaled, with Alek  ·  11 December 2026"], size=24, color=GREY)
s.notes_slide.notes_text_frame.text = N[1]

slide("Where we are", [
    "Our check finds unreliable imagined steps: passed a test fixed in advance on Qbert, repeated on Krull",
    "Game score on Qbert: our method has the highest average, but the lead over the controls is not statistically clear",
    "Krull is running as the second score test"], N[2], size=28)

slide("What we did", [
    "Reproduced DIAMOND",
    "Finished the main Qbert test: 27 new training runs + 5 reproduced DIAMOND runs",
    "Error analysis on all 26 Atari 100k games",
    "Short test: our code with the method off trains bit-for-bit like official DIAMOND",
    "Qbert result is in the paper draft"], N[3])

slide("The method", [
    "The world model imagines the same future twice: current weights vs an average of its recent weights",
    "Steps where the two disagree most on the return are flagged",
    "The agent skips the flagged steps when it learns: the 31% of steps in each batch where the two disagree most",
    "No labels, no extra network. Cost: 2x world-model calls in imagination"], N[4])

s = slide("Results, quick tests (offline): the check picks out bad steps", None, N[5])
table(s, [["", "Qbert", "Krull", "Boxing"],
          ["Error of kept steps vs weight averaging", "about -50%", "about -28%", "about -25%"],
          ["Flagged steps among the worst 31% (chance 31%)", "56%", "52.5%", "53%"]], 0.8, 1.7, 11.7, 2.0)
text(s, 0.8, 4.1, 11.8, 3.0, [
    "26 games (released models): a related check beats a random pick in 23",
    "Caveat: counting all steps, skipping makes the Qbert error about 10% worse; small gain on Krull and Boxing (about 4% and 9%)"], size=22, bullet=True)

s = slide("Results, training runs (online): Qbert game score", None, N[6])
table(s, [["Method", "Runs", "Average score", "vs reproduced DIAMOND"],
          ["Ours (skip flagged steps)", "10", "6,350", "+45%"],
          ["Weight averaging alone", "10", "6,028", "+38%"],
          ["Random skipping", "7", "4,757", "+9%"],
          ["Reproduced DIAMOND", "5", "4,368", "baseline"]], 0.8, 1.7, 11.7, 2.6)
text(s, 0.8, 4.6, 11.8, 2.6, [
    "Score = average over 100 test episodes of the real game. Our runs ranged from 587 to 13,010",
    "The two comparisons fixed in advance did not pass: both intervals include zero",
    "Last 11 checkpoints (exploratory): ours +51% vs reproduced DIAMOND, 95% interval +5% to +97%"], size=22, bullet=True)

slide("What we are doing now", [
    "Krull score test: 5 runs per method, 6 of 15 runs finished (count of 9 Dec)",
    "Next game in the queue: Amidar",
    "DIAMOND on Qbert with the same extra compute: 7 of 10 runs finished",
    "Writing the paper draft"], N[7], size=28)

s = slide("Plan", None, N[8])
table(s, [["When", "What"],
          ["16 Dec (latest 18 Dec)", "Complete draft, Krull and extra games marked as pending"],
          ["Around 27 Dec (latest 3 Jan)", "Krull, 5 runs per method"],
          ["Around 6 Jan (latest 10 Jan)", "Amidar, 3 runs each of our method and weight averaging"],
          ["14 Jan", "Title, abstract, full author list"],
          ["22 Jan", "Final paper"]], 0.8, 1.7, 11.7, 3.4)
text(s, 0.8, 5.5, 11.8, 1.6, [
    "Expected: scores on 3 games (Qbert, Krull, Amidar), not the 6 first planned",
    "Comments on the 16 Dec draft by 5 Jan would help most"], size=22, bullet=True)

slide("The paper (Overleaf): where it is and what is next", [
    "Leads with the check; reports the Qbert score test as it came out; Krull is a second estimate",
    "In the draft now: Qbert result, working title",
    "Still open (14 items): related work with checked citations, per-run tables and appendix, baselines table, standard Atari metrics and learning curves",
    "First thing to do: compile the draft",
    "Then: fill in Krull and the extra games when they arrive"], N[9], size=24)

prs.save("/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019/docs/slides_20261211/team_meeting_20261211.pptx")
print("saved", len(prs.slides._sldIdLst), "slides")
