import pandas as pd
import numpy as np
import json
from pathlib import Path
CBP_FIELDS = ["bars","full_service_restaurants","limited_service_restaurants","snack_beverage_shops","arts_recreation","retail","finance_establishments","transport_establishments","fitness","golf","cinemas"]
POPULATION_FLOOR = 50000
CBP_COVERAGE = set(json.loads((Path(__file__).parent / "data_processed/cbp_county_coverage.json").read_text()))
FACTORS={'salary':('Regional median annual occupational pay','',True,'BLS OEWS May 2024'), 'growth':('Employment growth','employment_growth_2018_2023_pct',True,'USDA ERS 2018–2023'), 'rent':('Monthly rent','rent_sep2026',False,'Zillow September 2026'), 'home':('Home value','home_value_sep2026',False,'Zillow September 2026'), 'bars':('Bars per 10k','bars_per_10k',True,'Census CBP 2023'), 'dining':('Full-service restaurants per 10k','full_service_restaurants_per_10k',True,'Census CBP 2023'), 'arts':('Arts and recreation per 10k','arts_recreation_per_10k',True,'Census CBP 2023'), 'commute':('Commute minutes','commute_minutes',False,'ACS 2020–2024'), 'transit':('Transit commute share (%)','transit_pct',True,'ACS 2020–2024'), 'drive':('Drive-alone share (%)','drive_alone_pct',True,'ACS 2020–2024'), 'young':('Young adults (%)','young_adult_pct',True,'ACS 2020–2024'), 'education':('Some college (%)','some_college_pct',True,'CHR 2025'), 'climate':('Comfortable months','comfortable',True,'NOAA 2015–2024'), 'retail':('Retail per 10k','retail_per_10k',True,'Census CBP 2023'), 'fitness':('Fitness per 10k','fitness_per_10k',True,'Census CBP 2023'), 'golf':('Golf per 10k','golf_per_10k',True,'Census CBP 2023'), 'cinema':('Cinemas per 10k','cinemas_per_10k',True,'Census CBP 2023'), 'distance':('Distance (miles)','distance',False,'Census Gazetteer 2025')}
FACTORS.update({'finance':('Finance establishments per 10k','finance_establishments_per_10k',True,'Census CBP 2023'),'transport':('Transportation establishments per 10k','transport_establishments_per_10k',True,'Census CBP 2023')})
# Adjusted scores are not observed per-capita rates. Raw fields remain intact.
for k,(label,col,higher,source) in list(FACTORS.items()):
 if col.endswith('_per_10k'): FACTORS[k]=(label.replace('per 10k','· adjusted per 10k'),col+'_adjusted',higher,source)
def prepare(df,career,lo,hi,origin):
 d=df.copy()
 covered=d.county_fips.isin(CBP_COVERAGE)
 for f in CBP_FIELDS:
  d[f+'_score_count']=d[f].where(d[f].notna() | ~covered,0)
  d[f+'_per_10k_adjusted']=d[f+'_score_count']*10000/d.population.clip(lower=POPULATION_FLOOR)
 med=d[f'oews_{career}_median_2024']; p25=d[f'oews_{career}_p25_2024']; p75=d[f'oews_{career}_p75_2024']
 d['salary_original']=med
 d['salary_flag']=med.notna() & ((med>=213940) | (p25.notna() & (p25>=med)) | (p75.notna() & (p75<=med)))
 d['salary']=med.mask(d.salary_flag)
 cols=[c for c in d if c.startswith('temp_')]; d['comfortable']=d[cols].ge(lo).mul(d[cols].le(hi)).sum(axis=1).where(d[cols].notna().all(axis=1)); a,b=np.radians(d.latitude),np.radians(d.longitude); x,y=np.radians(origin.latitude),np.radians(origin.longitude); d['distance']=3958.8*2*np.arcsin(np.sqrt(np.clip(np.sin((a-x)/2)**2+np.cos(a)*np.cos(x)*np.sin((b-y)/2)**2,0,1))); return d
def rank(d,weights,community='Any size'):
 if community.startswith('Small'): d=d[d.population<50000]
 elif community.startswith('Mid-size'): d=d[(d.population>=50000)&(d.population<250000)]
 elif community.startswith('Large'): d=d[d.population>=250000]
 active={k:v for k,v in weights.items() if v>0}; cols={k:FACTORS[k][1] or 'salary' for k in active}; eligible=d.dropna(subset=list(cols.values())).copy(); eligible['fit']=0.; total=sum(active.values());
 for k,v in active.items():
  s=eligible[cols[k]]; r=s.rank(method='average',ascending=FACTORS[k][2]); p=(r-1)/(len(s)-1)*100 if len(s)>1 else r*0+100; eligible['fit']+=p*v/total
 return eligible.sort_values(['fit','county_fips'],ascending=[False,True])
