import sys; sys.path.insert(0,'.')
from ddd import *
p = load()
print("DC rows 2018-2024:", len(p[(p.state_fips=="11")&(p.year.between(2018,2024))]))
states = FULL + WAIVER
T0, T1, POST = 1, 28, 23   # 2018Q1..2024Q4, post from 2023Q3
for st in [states, [s for s in states if s!="11"]]:
    g = gap_panel(p, "A06","A07","Emp", st, T0, T1)
    print(f"\nStates {g.state_fips.nunique()} | state-quarters {len(g)} | equivalent full-DDD obs {2*len(g)}")
    for lab, tr in [("naive", None), ("de-trended (paper)", "joint")]:
        b, se, n, G = fit(g, POST, trend=tr)
        print(f"  log emp {lab:20s} b={b: .4f} se={se:.4f}")
gs = {o: gap_panel(p, "A06","A07",o, [s for s in states if s!="11"], T0, T1) for o in ["HirA","Sep","EarnS"]}
for o,g in gs.items():
    for lab, tr in [("naive", None), ("de-trended", "joint")]:
        b, se, n, G = fit(g, POST, trend=tr)
        print(f"  log {o:5s} {lab:12s} b={b: .4f} se={se:.4f} n={2*n}")
# pre-trend slope (paper R2): pre data, gap ~ enforce*t + t | state FE
g = gap_panel(p, "A06","A07","Emp", [s for s in states if s!="11"], 1, 22)
g["et"] = g.enforce*g.qtr_num
X = np.column_stack([g.et.values, g.qtr_num.values, pd.get_dummies(g.state_fips).values.astype(float)])
b, se, _ = ols_cluster(g.gap.values, X, g.state_fips.values, 2)
print(f"\npre-trend slope enforce x t: {b[0]:.4f} se {se[0]:.4f}")
# all states (paper R1)
allst = sorted(p.state_fips.unique())
g = gap_panel(p, "A06","A07","Emp", allst, T0, T1)
b, se, n, G = fit(g, POST)
print(f"all states naive: b={b:.4f} se={se:.4f} states={G}")
