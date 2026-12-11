import pandas as pd, numpy as np

FULL = ["01","05","12","13","16","18","20","22","28","29","31","37","38","40","45","47","48","56"]
WAIVER = ["02","06","09","11","15","25","32","34","35","36","44","51"]
AGES = {"A04":"25-34","A05":"35-44","A06":"45-54","A07":"55-64","A08":"65-99"}

def load():
    p = pd.read_csv("data/qwi_state_age_panel.csv", dtype={"state_fips":str})
    p["qtr_num"] = (p.year-2018)*4 + p.quarter          # 2018Q1 = 1, 2023Q3 = 23? check below
    return p

def ols_cluster(y, X, clusters, k_extra_nonnested):
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ y
    u = y - X @ b
    meat = np.zeros((X.shape[1], X.shape[1]))
    for g in np.unique(clusters):
        idx = clusters == g
        s = X[idx].T @ u[idx]
        meat += np.outer(s, s)
    G = len(np.unique(clusters)); N = len(y)
    K = k_extra_nonnested
    adj = (G/(G-1)) * ((N-1)/(N-K))
    V = adj * XtX_inv @ meat @ XtX_inv
    return b, np.sqrt(np.diag(V)), u

def gap_panel(p, young, old, outcome, states, t0, t1):
    d = p[p.state_fips.isin(states) & (p.qtr_num>=t0) & (p.qtr_num<=t1)].copy()
    if outcome != "Emp":
        d[outcome] = d[outcome].clip(lower=1)     # paper: log(pmax(x,1))
    w = d.pivot_table(index=["state_fips","qtr_num"], columns="agegrp", values=outcome).dropna(subset=[young, old])
    w = w[(w[young]>0) & (w[old]>0)]
    g = pd.DataFrame({"gap": np.log(w[young]) - np.log(w[old])}).reset_index()
    g["enforce"] = g.state_fips.isin(FULL).astype(int)
    return g

def fit(g, post_start, trend=None, trend_window=None, extra=None):
    """gap_st = b*Post*Enforce [+ phi*Enforce*t] + state FE + quarter FE.
    trend=None: naive. trend='joint': paper's spec (trend fit on full sample).
    trend='pre': trend fit on pre-period window only, then extrapolated (two-step)."""
    g = g.copy()
    g["post"] = (g.qtr_num >= post_start).astype(int)
    g["pe"] = g.post * g.enforce
    if trend == "pre":
        lo, hi = trend_window
        pre = g[(g.qtr_num>=lo) & (g.qtr_num<=hi)]
        Xp = build_X(pre, ["et"] , with_t=True)
        bp, _, _ = ols_cluster(pre.gap.values, Xp[0], pre.state_fips.values, Xp[1])
        phi = bp[0]
        g["gap"] = g.gap - phi * g.enforce * g.qtr_num   # remove extrapolated differential trend
        trend = None
    regs = ["pe"] + (["et"] if trend == "joint" else []) + (extra or [])
    X, k = build_X(g, regs, with_t=(trend=="joint"))
    b, se, _ = ols_cluster(g.gap.values, X, g.state_fips.values, k)
    return b[0], se[0], len(g), g.state_fips.nunique()

def build_X(g, regs, with_t=False):
    g = g.copy()
    g["et"] = g.enforce * g.qtr_num
    cols = [g[r].values.astype(float) for r in regs]
    sd = pd.get_dummies(g.state_fips, drop_first=False).values.astype(float)
    qd = pd.get_dummies(g.qtr_num, drop_first=True).values.astype(float)
    X = np.column_stack(cols + [sd, qd])
    k_nonnested = len(regs) + qd.shape[1]   # state FE nested in state clusters
    return X, k_nonnested

def event_study(g, ref):
    g = g.copy()
    rel = sorted(g.qtr_num.unique())
    names = []
    for t in rel:
        if t == ref: continue
        n = f"e{t}"; g[n] = ((g.qtr_num==t) & (g.enforce==1)).astype(int); names.append(n)
    X, k = build_X(g, names)
    b, se, _ = ols_cluster(g.gap.values, X, g.state_fips.values, k)
    return pd.DataFrame({"qtr_num":[int(n[1:]) for n in names], "b":b[:len(names)], "se":se[:len(names)]})
