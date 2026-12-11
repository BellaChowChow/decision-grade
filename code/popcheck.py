import sys; sys.path.insert(0,'.')
from ddd import *
pop = pd.read_csv("data/popest.csv", dtype={"STATE":str})
pop = pop[(pop.SUMLEV==40)&(pop.SEX==0)&(pop.AGE!=999)]
pop["STATE"] = pop.STATE.str.zfill(2)
def band(a): return "A06" if 45<=a<=54 else ("A07" if 55<=a<=64 else None)
pop["agegrp"] = pop.AGE.map(band); pop = pop.dropna(subset=["agegrp"])
long = pop.melt(id_vars=["STATE","agegrp"], value_vars=[f"POPEST{y}_CIV" for y in range(2020,2025)], var_name="yr", value_name="pop")
long["year"] = long.yr.str[6:10].astype(int)
P = long.groupby(["STATE","year","agegrp"]).pop.sum().unstack()
P["lpopgap"] = np.log(P.A06) - np.log(P.A07)
P = P.reset_index().rename(columns={"STATE":"state_fips"})
p = load()
S = [s for s in FULL+WAIVER if s in set(p.state_fips)]
q3 = p[(p.quarter==3)&(p.year.between(2020,2024))&p.agegrp.isin(["A06","A07"])].pivot_table(index=["state_fips","year"],columns="agegrp",values="Emp")
q3["lempgap"] = np.log(q3.A06)-np.log(q3.A07)
M = q3.reset_index().merge(P[["state_fips","year","lpopgap"]], on=["state_fips","year"])
M = M[M.state_fips.isin(S)]
M["enforce"] = M.state_fips.isin(FULL).astype(int)
M["lrategap"] = M.lempgap - M.lpopgap
# slope of each gap by group, 2020->2024 (annual)
for v in ["lempgap","lpopgap","lrategap"]:
    s = M.groupby(["enforce","year"])[v].mean().unstack()
    d = (s[2024]-s[2020])/4
    print(f"{v:9s} annual change: enforcing {d[1]: .4f}  waiver {d[0]: .4f}  difference {d[1]-d[0]: .4f}")
# DDD on employment-to-population rate gap: Q3 2020-2024, post = 2023,2024
M["post"] = (M.year>=2023).astype(int); M["pe"]=M.post*M.enforce
for v in ["lempgap","lrategap"]:
    X = np.column_stack([M.pe.values, pd.get_dummies(M.state_fips).values.astype(float), pd.get_dummies(M.year,drop_first=True).values.astype(float)])
    b,se,_ = ols_cluster(M[v].values, X, M.state_fips.values, 1+4)
    print(f"annual DDD Q3 2020-24 on {v}: {b[0]: .4f} ({se[0]:.4f})")
