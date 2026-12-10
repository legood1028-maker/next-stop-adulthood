from pathlib import Path
import json
import pandas as pd
import streamlit as st
from scoring import FACTORS
ROOT=Path(__file__).parent

def show_methodology(d,prepared,weights,results,section="How this works"):
    meta=json.loads((ROOT/'data_processed/methodology.json').read_text(encoding='utf-8'))
    st.title(section)
    st.subheader('Behind the Road · Data, methodology & limitations')
    st.write('A transparent county-level decision aid for finance graduates. Scores reflect your preferences, not a universal ranking of places to live.')
    a,b,c=st.columns(3)
    a.metric('County records',f'{len(d):,}'); b.metric('Source fields',len(d.columns)); c.metric('Eligible for your ranking',f'{len(results):,}')
    st.caption(f'{len(d)-len(results):,} counties excluded for missing active data or active filters. FIPS unique: {d.county_fips.is_unique}; five-digit identifiers: {d.county_fips.str.fullmatch(r"[0-9]{5}").all()}.')
    if section == 'How this works':
        st.header('1. How your answers become scores')
        st.write('Each scored answer adds one point to its factor. Career selection chooses the regional occupation wage series; no-priority choices add no points. Positive weights are divided by their sum. Before completing the quiz, the default weights are salary, rent and growth equally. If no measurable priority is selected, salary is used.')
        st.write('An optional county population filter uses ACS 2020–2024 population: under 50,000; 50,000–249,999; or 250,000+. These are user-selected county-size bands, not official urban classifications. Counties outside the selected band or missing any active factor are excluded, except covered-county CBP blanks which receive a conservative zero scoring count. Within eligible counties, each factor receives an average rank for ties, ordered from worst to best. Percentile = 100 × (rank − 1) / (N − 1); one eligible county receives 100. The fit score is the weighted mean of these percentiles. Equal fit scores are sorted by FIPS. Changing active factors can change the eligible comparison population.')
        st.write('Optional career filters require a minimum regional occupational median, minimum county finance establishment count, or positive historical employment growth. These are not job vacancy measures. National factor percentiles use all counties with available data before filters, with the same preference direction and average ties.')
        st.write('CBP: a county present anywhere in the 2023 CBP file receives zero for a missing business type for scoring only (the true count may be zero, one or two). Counties absent from the entire file remain missing. Adjusted density = scoring count × 10,000 / max(county population, 50,000). This stabilizes small-county rates using the lower bound of our medium population band; it is a modeling choice, not an observed rate. Raw counts and rates remain in the master data and ranking export.')
        st.write('OEWS: regional medians at or above $213,940, or with an available 25th percentile at or above the median or 75th percentile at or below the median, are flagged and withheld from scoring and salary defaults. This conservative heuristic identifies top-coded or collapsed distributions, not proven small samples. No state substitute is invented. Missing or flagged salary excludes a county only when salary is active or a minimum salary filter is used.')
        rows=[]
        for k,(label,col,higher,source) in FACTORS.items():
            field=col or 'salary'; n=int(prepared[field].notna().sum()); rows.append([label,'Higher' if higher else 'Lower',source,round(100*weights.get(k,0)/sum(weights.values()),2),n,round(100*n/len(d),1)])
        factors=pd.DataFrame(rows,columns=['Factor','Better when','Source / period','Current weight (%)','Available counties','Coverage (%)'])
        st.markdown(factors.to_html(index=False),unsafe_allow_html=True)
    if section == 'Data sources & verification':
        st.header('2. Works cited and original datasets')
        st.caption('Source registry reproduced from the project master workbook. Periods are data vintages, not independently verified download dates.')
        for r in meta['Works Cited']:
            with st.expander(r['Organization / dataset']+' · '+r['Data period']):
                st.markdown(f"[Open original source]({r['Source URL']})")
                st.write('Original file: '+r['Original filename'])
                for f in r['Local file checks']:
                    st.caption('SHA-256 · '+f['filename']); st.code(f['sha256'],language=None)
        st.header('3. Data validation and reproducibility')
        audit=(ROOT/'data_processed/Portfolio_Audit.txt').read_text(encoding='utf-8')
        with st.expander('Portfolio audit results'): st.text(audit)
        st.download_button('Download portfolio audit',audit,'Portfolio_Audit.txt',key='portfolio_audit')
        st.write('County FIPS is preserved as five-character text. County data are joined by FIPS; occupational wage estimates are joined through the BLS regional geography mapping. Climate records use translated NOAA identifiers. The source hashes identify the archived files, not proof of independent source accuracy.')
        coverage=pd.DataFrame({'Field':d.columns,'Available':d.notna().sum().values,'Missing':d.isna().sum().values}); coverage['Coverage (%)']=(100*coverage.Available/len(d)).round(2)
        st.download_button('Download field coverage audit',coverage.to_csv(index=False),'coverage_audit.csv',key='method_coverage')
        with st.expander('Inspect all field definitions and coverage'):
            dictionary=pd.DataFrame(meta['Data Dictionary']).drop(columns=['Direction (proposed)'],errors='ignore').merge(coverage,on='Field',how='left'); st.markdown(dictionary.to_html(index=False),unsafe_allow_html=True)
        st.download_button('Download source registry',pd.DataFrame(meta['Works Cited']).drop(columns=['Local file checks']).to_csv(index=False),'source_registry.csv',key='method_sources')
    if section == 'Limitations & assumptions':
        st.header('4. Limitations and responsible interpretation')
        for title,body in [
            ('Geography and timing','County boundaries and source years differ. County-level averages conceal neighborhood variation. Connecticut planning regions and other unmatched climate geographies are not imputed.'),
            ('Housing and missing data',f"Rent is available for {d.rent_sep2026.notna().sum():,} of {len(d):,} counties. Zillow indices are typical market estimates, not guaranteed listings or total housing costs. Exclusion can favor better-covered markets."),
            ('Career and income','Flagged high-end or collapsed wage distributions are withheld; the heuristic does not establish sample size and other estimates may still be uncertain. OEWS wages are regional occupation medians, not county-specific or entry-level offers. QCEW measures broad industry averages. Household income is not individual salary. Employment growth is historical, not a forecast.'),
            ('Lifestyle and transportation','Adjusted business densities use a 50,000-person denominator floor and conservative zero for covered-county blanks; these assumptions may understate small-county amenities. Raw business counts per 10,000 residents measure establishment density, not quality, ratings, safety, opening hours or actual job vacancies. Commute shares do not measure congestion or transit quality. ACS estimates have sampling uncertainty; margins of error are not modeled.'),
            ('Climate and family','Comfortable months use 2015–2024 monthly mean temperatures with all 12 months required; extremes and humidity are not measured. Family distances are straight-line between county representative points, not driving times.'),
            ('Financial projections','Budget and job comparisons use user-entered effective taxes and expenses, not a full tax model. Retirement assumes constant growth, returns, inflation, full vesting, dollar-for-dollar match up to the entered cap, year-end contributions and editable fixed contribution limits. No catch-up contributions, withdrawal taxes or guaranteed returns. The 4% withdrawal illustration is not financial advice.'),
            ('Audit status','Structural and coverage checks are reproducible here. Archived ACS, Zillow, Gazetteer, USDA and CBP values were reconciled; remaining sources and confirmation of which source is new relative to the original class table remain pending. Source hashes do not establish that every transformation is correct.')]:
            st.markdown('**'+title+'** — '+body)
