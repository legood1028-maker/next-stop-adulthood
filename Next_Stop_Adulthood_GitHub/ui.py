import streamlit as st
import base64, html
from pathlib import Path
import plotly.express as px
import pandas as pd
A=Path(__file__).parent/'assets'
def art(name):
 return 'data:image/svg+xml;base64,'+base64.b64encode((A/(name+'.svg')).read_bytes()).decode()
def banner(title,subtitle,name='hero'):
 st.markdown(f'<div class="postcard" style="background-image:linear-gradient(90deg,#16354aee 0%,#16354a66 48%,transparent 85%),url({art(name)})"><small>✦ NEXT STOP / ADULTHOOD ✦</small><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',unsafe_allow_html=True)
def weights_chart(weights):
 from scoring import FACTORS
 t=pd.DataFrame({'Priority':[FACTORS[k][0] for k in weights],'Weight':[v/sum(weights.values())*100 for v in weights.values()]}); st.plotly_chart(px.bar(t,x='Weight',y='Priority',orientation='h',color_discrete_sequence=['#245b55']).update_layout(xaxis_title='Weight (%)',yaxis_title='',paper_bgcolor='#ffffff',plot_bgcolor='#ffffff',font_color='#283e4c'),use_container_width=True)
def road(index,total,vehicle):
 pct=100*index/total
 previous=100*max(0,index-1)/total
 st.markdown(f'<style>@keyframes roadMove{{from{{left:calc({previous}% - {previous}px)}}to{{left:calc({pct}% - {pct}px)}}}} .car{{animation:roadMove .65s ease-out both}} @media(prefers-reduced-motion:reduce){{.car{{animation:none}}}}</style><div class="roadwrap"><div class="roadlabel">MILE {index} / {total} <span>{pct:.0f}% COMPLETE</span></div><div class="road"><div class="car" style="left:calc({pct}% - {pct*1.0}px)"><img src="{art(vehicle)}" alt="Your vehicle"></div></div><div class="roadlabel">START <span>DESTINATION ★</span></div></div>',unsafe_allow_html=True)
def radio():
 st.markdown('### Golden Hour FM 94.7')
 st.audio(str(A/'golden_hour_original.wav'),format='audio/wav',loop=True)
 st.caption('Original instrumental · press play. Playback may reset when navigating.')
def money(x):
 return 'Unavailable' if pd.isna(x) else f'${x:,.0f}'
def format_factor(k,x):
 if pd.isna(x): return 'Unavailable'
 if k in ['salary','rent','home']: return money(x)
 if k in ['growth','young','education','transit','drive']: return f'{x:.1f}%'
 if k=='commute': return f'{x:.0f} min'
 if k=='distance': return f'{x:,.0f} mi'
 if k=='climate': return f'{x:.0f} months'
 return f'{x:.1f} per 10,000'
