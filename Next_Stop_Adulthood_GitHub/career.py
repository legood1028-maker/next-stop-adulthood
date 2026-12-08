import math
import pandas as pd
import streamlit as st
import plotly.express as px
from ui import banner

def distance(a,b):
    x,y,u,v=map(math.radians,[a.latitude,a.longitude,b.latitude,b.longitude])
    h=math.sin((u-x)/2)**2+math.cos(x)*math.cos(u)*math.sin((v-y)/2)**2
    return 3958.8*2*math.asin(math.sqrt(min(1,max(0,h))))

def retirement(salary, employee, match, age, end, balance, growth, returns, inflation, employee_limit, total_limit):
    rows=[(age,balance,0.,0.)]; e=m=0.
    for year in range(end-age):
        ec=min(salary*employee/100,employee_limit,total_limit)
        mc=min(salary*match/100,ec,max(0,total_limit-ec))
        e+=ec; m+=mc; balance=balance*(1+returns/100)+ec+mc
        rows.append((age+year+1,balance,e,m)); salary*=1+growth/100
    return pd.DataFrame(rows,columns=['Age','Balance','Employee','Employer']).set_index('Age')

def show(page,d,labels,results):
    counties=d.set_index('county_fips'); ids=list(labels)
    if page=='The Career Crossroads':
        banner('Job Offer Showdown','Two careers. Two possible futures.','career'); st.caption('Two offers. Two destinations. One big decision.')
        offers=[]
        for i,col in enumerate(st.columns(2)):
            with col:
                k=f'offer{i}'; name=st.text_input('Company',f'Company {chr(65+i)}',key=k+'name'); county=st.selectbox('County',ids,index=i,format_func=labels.get,key=k+'county'); r=counties.loc[county]
                salary=st.number_input('Base salary ($)',0.,value=80000.+15000*i,key=k+'salary'); bonus=st.number_input('Annual bonus ($)',0.,value=0.,key=k+'bonus'); relocation=st.number_input('One-time relocation payment ($)',0.,value=0.,key=k+'reloc'); emp=st.number_input('Employee contribution (%)',0.,100.,8.5,key=k+'emp'); match=st.number_input('Dollar-for-dollar match cap (%)',0.,100.,5.,key=k+'match'); tax=st.number_input('Effective tax on gross pay (%)',0.,100.,23.,key=k+'tax'); default=r.rent_sep2026
                rent=st.number_input('Monthly housing cost ($)',min_value=0.,value=float(default) if pd.notna(default) else None,key=k+'rent'); other=st.number_input('Other monthly expenses ($)',0.,value=1400.,key=k+'other'); moving=st.number_input('One-time moving costs ($)',0.,value=0.,key=k+'moving')
                if pd.isna(default): st.caption('Published rent unavailable. Enter your own housing cost.')
                fit=results.loc[results.county_fips==county,'fit']; contribution=salary*emp/100; employer=salary*min(emp,match)/100; take=(salary+bonus)*(1-tax/100)-contribution; cash=None if rent is None else take-12*(rent+other)
                offers.append(dict(name=name,county=county,salary=salary,employee=emp,match=match,bonus=bonus,comp=salary+bonus+employer,take=take/12,cash=cash,first=None if cash is None else cash+relocation*(1-tax/100)-moving,employer=employer,fit=None if fit.empty else float(fit.iloc[0])))
        st.session_state['offers']=offers
        if all(o['cash'] is not None for o in offers):
            winner=max(offers,key=lambda o:o['cash']); st.success(f"Cash savings winner: {winner['name']} · ${abs(offers[0]['cash']-offers[1]['cash']):,.0f} annual advantage")
        keys={'comp':'Recurring compensation','take':'Monthly take-home estimate','cash':'Annual cash savings','first':'First-year cash savings','employer':'Employer retirement contribution','fit':'County fit (0–100)'}
        table=pd.DataFrame({f['name']+f' ({chr(65+i)})':{label:f[k] for k,label in keys.items()} for i,f in enumerate(offers)})
        st.markdown(table.apply(lambda col: ["Unavailable" if pd.isna(v) else (f"{v:.0f}/100" if k=="County fit (0–100)" else f"${v:,.0f}") for k,v in col.items()]).to_html(na_rep="Unavailable"),unsafe_allow_html=True); st.download_button('Download offer comparison',table.to_csv(),'offer_comparison.csv',key='offer_download'); st.caption('Simplified gross-pay tax estimate; no payroll tax breakdown, contribution caps or pretax deduction adjustment in this cash-flow model. Match assumes full vesting. Fit uses current quiz weights.')
    elif page=='The Road Back Home':
        banner('The Road Back Home','Stay connected to the people who matter.','home'); st.caption('Your people. Your places.'); count=st.number_input('Number of loved ones or groups',1,10,2); people=[]
        for i in range(count):
            a,b,c,e=st.columns([2,3,1,1]); name=a.text_input('Nickname',f'Loved one {i+1}',key=f'pn{i}'); county=b.selectbox('Home county',ids,format_func=labels.get,key=f'pc{i}'); weight=c.number_input('Importance',1,5,3,key=f'pw{i}'); limit=e.number_input('Preferred miles',0,5000,300,key=f'pl{i}'); people.append((name,county,weight,limit))
        defaults=st.session_state.get('offers',[]); choices=[st.selectbox(f'Destination {i+1}',ids,index=ids.index(defaults[i]['county']) if len(defaults)>i else i,format_func=labels.get,key=f'fd{i}') for i in range(2)]
        rows=[]
        for name,county,w,limit in people:
            row={'Loved one':name,'Importance':w,'Preferred miles':limit}
            for i,c in enumerate(choices):
                miles=distance(counties.loc[c],counties.loc[county]); row[f'Destination {i+1} miles']=round(miles,1); row[f'Destination {i+1} within preference']=miles<=limit
            rows.append(row)
        t=pd.DataFrame(rows); st.markdown(t.to_html(index=False),unsafe_allow_html=True)
        for i,c in enumerate(choices): st.metric(labels[c],f'{(t[f"Destination {i+1} miles"]*t.Importance).sum()/t.Importance.sum():,.1f} weighted miles')
        plot=t.melt(id_vars=['Loved one'],value_vars=['Destination 1 miles','Destination 2 miles'],var_name='Destination',value_name='Miles'); st.plotly_chart(px.bar(plot,x='Loved one',y='Miles',color='Destination',barmode='group',color_discrete_sequence=['#087f8c','#ff6577'],title='Distance to your people').update_yaxes(tickformat=',.0f'),use_container_width=True)
        points=pd.DataFrame([{'Place':name,'Latitude':counties.loc[c].latitude,'Longitude':counties.loc[c].longitude,'Type':'Loved one'} for name,c,w,l in people]+[{'Place':labels[c],'Latitude':counties.loc[c].latitude,'Longitude':counties.loc[c].longitude,'Type':'Destination'} for c in choices]); st.plotly_chart(px.scatter_geo(points,lat='Latitude',lon='Longitude',hover_name='Place',color='Type',scope='usa',color_discrete_sequence=['#ff6577','#087f8c'],title='Your connection map'),use_container_width=True)
        st.caption('Distances between Census county representative points, not road distances or travel times.'); st.download_button('Download family comparison',t.to_csv(index=False),'family_comparison.csv',key='family_download')
    else:
        banner('The Retirement Highway','Your future at 65 starts today','final'); st.caption('Your journey to financial freedom'); age=st.number_input('Current age',18,84,22); end=st.number_input('Retirement age',age+1,85,max(65,age+1)); balance=st.number_input('Current 401(k) balance ($)',0.,value=0.); growth=st.slider('Annual salary growth (%)',0.,8.,3.); returns=st.slider('Annual investment return (%)',-5.,12.,7.); inflation=st.slider('Annual inflation (%)',0.,8.,2.5); employee_limit=st.number_input('Assumed annual employee contribution cap ($)',0.,value=24500.); total_limit=st.number_input('Assumed combined contribution cap ($)',0.,value=72000.); st.caption('Editable fixed-dollar scenario caps, not a prediction of future IRS limits. Catch-up contributions not modeled.')
        offers=st.session_state.get('offers',[]); frames=[]
        for i,col in enumerate(st.columns(2)):
            with col:
                o=offers[i] if len(offers)>i else {}; st.subheader(o.get('name',f'Offer {i+1}')); salary=st.number_input('Starting salary ($)',0.,value=float(o.get('salary',80000+15000*i)),key=f'rs{i}'); emp=st.number_input('Employee contribution (%)',0.,100.,float(o.get('employee',8.5)),key=f're{i}'); match=st.number_input('Match cap (%)',0.,100.,float(o.get('match',5)),key=f'rm{i}'); p=retirement(salary,emp,match,age,end,balance,growth,returns,inflation,employee_limit,total_limit); frames.append(p); final=p.iloc[-1]; real=final.Balance/(1+inflation/100)**(end-age); st.metric(f'401(k) at {end}',f'${final.Balance:,.0f}'); st.write(f'In today’s dollars: ${real:,.0f}'); st.write(f'Employee: ${final.Employee:,.0f} · Employer: ${final.Employer:,.0f}'); st.write(f'Investment growth: ${final.Balance-balance-final.Employee-final.Employer:,.0f}'); st.write(f'Illustrative 4% monthly withdrawal in today’s dollars: ${real*.04/12:,.0f}')
                st.markdown('#### Your savings milestones')
                for m in [10000,100000,500000,1000000,2000000,5000000]:
                    hits=p.index[p.Balance>=m]; reached=len(hits)>0
                    st.markdown(f'<div style="background:{"#d7f7e8" if reached else "#eef2f7"};color:#16354a;border-radius:12px;padding:12px;margin:6px 0;border-left:5px solid {"#13a67b" if reached else "#aab5c4"}"><strong>${m:,}</strong> <span style="float:right">{"Age "+str(int(hits[0])) if reached else "Beyond projection"}</span></div>',unsafe_allow_html=True)
        parts=pd.DataFrame([{'Offer':f'Offer {i+1}','Starting balance':balance,'Employee contributions':p.iloc[-1].Employee,'Employer contributions':p.iloc[-1].Employer,'Investment growth':p.iloc[-1].Balance-balance-p.iloc[-1].Employee-p.iloc[-1].Employer} for i,p in enumerate(frames)]); st.plotly_chart(px.bar(parts,x='Offer',y=['Starting balance','Employee contributions','Employer contributions','Investment growth'],title='What builds your retirement balance',color_discrete_sequence=['#2458a5','#087f8c','#ffb703','#ff6577'],labels={'value':'Dollars','variable':'Component'}).update_yaxes(tickprefix='$',tickformat=',.0f'),use_container_width=True)
        if st.checkbox('Animate my investment journey',key='animate_retirement'):
            animated=pd.DataFrame([{'Age':int(age_i),'Offer':f'Offer {i+1}','Balance':float(p.loc[age_i,'Balance'])} for i,p in enumerate(frames) for age_i in p.index])
            fig=px.bar(animated,x='Offer',y='Balance',color='Offer',animation_frame='Age',range_y=[0,max(1,animated.Balance.max()*1.1)],color_discrete_sequence=['#087f8c','#ff6577'],title='Watch your projected balance grow').update_yaxes(tickprefix='$',tickformat=',.0f')
            st.plotly_chart(fig,use_container_width=True)
        chart=pd.concat([p.Balance.rename(f'Offer {i+1}') for i,p in enumerate(frames)],axis=1); st.plotly_chart(px.line(chart,labels={"value":"401(k) balance ($)","variable":"Offer"},color_discrete_sequence=["#087f8c","#ff6577"]),use_container_width=True); st.download_button('Download retirement projection',chart.to_csv(),'retirement.csv',key='retirement_download'); st.caption('Constant assumptions, year-end contributions, full vesting and dollar-for-dollar match. No withdrawal taxes or guaranteed returns.')
