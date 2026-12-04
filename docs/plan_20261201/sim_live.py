"""Finish dates from the live queue (4 Dec 2026). Reads docs/queue.txt, docs/workers/*.cur and each run's saved epoch; no scores.
Epochs per hour: dG 5.2, Averaged/random 10.5 (measured 26 Nov - 4 Dec); More imagination 7 and the 1.9-2.0x arms 5.2 are assumed.
Assumes no outage and 1 h lost per 3-day worker restart. GPU scenarios: 7 lanes (group member busy) and 11 (he is not), from 7 Dec."""
import datetime as dt, glob, heapq, json, os, re
P = "/nfs-stor/zhiqiang.shen/khaled_work/diamond_repro_20261019"
NOW = dt.datetime.now(); NEW = ("Amidar", "BattleZone", "Frostbite", "KungFuMaster")

def rate(it):
    if "+SAVER" not in it: return 10.5
    l = int(it.split(":")[1])
    if 80 <= l <= 84: return 7.0
    if 100 <= l <= 104 or 110 <= l <= 119 or l < 30: return 5.2
    return 10.5

def left(it):
    g, s = it.split(":"); d = f"{P}/runs/{g.replace('+SAVER', '').lower()}{'_saver' if '+SAVER' in g else ''}_seed{s}/checkpoints/info_for_import_script.json"
    ep = int(re.search(r'"epoch": *(\d+)', open(d).read()).group(1)) if os.path.exists(d) else 0
    return max(0, 1000 - ep)

def hours(it): h = left(it) / rate(it); return h + int(h // 72)

run = [open(c).read().strip() for c in sorted(glob.glob(P + "/docs/workers/*.cur"))]
queue = [l.strip() for l in open(P + "/docs/queue.txt") if l.strip()]
print(f"now {NOW:%d %b %H:%M}: {len(run)} running, {len(queue)} queued")
for late in (7, 11):
    done, ev, q = {}, [], list(queue)
    for i, it in enumerate(run): heapq.heappush(ev, (NOW + dt.timedelta(hours=hours(it)), i, it))
    n = len(run); t7 = dt.datetime(2026, 12, 7, 12)
    for k in range(late - n): heapq.heappush(ev, (NOW + dt.timedelta(hours=12) if n + k < 7 else t7, 100 + k, None))
    c = 1000
    while ev:
        t, _, it = heapq.heappop(ev)
        if it: done[it] = t
        if q:
            nx = q.pop(0); c += 1
            if t > dt.datetime(2027, 1, 3, 23, 59): continue
            heapq.heappush(ev, (t + dt.timedelta(hours=hours(nx)), c, nx))
    def rep(name, f):
        xs = [done[k] for k in done if f(k)]; tot = len([k for k in run + queue if f(k)]); cut = dt.datetime(2027, 1, 10, 23, 59)
        print(f"  {late:2d} GPUs | {name:28s} last {max(xs):%d %b %H:%M} | over by 10 Jan: {sum(x <= cut for x in xs)}/{tot}" if xs else f"  {late} GPUs | {name}: none")
    lab = lambda k: int(k.split(":")[1])
    rep("Qbert main test", lambda k: k.startswith("Qbert+") and (30 <= lab(k) <= 39 or 100 <= lab(k) <= 134))
    rep("Krull", lambda k: k.startswith("Krull+"))
    rep("More imagination", lambda k: k.startswith("Qbert+") and 80 <= lab(k) <= 84)
    rep("4 new games", lambda k: k.split("+")[0] in NEW)
    rep("rivals 40-54", lambda k: k.startswith("Qbert+") and 40 <= lab(k) <= 54)
    rep("regeneration follow-ups 0-29", lambda k: k.startswith("Qbert+") and lab(k) < 30)
