"""Optional Streamlit interface. Run: python -m streamlit run app.py"""
import os,json
from datetime import date
import pandas as pd
import streamlit as st
from src.ingestion import read_workbook,SAMPLE,Signal
from src.pipeline import process,summary,csv_bytes
st.set_page_config(page_title='HydronicS Lead Intelligence',layout='wide')
st.title('HydronicS Lead Intelligence')
st.caption('Danfoss interview prototype | fictional data | human approval before outreach')
with st.sidebar:
    upload=st.file_uploader('Workbook (.xlsx)',type=['xlsx'])
    ref=st.date_input('Reference date',date(2026,12,7))
    mode=st.radio('Classification mode',['Offline rules (not AI)','Live LLM / cache'])
    endpoint=st.text_input('OpenAI-compatible base URL',os.getenv('LLM_ENDPOINT','http://localhost:11434/v1'))
    model=st.text_input('Model',os.getenv('LLM_MODEL','qwen2.5:7b'))
    key=st.text_input('API key (optional)',type='password',value=os.getenv('LLM_API_KEY',''))
    force=st.checkbox('Bypass LLM cache')
    run=st.button('Process workbook',type='primary')
try: signals,team,offers=read_workbook(upload or SAMPLE)
except Exception as e: st.error(str(e));st.stop()
if run or 'rows' not in st.session_state:
    bar=st.progress(0,text='Processing signals')
    st.session_state.rows=process(signals,team,offers,ref,'llm' if run and mode.startswith('Live') else 'offline',endpoint,model,key,force,lambda i,n:bar.progress(i/n,text=f'Processing {i}/{n}'))
    bar.empty()
rows=st.session_state.rows; counts=summary(rows)
st.info('Displayed results: '+', '.join(sorted({r['origin'] for r in rows}))+' | Reference: '+str(rows[0]['reference_date'] if rows else ref)+'. Click Process workbook to apply settings.')
cols=st.columns(6)
for c,(k,label) in zip(cols,[('signals','Signals'),('unique_relevant','Unique relevant'),('qualified','Qualified'),('nurture','Nurture'),('review','Review'),('duplicates','Duplicates')]): c.metric(label,counts[k])
inbox,review,live,method=st.tabs(['Lead inbox','Review queue','Test a new signal','Method & evaluation'])
def table_view(items):
    if not items: st.info('No matching signals.');return
    items=sorted(items,key=lambda r:(r['status']!='Qualified',-(r['score'] or 0),r['id']))
    df=pd.DataFrame([{k:r[k] for k in ['id','organisation','country','segment','status','priority','score','owner','deadline']} for r in items]);st.dataframe(df,use_container_width=True,hide_index=True)
    selected=st.selectbox('Open lead card',list(range(len(items))),format_func=lambda i:items[i]['id']+' | '+(items[i]['organisation'] or 'Unknown organisation'),key='select_'+str(items[0]['id'])+'_'+str(len(items)))
    card(items[selected])
def card(r):
    st.subheader(r['organisation'] or 'Unknown organisation');st.caption(f"{r['id']} | {r['country']} | {r['segment']} | {r['origin']}")
    a,b,c,d=st.columns(4);a.metric('Status',r['status']);b.metric('Score',str(r['score'])+'/100' if r['score'] is not None else 'Not scored');c.metric('Deadline',r['deadline'] or 'Unknown');d.metric('Project value',f"EUR {r['value_eur']:,.0f}" if r['value_eur'] is not None else 'Unknown')
    st.write('**Classification:** '+r['reason']);st.write('**Priority:** '+r['priority_reason']);st.write('**Owner:** '+(r['owner'] or 'Unassigned')+' — '+r['routing_reason']);st.write('**Next action:** '+r['next_action']);st.write('**Solution area:** '+r['solution_area']);st.caption('Potential project value is not Danfoss revenue. No message is sent.')
    if r['error']:st.warning(r['error'])
    for ev in r['supporting_evidence']:
        with st.expander(ev['id']+' | '+ev['source'],expanded=True):
            for q in ev['quotes']:st.text(q)
    for s in r['solution_sources']:st.markdown(f"[{s['title']}]({s['url']}) — {s['scope']}")
with inbox:
    c1,c2,c3=st.columns(3); seg=c1.selectbox('Segment',['All']+sorted(set(r['segment'] for r in rows)));status=c2.selectbox('Status',['All']+sorted(set(r['status'] for r in rows))); owner=c3.selectbox('Owner',['All']+sorted(set(r['owner'] for r in rows if r['owner'])))
    items=[r for r in rows if (seg=='All' or r['segment']==seg) and (status=='All' or r['status']==status) and (owner=='All' or r['owner']==owner)];table_view(items)
    st.download_button('Export displayed signals',csv_bytes(items),'leads.csv','text/csv')
with review:table_view([r for r in rows if r['status']=='Review required'])
with live:
    st.write('Test a fictional, previously unseen input with the selected classification mode.')
    with st.form('new'):
        country=st.text_input('Country','Germany');org=st.text_input('Organisation','Example Office GmbH');city=st.text_input('City','Munich');role=st.text_input('Contact role','Project manager');text=st.text_area('Raw signal','Tender: hydronic balancing of office heating. Deadline 15 Jan 2027.'); submit=st.form_submit_button('Classify new signal')
    if submit:
        st.session_state.new=process([Signal('NEW-001',ref.isoformat(),'Manual demo',country,city,org,text,None,role)],team,offers,ref,'llm' if mode.startswith('Live') else 'offline',endpoint,model,key,force)[0]
    if 'new' in st.session_state:card(st.session_state.new)
with method:
    st.write('Model interpretation → deterministic scoring, routing, deadline handling → evidence validation → review. Offline mode uses regex rules, not an LLM.')
    st.json(json.loads((SAMPLE.parent.parent/'config/scoring.json').read_text()));st.json(json.loads((SAMPLE.parent.parent/'outputs/evaluation.json').read_text()))
