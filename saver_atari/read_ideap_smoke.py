"""A4.19.4 one read of the Idea P smoke (exploratory). Kill if (a) mean(P) - mean(N) < -10% of mean(N), paired by agent and seed,
or (b) projected cost of 100 episodes per agent (5 agents) is above 12 GPU-h for any arm. Prints every arm, chooses nothing else."""
import json, random, sys
from pathlib import Path
D = Path(__file__).parent / "out" / "ideap_smoke"
arms = ["N", "P", "PD", "T", "R"]
R = {a: {g: json.loads((D / f"agent{g}_{a}.json").read_text()) for g in range(5)} for a in arms}
for a in arms:
    for g in range(5):
        assert R[a][g]["seeds"] == R["N"][g]["seeds"], (a, g)
mean = lambda xs: sum(xs) / len(xs)
def allret(a): return [r for g in range(5) for r in R[a][g]["returns"]]
def boot(a, b, n=10000, seed=20261201):
    rng = random.Random(seed); out = []
    for _ in range(n):
        gs = [rng.randrange(5) for _ in range(5)]; d = []
        for g in gs:
            ia = [rng.randrange(4) for _ in range(4)]
            d += [R[a][g]["returns"][i] - R[b][g]["returns"][i] for i in ia]
        out.append(mean(d))
    out.sort(); return out[int(0.025 * n)], out[int(0.975 * n)]
mN = mean(allret("N"))
print(f"Qbert game score, 20 episodes per arm (5 agents x 4 seeds, paired). N mean {mN:.1f}")
for a in arms:
    m = mean(allret(a)); cap = sum(sum(R[a][g]["capped"]) for g in range(5))
    sec = sum(R[a][g]["seconds"] for g in range(5)); eps = 20
    gpu_h_100 = sec / eps * 100 * 5 / 3600
    line = f"{a:3s} mean {m:8.1f} ({100 * (m - mN) / mN:+.1f}% of N)  capped {cap}  {sec / eps:.0f} s/episode  projected 100 ep/agent: {gpu_h_100:.1f} GPU-h"
    if a != "N":
        lo, hi = boot(a, "N"); line += f"  {a}-N 95% [{lo:+.0f}, {hi:+.0f}]"
    print(line)
for a, b in [("PD", "T"), ("PD", "R"), ("PD", "P")]:
    lo, hi = boot(a, b); print(f"{a}-{b}: {mean(allret(a)) - mean(allret(b)):+.1f} points, 95% [{lo:+.0f}, {hi:+.0f}] (exploratory)")
kill_a = mean(allret("P")) - mN < -0.10 * mN
kill_b = any(sum(R[a][g]["seconds"] for g in range(5)) / 20 * 500 / 3600 > 12 for a in arms)
print(f"Rule (a) P-N below -10% of N: {kill_a}; rule (b) any arm above 12 GPU-h: {kill_b}; verdict: {'KILL' if (kill_a or kill_b) else 'CONTINUE (new amendment for the 100-episode block)'}")
