"""Build the state x age x quarter panel from Census LEHD bulk QWI files.
Run fetch_data.sh first. Filters: all industries (00), private ownership (A05), both sexes, ages 25-99, 2016+."""
import pandas as pd, glob
cols = ["geography","industry","ownercode","sex","agegrp","year","quarter","Emp","HirA","Sep","EarnS"]
frames = []
for f in sorted(glob.glob("data/raw/*.csv.gz")):
    d = pd.read_csv(f, usecols=cols, dtype={"geography":str,"industry":str,"agegrp":str,"ownercode":str})
    d = d[(d.industry=="00") & (d.ownercode=="A05") & (d.sex==0) & (d.agegrp.isin(["A04","A05","A06","A07","A08"])) & (d.year>=2016)]
    frames.append(d)
p = pd.concat(frames)
p["state_fips"] = p.geography.str[-2:]
p.drop(columns=["geography","industry","ownercode","sex"]).to_csv("data/qwi_state_age_panel.csv", index=False)
print(p.shape)
