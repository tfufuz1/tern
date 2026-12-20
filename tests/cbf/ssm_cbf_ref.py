#!/usr/bin/env python3
"""Python reference model of aegis_cbf specs (specs/Lib.antt) as a sanity check of the FORMULAS.
This tests the mathematics of the draft, NOT the Rattle code. Evidence class: [I] own computation."""
import random

def cd(n, d): return (n + d - 1) // d
CFG = dict(v_h=1_600_000, t_r=150_000, a=4_000_000, c=200_000, zd=0, zr=0)  # example values, [?] not norm values
def base(c): return cd(c["v_h"] * c["t_r"], 1_000_000) + c["c"] + c["zd"] + c["zr"]
def dist(v, c): return base(c) + cd(c["v_h"] * v, c["a"]) + cd(v * c["t_r"], 1_000_000) + cd(v * v, 2 * c["a"])
def max_speed(d, c):
    if d <= base(c): return 0
    lo, hi = 0, 2_000_000
    for _ in range(22):
        mid = lo + ((hi - lo) + 1) // 2
        if dist(mid, c) <= d: lo = mid
        else: hi = max(mid - 1, 0)
    return lo

random.seed(1)
for _ in range(20000):
    d = random.randrange(0, 6_000_000)
    v = max_speed(d, CFG)
    assert v <= 2_000_000
    if d <= base(CFG): assert v == 0
    if v > 0: assert dist(v, CFG) <= d, (d, v)                      # ensures safe_dist
    if v < 2_000_000 and d > base(CFG):                                # maximality (not in the contract)
        assert dist(v + 1, CFG) > d or v == 2_000_000, (d, v)
for v in range(0, 2_000_000, 997):                                     # monotone
    assert dist(v, CFG) <= dist(v + 1, CFG)
assert 2_000_000 < 2 ** 22                                             # 22 iterations suffice

QMIN, QMAX, A = -2_890_000, 2_890_000, 5000
def proj(q, des, cap):
    up = (A * (QMAX - q)) // 1000
    lo = -((A * (q - QMIN)) // 1000)
    upper = cap if cap < up else up
    lower = -cap if -cap > lo else lo
    return lower if des < lower else upper if des > upper else des
for _ in range(200000):
    q = random.randint(QMIN, QMAX); cap = random.randint(0, 2_170_000)
    des = random.choice([random.randint(-2**62, 2**62), random.randint(-5_000_000, 5_000_000)])
    out = proj(q, des, cap)
    assert -cap <= out <= cap                                          # JointForwardInvariant 1,2
    assert 1000 * out <= A * (QMAX - q), (q, des, cap, out)            # barrier slope, upper
    assert A * (QMIN - q) <= 1000 * out, (q, des, cap, out)            # barrier slope, lower
    assert QMIN * 1000 <= 1000 * q + out <= QMAX * 1000                # next q inside (dt = 1 ms)
print("cbf/ssm reference model: ok")
