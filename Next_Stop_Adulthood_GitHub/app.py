from pathlib import Path
from collections import Counter
import pandas as pd
import streamlit as st
import plotly.express as px
from quiz import QUESTIONS,EXTRA
from scoring import FACTORS,prepare,rank
from career import show
from methodology import show_methodology
from profiles import lifestyle
from portfolio import filters,filter_data,favorites,national,report
from ui import banner, road, radio, weights_chart, art, money, format_factor
ROOT=Path(__file__).parent
st.set_page_config(page_title='Next Stop: Adulthood',page_icon='🚙',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>.stApp{background:#f9efd9;color:#283e4c} h1,h2,h3{color:#245b55;font-family:Georgia,serif} [data-testid="stSidebar"]{background:#eaddc3} .stButton button{border-radius:20px;border-color:#b75b37} .postcard{background-size:cover;background-position:center;border:5px solid #fff8e8;border-radius:18px;padding:35px 25px;min-height:180px;box-shadow:0 8px 20px #283e4c22;margin:8px 0 20px;color:#fff8e8}.postcard h1{color:#fff8e8!important;font-size:clamp(24px,4vw,48px);text-shadow:1px 2px #283e4c}.postcard p{color:#fff8e8;font-size:18px}.postcard small{letter-spacing:3px;color:#e7b64f}.stButton button{min-height:58px;font-weight:700;background:#fff8e8;color:#245b55;border:2px solid #b75b37;box-shadow:0 3px 0 #b75b37}.stButton button:hover{background:#e7b64f;color:#283e4c}.roadwrap{position:sticky;bottom:0;background:#f9efd9;padding:18px;border:2px solid #b75b37;border-radius:16px;margin-top:24px}.roadlabel{font-size:12px;font-weight:700;color:#245b55;letter-spacing:1px}.roadlabel span{float:right}.road{height:38px;background:#283e4c;border-radius:18px;position:relative;margin:12px 0}.road:before{content:"";position:absolute;top:18px;left:10px;right:10px;border-top:2px dashed #e7b64f}.car{position:absolute;top:-8px;font-size:38px;transition:left .6s ease;transform:scaleX(-1)} </style>''' ,unsafe_allow_html=True)
@st.cache_data
def load(): return pd.read_csv(ROOT/'data_processed/county_master.csv',dtype={'county_fips':str})
d=load(); labels=dict(zip(d.county_fips,d.county+' · '+d.state+' · '+d.county_fips))
FLOW=['Welcome','Plan your journey','Destination unlocked','Explore the map','The fork in the road','Road trip budget','The Career Crossroads','The Road Back Home','The Retirement Highway','Travel passport','How this works']
page=st.session_state.get('nav','Welcome')
st.markdown('<style>.block-container{max-width:1600px;padding-top:1.5rem;padding-bottom:8rem}.roadwrap{position:fixed;bottom:0;left:5%;width:90%;z-index:999;background:#f9efd9;box-shadow:0 -4px 24px #283e4c33}.stButton button{white-space:normal;min-height:76px}.postcard{min-height:300px}.stButton button{border-radius:12px;transition:transform .15s,background .15s}.stButton button:hover{transform:translateY(-2px)} .block-container{padding-left:clamp(1rem,4vw,5rem);padding-right:clamp(1rem,4vw,5rem)} [data-testid="stMetric"]{background:#fff8e8;border:1px solid #d8c8a8;border-radius:14px;padding:16px} .stApp table{width:100%} .car img{width:100px;height:58px;object-fit:contain} .car{transform:none;top:-18px}</style>',unsafe_allow_html=True)
st.markdown("""<style>
 [data-testid="stSidebar"]{background:#e8f4f2!important} [data-testid="stSidebar"] .stButton button{min-height:44px;box-shadow:none;border:1px solid #147d83;background:white;color:#16354a} .stApp{background:#f4f8fc;color:#16354a} .block-container{max-width:1450px;padding-top:3rem} h1,h2,h3{font-family:Arial,sans-serif;color:#16354a} .stButton button,.stDownloadButton button{background:white;color:#16354a;border:2px solid #147d83;font-weight:800;box-shadow:0 3px 0 #147d83;border-radius:14px} .stButton button p,.stDownloadButton button p{font-weight:800!important;font-size:1.05rem} .stButton button[kind="primary"]{background:#126b75;color:white;border-color:#126b75} .stButton button:hover{background:#ffd166;color:#16354a} .postcard{min-height:240px;border:0} .roadwrap{left:auto;right:3%;width:min(65vw,900px);background:#fff;z-index:99} [data-testid="stMetric"]{background:white;border:1px solid #cbdce5} table{background:white;border-collapse:collapse} td,th{padding:12px!important} th{background:#e0f2f1!important;color:#16354a!important} @media(max-width:700px){.roadwrap{width:94%;right:3%}.block-container{padding-bottom:10rem}}
</style>""",unsafe_allow_html=True)
st.markdown("""<style>
[data-testid="stSidebar"] {background:linear-gradient(165deg,#d7f5ef,#f4f8fc)!important} [data-testid="stSidebar"] .stButton button {text-align:left; border-radius:10px; border:1px solid #a4d4d3; min-height:43px} [data-testid="stSidebar"] .stButton button[kind="primary"] {background:#126b75;color:white} .postcard {min-height:280px; border-radius:24px; overflow:hidden} .roadwrap {border:2px solid #13a6a2;background:linear-gradient(110deg,#fff,#d8f7f2);box-shadow:0 8px 35px #16354a44} .road {background:#16354a;height:44px} .road:before {border-color:#ffd166;top:22px} .stButton button:hover {box-shadow:0 4px 0 #f28c28} .profilecard {background:linear-gradient(115deg,#123b56,#147d83);color:white;padding:28px;border-radius:22px;border-left:9px solid #ffd166;margin:16px 0} .profilecard h2 {color:white!important;margin:0} .profilecard p {color:white!important} .profilecard small {color:#ffd166;font-weight:bold;letter-spacing:2px}
</style>""",unsafe_allow_html=True)
st.markdown("""<style>.stApp{background:linear-gradient(145deg,#f4fbff,#fff7e8 65%,#fce9f4)} .profilecard{background:linear-gradient(120deg,#174e83,#087f8c 55%,#bd397c)} .roadwrap{border-color:#ff9e45;background:linear-gradient(100deg,#fff3c4,#c8f8f0,#ffe1ef)} [data-testid="stSidebar"]{background:linear-gradient(160deg,#d5f9ef,#fff0c9 55%,#fbe1f1)!important} .stButton button[kind="primary"]{background:linear-gradient(110deg,#087f8c,#2458a5);color:white} .postcard{box-shadow:0 10px 25px #174e8330} [data-testid="stMetric"]{border-top:4px solid #ff9e45} </style>""",unsafe_allow_html=True)
with st.sidebar:
 st.markdown('## NEXT STOP: ADULTHOOD')
 st.caption('YOUR JOURNEY / YOUR CHOICE')
 radio()
 groups=[('YOUR ADVENTURE',[('Start / home','Welcome'),('County matching quiz','Plan your journey'),('My destinations','Destination unlocked'),('Compare two counties','The fork in the road'),('Explore the map','Explore the map'),('Saved counties','Travel passport')]),('FINANCIAL TOOLKIT',[('Job offer showdown','The Career Crossroads'),('Retirement highway','The Retirement Highway'),('Loved ones','The Road Back Home'),('Monthly budget','Road trip budget')]),('BEHIND THE ROAD',[('How this works','How this works'),('Data sources & verification','Data sources & verification'),('Limitations & assumptions','Limitations & assumptions')])]
 for heading,links in groups:
  st.markdown(f'**{heading}**')
  for label,target in links:
   st.button(label,key='nav_'+target,type='primary' if page==target else 'secondary',on_click=lambda target=target:st.session_state.update(nav=target),use_container_width=True)
  st.divider()

if 'weights' not in st.session_state: st.session_state.weights={'salary':1,'rent':1,'growth':1}
if 'career' not in st.session_state: st.session_state.career='financial_analyst'
origin=st.session_state.get('origin', '05007'); lo,hi=st.session_state.get('temps',(55,80))
prepared=prepare(d,st.session_state.career,lo,hi,d.loc[d.county_fips==origin].iloc[0]); weights=st.session_state.weights; results=rank(filter_data(prepared),weights,st.session_state.get("community_saved","Any size"))
def navigate(page):
 st.session_state.nav=page
if page in ['Destination unlocked','The fork in the road','Explore the map'] and not st.session_state.get('completed'):
 st.info('Complete the county quiz first to unlock personalized results.'); st.button('Start quiz',on_click=navigate,args=('Plan your journey',),key='unlock_quiz')
elif page=='Welcome':
 banner('Life changes. Find where you belong.','From your first career to your next big adventure.')
 st.markdown('### Your next chapter starts here')
 for col,(title,desc,img) in zip(st.columns(3),[('Find your destination','Discover counties that match your priorities.','drive'),('Compare job offers','See what your salary can really buy.','career'),('Build your future','Explore retirement and family connections.','home')]):
  with col: banner(title,desc,img)
 st.markdown('### Choose your ride');
 for col,(v,label) in zip(st.columns(3),[('convertible','The Sun Chaser'),('wagon','The Classic'),('camper','The Wanderer')]):
  with col:
   st.image(str(ROOT/'assets'/f'{v}.svg'),use_container_width=True); st.button(label,key='ride_'+v,on_click=lambda v=v: st.session_state.update(vehicle=v),type='primary' if st.session_state.get('vehicle','convertible')==v else 'secondary',use_container_width=True)
 st.button('START YOUR JOURNEY →',on_click=navigate,args=('Plan your journey',),type='primary',use_container_width=True); st.metric('Counties in dataset',f'{len(d):,}');  st.caption('Designed for finance graduates. Built for life’s next chapter.')
elif page=='Plan your journey':
 filters()
 st.selectbox('What size community feels like home?', ['Any size','Small county (under 50,000)','Mid-size county (50,000–249,999)','Large county (250,000+)'],index=['Any size','Small county (under 50,000)','Mid-size county (50,000–249,999)','Large county (250,000+)'].index(st.session_state.get('community_saved','Any size')),key='community',on_change=lambda:st.session_state.update(community_saved=st.session_state.community),help='County population, not city or metro population. This is an optional eligibility filter.')
 with st.expander('Trip preferences · family location and climate'):
  st.selectbox('County where your loved ones live (used for quiz distance)',list(labels),index=list(labels).index(origin),format_func=labels.get,key='origin_widget',on_change=lambda: st.session_state.update(origin=st.session_state.origin_widget)); st.slider('Comfortable monthly temperature (°F)',0,110,(lo,hi),key='temps_widget',on_change=lambda: st.session_state.update(temps=st.session_state.temps_widget));
 mode=st.radio('Choose your route',['Express · 10 questions','Scenic · 20 questions'],index=st.session_state.get('route_index',0),horizontal=True); st.session_state.route_index=int(mode.startswith('Scenic')); qs=QUESTIONS+(EXTRA if mode.startswith('Scenic') else []); vehicle=st.session_state.get('vehicle','convertible')
 key='journey_'+mode
 if key not in st.session_state: st.session_state[key]={'index':0,'answers':{}}
 journey=st.session_state[key]; i=journey['index']; total=len(qs)
 if i<total:
  stop,q,opts=qs[i]; img=next((v for k,v in [('Career','career'),('Budget','budget'),('Friday','night'),('Drive','drive'),('People','people'),('Scenic','weather'),('Diner','food'),('Home','home')] if k in stop),'final'); banner(stop,f'Stop {i+1} of {total}',img); st.subheader(q)
  for j,(label,value) in enumerate(opts):
   if j%2==0: cols=st.columns(2)
   with cols[j%2]:
    if st.button(f'{chr(65+j)}  ·  {label}',key=f'{key}_{i}_{j}',use_container_width=True,type='primary' if journey['answers'].get(i)==j else 'secondary'):
     journey['answers'][i]=j; journey['index']=i+1; st.rerun()
  if st.button('← Previous stop',disabled=i==0): journey['index']-=1; st.rerun()
 else:
  answers=[qs[j][2][journey['answers'][j]][1] for j in range(total)]; st.session_state.career=answers[0]; st.session_state.weights=dict(Counter(v for v in answers[1:] if v in FACTORS)) or {'salary':1}; st.session_state.completed=True
  banner('Destination unlocked!','Your personalized route is ready.','career'); weights_chart(st.session_state.weights); st.button('REVEAL MY DESTINATIONS →',on_click=navigate,args=('Destination unlocked',),type='primary',use_container_width=True)
  if st.button('Review last answer'): journey['index']-=1; st.rerun()
  if st.button('Start over'): st.session_state.pop(key); st.rerun()
 road(i,total,vehicle)
 st.caption('Each measurable answer adds one point to its factor; no-priority answers add none. Four choices per stop.')
elif page=='Destination unlocked':
 filters()
 st.title('Destination unlocked'); st.caption(f'{len(results):,} eligible counties; {len(d)-len(results):,} excluded for missing active factors or active filters.');
 if len(results):
  top=results.iloc[0]; banner('Greetings from '+top.county+', '+top.state,'Your top county match · stylized city artwork, not a depiction of this county','destination');
  name,tag,basis,profile_scores=lifestyle(weights)
  st.markdown(f'<div class="profilecard"><small>YOUR ADULTING PROFILE</small><h2>{name}</h2><p>{tag}</p><p>Based on: {basis}</p></div>',unsafe_allow_html=True)
  st.caption('A descriptive summary of your quiz priorities, not a psychological assessment. It does not change county scores. Quiet weekends are not directly measured.')
  with st.expander('How your lifestyle profile was chosen'):
   st.write('Each category sums the points assigned to its factors. A tie produces Balanced Adventurer.')
   st.markdown(pd.DataFrame({'Lifestyle':list(profile_scores),'Priority points':list(profile_scores.values())}).to_html(index=False),unsafe_allow_html=True)
  a,b,c=st.columns(3); a.metric('Personalized fit',f'{top.fit:.0f}/100'); b.metric('Regional median annual pay',money(top.salary)); c.metric('Typical monthly rent',money(top.rent_sep2026)); st.caption('Flagged regional wage estimates are withheld. Pay is the regional median for your selected occupation, not an entry-level offer. Rent is the September 2026 Zillow estimate.')
  st.subheader('Your destination dashboard')
  a,b=st.columns(2); a.metric('County average annual pay · 2024',money(top.qcew_all_annual_pay_2024)); b.metric('County median household income',money(top.median_household_income)); st.caption('County pay: BLS QCEW all industries, 2024. Household income: ACS 2020–2024. Neither is occupation-specific. Regional occupational pay is assigned using the county’s BLS wage area: '+str(top.wage_region_name)+'.')
  st.selectbox('Refine by county population', ['Any size','Small county (under 50,000)','Mid-size county (50,000–249,999)','Large county (250,000+)'],index=['Any size','Small county (under 50,000)','Mid-size county (50,000–249,999)','Large county (250,000+)'].index(st.session_state.get('community_saved','Any size')),key='refine_community',on_change=lambda:st.session_state.update(community_saved=st.session_state.refine_community))
  a,b,c=st.columns(3); a.metric('County population',f'{top.population:,.0f}'); b.metric('Full-service restaurants',f'{top.full_service_restaurants:,.0f}' if pd.notna(top.full_service_restaurants) else 'Unavailable'); c.metric('Finance establishments',f'{top.finance_establishments:,.0f}' if pd.notna(top.finance_establishments) else 'Unavailable')
  chartdata=results.head(10).assign(Destination=lambda x:x.county+' · '+x.state)
  st.plotly_chart(px.bar(chartdata,x='fit',y='Destination',orientation='h',color='fit',color_continuous_scale=['#ffb703','#ff6577','#147d83'],range_x=[0,100],labels={'fit':'Fit / 100'}).update_layout(yaxis={'autorange':'reversed'},coloraxis_showscale=False),use_container_width=True)
  st.plotly_chart(px.scatter_geo(chartdata,lat='latitude',lon='longitude',hover_name='Destination',color='fit',scope='usa',color_continuous_scale='Turbo',size='population',size_max=25),use_container_width=True)
  st.caption('Marker size represents county population. Establishment counts measure availability, not quality.')
  national(prepared,top,weights)
  favorites(d,labels,results)
  st.download_button('Download personalized travel report',report(results,weights,st.session_state.career),'travel_passport.html','text/html',key='personal_report')
  st.subheader('Your top destinations'); t=results.head(30).copy(); table=pd.DataFrame({'Rank':range(1,len(t)+1),'County':t.county.values,'State':t.state.values,'Population':t.population.map(lambda x:f'{x:,.0f}').values,'Fit / 100':t.fit.map(lambda x:f'{x:.0f}').values,'Regional annual pay':t.salary.map(money).values,'Typical monthly rent':t.rent_sep2026.map(money).values}); st.markdown(table.to_html(index=False),unsafe_allow_html=True)
  st.download_button('Download full rankings (CSV)',results.to_csv(index=False),'destinations.csv',key='rankings_download'); weights_chart(weights)
  st.button('How this works · scoring and sources',key='results_methodology',on_click=navigate,args=('How this works',))
  st.button('Compare two counties →',on_click=navigate,args=('The fork in the road',),type='primary',use_container_width=True)
 else:
  st.warning('No eligible counties. Change your priorities, career filters or community size.')
  st.button('Adjust quiz preferences',on_click=navigate,args=('Plan your journey',))
elif page=='Explore the map':
 st.title('Explore the map'); st.plotly_chart(px.scatter_geo(results,lat='latitude',lon='longitude',color='fit',hover_name='county',scope='usa',color_continuous_scale='Viridis'),use_container_width=True)
elif page=='The fork in the road':
 banner('Compare two counties','Two destinations. One informed decision.','drive'); ids=list(labels); defaults=results.county_fips.tolist(); a=st.selectbox('First county',ids,index=ids.index(defaults[0]) if defaults else 0,format_func=labels.get); b=st.selectbox('Second county',ids,index=ids.index(defaults[1]) if len(defaults)>1 else 1,format_func=labels.get); c=prepared.set_index('county_fips'); rows=[]
 st.caption('County average annual pay (all industries) versus regional occupation pay are distinct measures.')
 ca,cb=st.columns(2); ca.metric(labels[a]+' · county average pay',money(c.loc[a,'qcew_all_annual_pay_2024'])); cb.metric(labels[b]+' · county average pay',money(c.loc[b,'qcew_all_annual_pay_2024']))
 for cid in dict.fromkeys([a,b]):
  if c.loc[cid,'salary_flag']: st.warning(labels[cid]+': regional wage estimate withheld under the reliability rule; original median '+money(c.loc[cid,'salary_original'])+'.')
 st.caption('Adjusted business densities use a population floor of 50,000; covered CBP blanks score as zero. Flagged regional wages are withheld.')
 for k in dict.fromkeys(list(weights)+['salary','rent','home','commute','growth']):
  label,col,higher,source=FACTORS[k]; col=col or 'salary'; rows.append({'Factor':label,labels[a]:format_factor(k,c.loc[a,col]),labels[b] if a!=b else labels[b]+' (B)':format_factor(k,c.loc[b,col]),'Preference':'Higher' if higher else 'Lower'})
 st.markdown(pd.DataFrame(rows).to_html(index=False),unsafe_allow_html=True); scores=results.set_index('county_fips').fit; chart=pd.DataFrame({'County':[labels[a],labels[b]],'Fit':[scores.get(a,float('nan')),scores.get(b,float('nan'))]}); st.plotly_chart(px.bar(chart,x='County',y='Fit',range_y=[0,100],color='County',color_discrete_sequence=['#147d83','#f28c28']).update_layout(showlegend=False),use_container_width=True); st.caption('Missing active data means no fit score, except covered CBP blanks score as zero. Flagged wages are unavailable.'); st.button('Return to my destinations',on_click=navigate,args=('Destination unlocked',),key='back_results')
elif page=='Road trip budget':
 banner('Road trip budget','Make your next paycheck go further.','budget'); county=st.selectbox('County',list(labels),format_func=labels.get); r=prepared.set_index('county_fips').loc[county]; salary=st.number_input('Annual salary ($)',min_value=0.,value=float(r.salary) if pd.notna(r.salary) else None); rent=st.number_input('Monthly rent ($)',min_value=0.,value=float(r.rent_sep2026) if pd.notna(r.rent_sep2026) else None); tax=st.slider('Estimated effective tax (%)',0,50,23); other=st.number_input('Other monthly expenses ($)',min_value=0.,value=1400.); st.metric('Estimated monthly cash remaining ($)',f'{salary/12*(1-tax/100)-rent-other:,.0f}' if salary is not None and rent is not None else 'Enter missing inputs'); st.caption('Simplified estimate; missing source values require manual input.');
elif page in ['The Career Crossroads','The Road Back Home','The Retirement Highway']:
 show(page,d,labels,results)
elif page=='Travel passport':
 st.title('Your travel passport'); favorites(d,labels,results)
 if st.session_state.get('completed'): st.download_button('Download personalized travel report',report(results,weights,st.session_state.career),'travel_passport.html','text/html',key='passport_report')
else:
 show_methodology(d,prepared,weights,results,section=page)
