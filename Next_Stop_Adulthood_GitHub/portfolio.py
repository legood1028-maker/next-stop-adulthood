import pandas as pd
import streamlit as st
import plotly.express as px
from scoring import FACTORS
from ui import money,format_factor
from profiles import lifestyle
import html

def filters():
 with st.expander('Career opportunity filters'):
  st.number_input('Minimum regional median occupational pay ($)',min_value=0,step=5000,value=st.session_state.get('min_pay_saved',0),key='min_pay',on_change=lambda:st.session_state.update(min_pay_saved=st.session_state.min_pay),help='Regional wage estimate, not a county-specific job offer.')
  st.number_input('Minimum county finance establishments',min_value=0,step=10,value=st.session_state.get('min_finance_saved',0),key='min_finance',on_change=lambda:st.session_state.update(min_finance_saved=st.session_state.min_finance),help='Business locations, not job vacancies. Zero disables filter.')
  st.checkbox('Require positive historical employment growth',value=st.session_state.get('positive_growth_saved',False),key='positive_growth',on_change=lambda:st.session_state.update(positive_growth_saved=st.session_state.positive_growth))

def filter_data(d):
 for col,key in [('salary','min_pay'),('finance_establishments_score_count','min_finance')]:
  v=st.session_state.get(key+'_saved',0)
  if v: d=d[d[col]>=v]
 if st.session_state.get('positive_growth_saved'): d=d[d.employment_growth_2018_2023_pct>0]
 return d

def favorites(d,labels,results):
 st.subheader('Your saved destinations')
 ids=st.session_state.get('favorites',[])
 selected=st.multiselect('Save or remove favorite counties',list(labels),default=ids,format_func=labels.get,key='favorite_picker')
 st.session_state.favorites=selected
 if selected:
  t=d.set_index('county_fips').loc[selected]; st.dataframe(pd.DataFrame({'County':[labels[x] for x in selected],'Population':t.population.map(lambda x:f'{x:,.0f}').values,'Monthly rent':t.rent_sep2026.map(money).values}),hide_index=True,use_container_width=True)
  st.download_button('Export saved counties',t.reset_index().to_csv(index=False),'favorites.csv',key='favorites_export')
 st.caption('Favorites are saved for this browser session; export to keep them after closing the app.')

def national(d,top,weights):
 rows=[]
 for k in weights:
  label,col,higher,source=FACTORS[k]; col=col or 'salary'; s=d[col].dropna(); v=top[col]
  if pd.isna(v) or not len(s): continue
  r=s.rank(method='average',ascending=higher).loc[top.name] if top.name in s.index and s.loc[top.name]==v else ((s<v).sum() if higher else (s>v).sum())+((s==v).sum()+1)/2
  p=100*(r-1)/(len(s)-1) if len(s)>1 else 100
  rows.append({'Factor':label,'Percentile':p,'Value':format_factor(k,v),'Coverage':len(s)})
 t=pd.DataFrame(rows)
 if len(t):
  st.subheader('Your destination vs. the nation'); st.plotly_chart(px.bar(t,x='Percentile',y='Factor',orientation='h',range_x=[0,100],color='Percentile',color_continuous_scale=['#ff6577','#ffb703','#087f8c'],hover_data=['Value','Coverage']).update_layout(coloraxis_showscale=False),use_container_width=True)
  st.caption('Preference-oriented percentile among all dataset counties with that metric available, before filters; ties averaged. Higher means more favorable for that factor, not necessarily a larger raw value. Regional wages repeat across counties; flagged wages are withheld. Business density percentiles use adjusted rates with a 50,000 population floor.')

def report(results,weights,career):
 name,tag,_,_=lifestyle(weights); esc=html.escape
 rows=''.join(f'<tr><td>{i+1}</td><td>{esc(str(r.county))}, {esc(str(r.state))}</td><td>{r.fit:.0f}/100</td><td>{money(r.salary)}</td><td>{money(r.rent_sep2026)}</td></tr>' for i,(_,r) in enumerate(results.head(10).iterrows()))
 w=''.join(f'<li>{esc(FACTORS[k][0])}: {v/sum(weights.values()):.1%} — {esc(FACTORS[k][3])}</li>' for k,v in weights.items())
 return f'''<!doctype html><html><meta charset="utf-8"><title>Your travel passport</title><style>body{{font:16px Arial;color:#16354a;max-width:950px;margin:40px auto;padding:24px}}header{{background:#087f8c;color:white;padding:30px;border-radius:18px}}td,th{{padding:12px;border-bottom:1px solid #ddd;text-align:left}}table{{width:100%}}@media print{{body{{margin:0}}}}</style><header><h1>Next Stop: Adulthood</h1><h2>{esc(name)}</h2><p>{esc(tag)}</p></header><h2>Your top destinations</h2><p>{len(results):,} eligible counties. Career: {esc(career.replace('_',' '))}. </p><table><tr><th>Rank</th><th>County</th><th>Fit</th><th>Regional annual pay</th><th>Monthly rent</th></tr>{rows}</table><h2>Your priorities</h2><ul>{w}</ul><h2>Interpretation</h2><p>Fit is a weighted average of preference-oriented percentiles within eligible counties. Missing active data and active filters exclude counties. Covered CBP blanks score as zero; business density uses a 50,000 population floor. Flagged regional wages are withheld. Regional occupation pay is not county-specific or an offer. Rent is a typical estimate. See How this works and Data sources &amp; verification in the app. Print this report to PDF using your browser.</p></html>'''
