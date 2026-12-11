#!/bin/sh
# Census LEHD bulk QWI (no API key needed): state x sex x age, all firms, private ownership, not seasonally adjusted.
# Pulled 2026-10-07 from the release last modified 2026-08-06. Later releases revise history slightly.
mkdir -p data/raw && cd data/raw
for s in al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy; do
  curl -s -O -f "https://lehd.ces.census.gov/data/qwi/latest_release/$s/qwi_${s}_sa_f_gs_ns_op_u.csv.gz"
done
cd ../..
# Census civilian population by state and single year of age, July 1 2020-2024
curl -s -o data/popest.csv https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/asrh/sc-est2024-agesex-civ.csv
