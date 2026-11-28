"""Finish-date simulation (29 Nov 2026). Event-driven: each lane runs its label to 1000 epochs at the arm's measured rate, then pops
the next queue item. Rates measured from info_for_import_script.json epochs 26 Nov 23:50 -> 29 Nov 01:30 (dG ~5.2 ep/h, Averaged /
random ~10.5 ep/h); More imagination (80-84) has no measured rate: 7 ep/h assumed (sensitivity 6 and 8 printed). Worker 3-day
requeues cost 1 h each (observed 24 Nov: ~1 h). A4 Qbert labels not started by 1 Dec 00:00 are dropped (A4.11.2)."""
import datetime as dt, heapq
T0 = dt.datetime(2026, 11, 29, 1, 32)   # lanes as measured 29 Nov 01:32; A4.17 queue below
H = dt.timedelta(hours=1)
RATE = {'dg': 5.2, 'avg': 10.5, 'rnd': 10.5}

def arm(label):
    l = int(label)
    if 80 <= l <= 84: return 'mi'
    if 100 <= l <= 104 or 110 <= l <= 119: return 'dg'
    if 105 <= l <= 109 or 120 <= l <= 124: return 'rnd'
    return 'avg'

# lane: (job, current item, current epoch, job start time for 3-day requeue)
LANES = [('368722', 'Qbert:113', 652, T0 - dt.timedelta(hours=27.6)), ('407210', 'Qbert:36', 151, T0 - dt.timedelta(hours=28.9)),
         ('407210', 'Qbert:103', 654, T0 - dt.timedelta(hours=28.9)), ('434838', 'Qbert:111', 286, T0 - dt.timedelta(hours=27.6)),
         ('434838', 'Qbert:110', 368, T0 - dt.timedelta(hours=27.6)), ('438699', 'Qbert:35', 761, T0 - dt.timedelta(hours=27.6)),
         ('438707', 'Qbert:114', 231, T0 - dt.timedelta(hours=27.6)), ('438783', 'Qbert:121', 471, T0 - dt.timedelta(hours=27.4)),
         ('438783', 'Qbert:39', 473, T0 - dt.timedelta(hours=27.4))]
PENDING_START = {'443110': dt.datetime(2026, 11, 29, 7, 10)}   # 2-GPU worker, Slurm estimate
RESUME = {'Qbert:112': 68}
KRULL_MI = []
for a, b, c, m in [(100, 30, 105, 80), (101, 31, 106, 81), (102, 32, 107, 82), (103, 33, 108, 83), (104, 34, 109, 84)]:
    KRULL_MI += [f'Krull:{a}', f'Krull:{b}', f'Krull:{c}', f'Qbert:{m}']
NEW = [x for s, a in ((100, 30), (101, 31), (102, 32)) for g in ('Amidar', 'BattleZone', 'Frostbite', 'KungFuMaster') for x in (f'{g}:{s}', f'{g}:{a}')]
QTAIL = ['Qbert:16', 'Qbert:18', 'Qbert:28', 'Qbert:8', 'Qbert:27', 'Qbert:19', 'Qbert:29']   # 1.9-2.0x arms: dG rate used
RIVALS = [f'Qbert:{l}' for p in zip(range(50, 55), range(40, 45)) for l in p]
A4_UNSTARTED = ['Qbert:115', 'Qbert:130', 'Qbert:122', 'Qbert:116']
QUEUE0 = ['Qbert:112'] + KRULL_MI + A4_UNSTARTED + NEW + QTAIL + RIVALS
CUT = dt.datetime(2026, 12, 1, 0, 0)

def requeue_delay(start, t0, t1):
    """1 h per 72 h job boundary crossed between t0 and t1."""
    n = 0; b = start + dt.timedelta(hours=72)
    while b < t1:
        if b > t0: n += 1
        b += dt.timedelta(hours=72)
    return n * H

def sim(mi_rate, borrow):
    rates = dict(RATE, mi=mi_rate)
    q = list(QUEUE0); done = {}; ev = []
    def start(t, jobstart, item, ep0):
        r = rates['dg'] if item in QTAIL else rates[arm(item.split(':')[1])]
        t1 = t + dt.timedelta(hours=(1000 - ep0) / r)
        t1 += requeue_delay(jobstart, t, t1)
        heapq.heappush(ev, (t1, id(item) + len(ev), item, jobstart))
    for job, item, ep, js in LANES: start(T0, js, item, ep)
    for job, ts in PENDING_START.items():
        for _ in range(2): heapq.heappush(ev, (ts, len(ev), None, ts))
    if borrow: heapq.heappush(ev, (T0 + dt.timedelta(hours=3), len(ev), None, T0 + dt.timedelta(hours=3)))
    while ev:
        t, _, item, js = heapq.heappop(ev)
        if item: done[item] = t
        while q:
            nxt = q.pop(0)
            if nxt in A4_UNSTARTED and t >= CUT: continue
            start(t, js, nxt, RESUME.get(nxt, 0)); break
    return done

def last(done, pred):
    xs = [t for k, t in done.items() if pred(k)]
    return max(xs).strftime('%a %d %b %H:%M') if xs else 'not run'

for borrow in (False, True):
    for mi in (6, 7, 8):
        d = sim(mi, borrow)
        a4 = lambda k: k.startswith('Qbert:') and arm(k.split(':')[1]) != 'mi' and int(k.split(':')[1]) >= 30
        print(f"borrow={borrow!s:5} MI={mi} ep/h | Qbert A4 last over: {last(d, a4)} | Krull last: {last(d, lambda k: k.startswith('Krull'))}"
              f" | More-imag last: {last(d, lambda k: arm(k.split(':')[1]) == 'mi' and k.startswith('Qbert'))}"
              f" | new games last: {last(d, lambda k: k.split(':')[0] in ('Amidar','BattleZone','Frostbite','KungFuMaster'))}"
              f" | A4 unstarted that started: {[k for k in A4_UNSTARTED if k in d]}")
d = sim(7, False)
for k in ['Amidar:100', 'KungFuMaster:32', 'Qbert:29', 'Qbert:44', 'Qbert:54']:
    print(k, d.get(k).strftime('%a %d %b %H:%M') if k in d else '-')
for borrow in (False, True):
    d = sim(7, borrow)
    print(f"A4.17 borrow={borrow}: new-game pairs last {last(d, lambda k: k.split(':')[0] in ('Amidar','BattleZone','Frostbite','KungFuMaster'))} | Qbert 0-29 tail last {last(d, lambda k: k in QTAIL)} | rivals last {last(d, lambda k: k in RIVALS)} | last rival start ~ (last over - 4 d)")
