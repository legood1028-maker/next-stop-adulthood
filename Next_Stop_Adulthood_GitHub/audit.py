from pathlib import Path
import pandas as pd,numpy as np,zipfile,glob,ast
from scoring import prepare,rank,FACTORS
R=Path(__file__).parent; raw=R/'data_raw'; d=pd.read_csv(R/'data_processed/county_master.csv',dtype={'county_fips':str}); m=d.set_index('county_fips'); lines=[]
def check(label,ok,detail=''):
 lines.append(f'{"PASS" if ok else "REVIEW"} | {label} | {detail}')
def compare(label,source,field,tol=.011):
 a=m[field]; b=source.reindex(a.index); match=np.isclose(a,b,atol=tol,rtol=0,equal_nan=True); check(label,match.all(),f'{match.sum()}/{len(a)} agree including blanks; {a.notna().sum()} populated; mismatches: {", ".join(a.index[~match][:8])}')
def acs(pattern,fields):
 z=zipfile.ZipFile(next(raw.glob(pattern))); a=pd.read_csv(z.open(z.namelist()[0]),dtype=str,usecols=['GEO_ID']+list(fields)); a=a[a.GEO_ID.str.startswith('0500000US',na=False)].copy(); a.index=a.GEO_ID.str[-5:];
 for c,f in fields.items(): compare(f,pd.to_numeric(a[c],errors='coerce'),f)
check('FIPS unique and five digits',d.county_fips.is_unique and d.county_fips.str.fullmatch(r'\d{5}').all(),str(d.shape))
acs('ACSDP5Y2024*',{'DP05_0001E':'population','DP05_0009E':'age_20_24','DP05_0010E':'age_25_34'})
acs('ACSST5Y2024.S0801*',{'S0801_C01_003E':'drive_alone_pct','S0801_C01_009E':'transit_pct','S0801_C01_013E':'work_home_pct','S0801_C01_045E':'long_commute_pct','S0801_C01_046E':'commute_minutes'})
acs('productDownload*',{'S1903_C03_001E':'median_household_income'})
for pat,field in [('County_zhvi*','home_value_sep2026'),('County_zori*','rent_sep2026')]:
 a=pd.read_csv(next(raw.glob(pat)),usecols=['StateCodeFIPS','MunicipalCodeFIPS','2026-09-30']); a.index=a.StateCodeFIPS.astype(str).str.zfill(2)+a.MunicipalCodeFIPS.astype(str).str.zfill(3); compare(field,a['2026-09-30'],field)
compare('Young adult percentage',(m.age_20_24+m.age_25_34)/m.population*100,'young_adult_pct')
compare('Rent / household income',m.rent_sep2026*12/m.median_household_income*100,'rent_household_income_pct')
for f in ['bars','full_service_restaurants','limited_service_restaurants','snack_beverage_shops','arts_recreation','retail','finance_establishments','transport_establishments','fitness','golf','cinemas']:
 compare(f+' density',m[f]/m.population*10000,f+'_per_10k')
z=zipfile.ZipFile(next(raw.glob('2025_Gaz*'))); g=pd.read_csv(z.open(z.namelist()[0]),sep='|',dtype={'GEOID':str}); g.columns=g.columns.str.strip(); g=g.set_index('GEOID');
for c,f in [('INTPTLAT','latitude'),('INTPTLONG','longitude'),('ALAND_SQMI','land_sqmi')]: compare('Gazetteer '+f,g[c],f)
a=pd.read_excel(next(raw.glob('Unemployment2023*')),header=4,usecols=['FIPS_Code','Employed_2018','Employed_2023'],dtype={'FIPS_Code':str}).set_index('FIPS_Code'); e18=pd.to_numeric(a.Employed_2018,errors='coerce'); e23=pd.to_numeric(a.Employed_2023,errors='coerce'); compare('USDA employment growth',(e23-e18)/e18*100,'employment_growth_2018_2023_pct')
z=zipfile.ZipFile(next(raw.glob('cbp23co*'))); a=pd.read_csv(z.open(z.namelist()[0]),usecols=['fipstate','fipscty','naics','est'],dtype={'fipstate':str,'fipscty':str,'naics':str}); a['fips']=a.fipstate+a.fipscty
for code,f in {'722410':'bars','722511':'full_service_restaurants','722513':'limited_service_restaurants','722515':'snack_beverage_shops','71----':'arts_recreation','44----':'retail','52----':'finance_establishments','48----':'transport_establishments','713940':'fitness','713910':'golf','512131':'cinemas'}.items(): compare('CBP '+f,a[a.naics==code].set_index('fips').est,f)
p=prepare(d,'financial_analyst',55,80,d.iloc[0]); w={'salary':2,'rent':1,'growth':1}; r=rank(p,w); expected=sum((r[FACTORS[k][1] or 'salary'].rank(ascending=FACTORS[k][2])-1)/(len(r)-1)*100*v/sum(w.values()) for k,v in w.items());check('Independent weighted score calculation',np.allclose(r.fit,expected),f'{len(r)} eligible');check('Missing active values excluded',r[['salary','rent_sep2026','employment_growth_2018_2023_pct']].notna().all().all());check('Large county filter',rank(p,w,'Large county').population.ge(250000).all());
check('bars-only eligibility',len(rank(p,{'bars':1}))==3142)
check('unmatched counties remain missing',p.loc[~p.county_fips.isin(__import__('scoring').CBP_COVERAGE),'bars_per_10k_adjusted'].isna().all())
check('Wyoming flagged medians withheld',p.loc[(p.state=='WY')&(p.salary_original==213940),'salary'].isna().all())
check('Hooker adjusted golf density',np.isclose(p.loc[p.county_fips=='31091','golf_per_10k_adjusted'].iloc[0],.6))
check('original business fields preserved',p['bars'].equals(d['bars']) and p['golf_per_10k'].equals(d['golf_per_10k']))
# extract pure function without importing Streamlit
node=next(n for n in ast.parse((R/'career.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='retirement'); ns={'pd':pd};exec(compile(ast.Module(body=[node],type_ignores=[]),'career.py','exec'),ns); f=ns['retirement']; x=f(80000,10,5,22,25,1000,0,0,0,24500,72000);check('Retirement zero-return reference',x.iloc[-1].Balance==37000,str(x.iloc[-1].to_dict()));x=f(1000000,100,100,22,23,0,0,0,0,24500,72000);check('Retirement contribution caps',x.iloc[-1].Balance==49000,str(x.iloc[-1].to_dict()));
lines+=['NOT TESTED | Full raw reconciliation: QCEW, OEWS, NOAA, CHR; geographic crosswalk and original class-table comparison.','NOT TESTED | Browser interaction, deployment, accessibility and mobile layout.','RUBRIC | Five required components present in code; live public links and new-source comparison not verified.','NOTE | Audit compares archived source files, not current external websites.']
print('\n'.join(lines));(R/'documentation'/'Portfolio_Audit.txt').write_text('\n'.join(lines),encoding='utf-8')
