# -*- coding: utf-8 -*-
"""Reproduce and check the headline numbers quoted in the paper from the CSV files in data/."""
import csv, os
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")

def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))

cases = read("cases16.csv")
conds = read("conditions.csv")
dupol = read("dupol.csv")

def f(r, k):
    return float(r[k])

assert len(cases) == 16
print("16 cases loaded: %d at each position-threshold condition" % (len(cases)//4))

for pos in ("P1", "P2"):
    for thr in (-63, -43):
        g = [r for r in cases if r["pos"] == pos and int(round(float(r["thr"]))) == thr]
        assert len(g) == 4
        cg = [f(r, "Cgrid") for r in g]
        cp = [f(r, "Cpt") for r in g]
        op = [f(r, "optimized") for r in g]
        ap = [f(r, "gapToCgrid") for r in g]
        st = [f(r, "Cpt") - f(r, "Cgrid") for r in g]
        assert all(op[i] < op[i+1] for i in range(3)), ("optimized not increasing", pos, thr)
        assert all(ap[i] > ap[i+1] for i in range(3)), ("aperture term not decreasing", pos, thr)
        print("%s %4d dBm: Cgrid %.2f-%.2f, Cpt %.2f-%.2f, C_ap(512) %.2f, "
              "Delta_site %.2f-%.2f, Delta_ap(512) %.2f"
              % (pos, thr, min(cg), max(cg), min(cp), max(cp), op[-1], min(st), max(st), ap[-1]))

print("\nAbstract checks")
def rng(pos, thr, key):
    v = [f(r, key) for r in cases if r["pos"] == pos and int(round(float(r["thr"]))) == thr]
    return min(v), max(v)
for pos in ("P1", "P2"):
    lo_cg, hi_cg = rng(pos, -63, "Cgrid")
    lo_cp, hi_cp = rng(pos, -63, "Cpt")
    print("  -63 dBm %s bracket: %.1f to %.1f" % (pos, lo_cg, hi_cp))
    st_lo = min(f(r, "Cpt") - f(r, "Cgrid") for r in cases if r["pos"] == pos and int(round(float(r["thr"]))) == -63)
    st_hi = max(f(r, "Cpt") - f(r, "Cgrid") for r in cases if r["pos"] == pos and int(round(float(r["thr"]))) == -43)
    print("  %s site term: %.2f (at -63) -> %.2f (at -43)" % (pos, st_lo, st_hi))
pol = [f(r, "dpol") for r in dupol]
assert max(abs(x) for x in pol) < 0.15
print("  dual-polarized Delta_pol: %.3f to %.3f points (|Delta_pol| <= %.3f)"
      % (min(pol), max(pol), max(abs(x) for x in pol)))

print("\nTable 1 ledger check (512 elements)")
for r in conds:
    print("  %s %s dBm: Ciso %.2f, C_grid(512) %.2f, C_pt(512) %.2f, site %.2f, aperture %.2f, total %.2f"
          % (r["pos"], r["thr"], f(r, "Ciso"), f(r, "Cgrid512"), f(r, "Cpt512"),
             f(r, "siteTerm512"), f(r, "apTerm512"), f(r, "total512")))

print("\nDrift bounds across the four aperture classes")
for pos in ("P1", "P2"):
    for thr in (-63, -43):
        g = [r for r in cases if r["pos"] == pos and int(round(float(r["thr"]))) == thr]
        cg = [f(r, "Cgrid") for r in g]
        cp = [f(r, "Cpt") for r in g]
        st = [f(r, "Cpt") - f(r, "Cgrid") for r in g]
        print("  %s %d dBm: Cgrid drift %.2f, Cpt drift %.2f, site drift %.2f points"
              % (pos, thr, max(cg)-min(cg), max(cp)-min(cp), max(st)-min(st)))
print("\nAll structural checks passed.")
