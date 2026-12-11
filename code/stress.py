import sys, json; sys.path.insert(0,'.')
from ddd import *
p = load()
S = [s for s in FULL+WAIVER if s in set(p.state_fips)]   # Alaska absent from current QWI release
POST = 23  # 2023Q3
out = {}

def flex(g, post_start, trend_lo, trend_hi, t_end):
    """Trend identified only from [trend_lo, trend_hi]; every quarter after trend_hi gets its own
    Enforce x quarter dummy. Effect = mean of post-quarter dummies (deviation from extrapolated trend)."""
    g = g[(g.qtr_num>=trend_lo) & (g.qtr_num<=t_end)].copy()
    g["et"] = g.enforce*g.qtr_num
    dq = [t for t in sorted(g.qtr_num.unique()) if t > trend_hi]
    names = []
    for t in dq:
        n=f"d{t}"; g[n]=((g.qtr_num==t)&(g.enforce==1)).astype(int); names.append(n)
    X, k = build_X(g, ["et"]+names)
    XtX_inv = np.linalg.pinv(X.T@X); b = XtX_inv@X.T@g.gap.values; u = g.gap.values - X@b
    meat = np.zeros((X.shape[1],)*2)
    for s in g.state_fips.unique():
        idx = (g.state_fips==s).values; sc = X[idx].T@u[idx]; meat += np.outer(sc,sc)
    G=g.state_fips.nunique(); N=len(g); V=(G/(G-1))*((N-1)/(N-k))*XtX_inv@meat@XtX_inv
    post_idx = [1+i for i,t in enumerate(dq) if t>=post_start]
    w = np.zeros(X.shape[1]); w[post_idx] = 1/len(post_idx)
    return float(w@b), float(np.sqrt(w@V@w))

def row(name, b, se):
    out[name] = {"b": round(b,4), "se": round(se,4), "ci95": [round(b-1.96*se,4), round(b+1.96*se,4)]}
    print(f"{name:70s} {b: .4f} ({se:.4f})")

print("== A. Replication (45-54 vs 55-64, 2018Q1-2024Q4)")
g = gap_panel(p,"A06","A07","Emp",S,1,28)
row("A1 naive DDD", *fit(g,POST)[:2])
row("A2 paper de-trended (trend fit on full sample incl. post)", *fit(g,POST,trend="joint")[:2])

print("== B. Same design, age group the FRA age change never touched")
g35 = gap_panel(p,"A05","A07","Emp",S,1,28)
row("B1 35-44 vs 55-64 naive", *fit(g35,POST)[:2])
row("B2 35-44 vs 55-64 paper de-trended", *fit(g35,POST,trend="joint")[:2])
g65 = gap_panel(p,"A07","A08","Emp",S,1,28)
row("B3 55-64 vs 65+ naive (no one subject to time limits)", *fit(g65,POST)[:2])
row("B4 55-64 vs 65+ paper de-trended", *fit(g65,POST,trend="joint")[:2])

print("== C. Where the trend is fit")
row("C1 trend fit on pre-period only (2018Q1-2023Q2), extrapolated", *flex(g,POST,1,22,28))
row("C2 trend fit on pre-COVID only (2018Q1-2019Q4), extrapolated", *flex(g,POST,1,8,28))
row("C3 trend fit on post-suspension-era only (2021Q1-2023Q2)", *flex(g,POST,13,22,28))

print("== D. Placebo in time: paper's de-trended estimator on pre-period data only (fake start dates)")
gp = g[g.qtr_num<=22]
plac = []
for fake in range(9, 21):   # fake post starts 2020Q1 .. 2022Q4, data end 2023Q2
    b, se, *_ = fit(gp, fake, trend="joint")
    plac.append({"fake_start_qtr": fake, "b": round(b,4), "se": round(se,4), "sig5": bool(abs(b/se)>1.96)})
    print(f"   fake start {2018+(fake-1)//4}Q{(fake-1)%4+1}: {b: .4f} ({se:.4f}) {'*' if abs(b/se)>1.96 else ''}")
out["D_placebo_in_time"] = plac

print("== E. Longer post period (through 2025Q2, before the 2025 law's SNAP changes)")
gE = gap_panel(p,"A06","A07","Emp",S,1,30)
row("E1 naive, post 2023Q3-2025Q2", *fit(gE,POST)[:2])
row("E2 paper de-trended, post 2023Q3-2025Q2", *fit(gE,POST,trend="joint")[:2])
row("E3 pre-period trend, post 2023Q3-2025Q2", *flex(gE,POST,1,22,30))

print("== F. Event study (ref = 2023Q2, the true last pre quarter)")
es = event_study(g, 22)
out["F_event_study"] = es.round(4).to_dict(orient="records")
print(es.round(4).to_string(index=False))

print("== G. Scale")
base = p[(p.state_fips.isin(FULL))&(p.agegrp=="A06")&(p.year==2023)&(p.quarter==2)].Emp.sum()
out["G_base_emp_45_54_enforcing_2023Q2"] = int(base)
print("45-54 private employment, 18 enforcing states, 2023Q2:", f"{base:,.0f}")
for lab,b in [("paper point 0.0005",0.0005),("paper CI upper 0.0091",0.0005+1.96*0.0044),("paper MDE80 2.8*SE",2.8*0.0044)]:
    print(f"  {lab}: {b*base:,.0f} jobs; per 100 of paper's 500,000 affected: {100*b*base/500000:.1f}")
json.dump(out, open("results/apep_0815/stress_results.json","w"), indent=1)
