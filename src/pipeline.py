import json,csv,io
from datetime import date
from src.ingestion import ROOT, SAMPLE, NR, read_workbook
from src.classifier import heuristic,llm_assess
from src.business import CONFIG,SOURCES,route,score,deduplicate,next_action,solutions

def process(signals,team,offers,ref=None,mode='offline',endpoint='',model='',key='',force=False,progress=None):
    ref=ref or date.fromisoformat(CONFIG['reference_date']); rows=[]; model_failed=False
    for i,s in enumerate(signals):
        error=''
        try:
            if mode=='llm' and model_failed: raise RuntimeError('Model circuit open after a failed request; rerun when service is available')
            if mode=='llm': a,origin=llm_assess(s,offers,endpoint,model,key,force=force)
            else: a,origin=heuristic(s),'Offline rules (not AI)'
        except RuntimeError as e:
            model_failed=True; a=heuristic(s); origin='Offline fallback after LLM failure'; error=str(e)
        total,priority,points,due,days,unclear,urgency,quality=score(s,a,ref)
        owner,email,why=route(s.country,a.segment,team)
        status=('Review required' if error or a.review else 'Not relevant' if a.segment==NR else 'Expired' if days is not None and days<0 else 'Review required' if not owner or unclear else 'Nurture' if a.intent in ('planning','indirect','approved') else 'Qualified')
        if a.segment!=NR and a.intent=='tender' and not due and not unclear: status='Review required' # tender exists; closing date missing
        row={**s.as_dict(),**a.model_dump(),'origin':origin,'error':error,'score':total if a.segment!=NR else None,'priority':priority if a.segment!=NR else 'Not scored','points':points,'urgency_basis':urgency,'quality_basis':quality,'deadline':due.isoformat() if due else None,'days_remaining':days,'deadline_unclear':unclear,'status':status,'owner':owner,'owner_email':email,'routing_reason':why,'canonical_id':s.id,'supporting_ids':[s.id],'supporting_evidence':[{'id':s.id,'quotes':a.evidence,'source':s.source}],'reference_date':ref.isoformat()}
        rows.append(row)
        if progress: progress(i+1,len(signals))
    deduplicate(rows)
    for r in rows:
        r['next_action']=next_action(r); r['solution_area']=solutions(r); r['solution_sources']=SOURCES.get(r['segment'],[])
        r['priority_reason']=('Not scored because relevance is not established.' if r['score'] is None else f"{r['priority']} heuristic priority ({r['score']}/100): solution fit {r['points']['fit']}, intent {r['points']['intent']}, urgency {r['points']['urgency']} ({r['urgency_basis'].replace('_',' ')}), information {r['points']['information']}. Status: {r['status']}.")
        r['outreach_allowed']=r['status']=='Qualified' and bool(r['owner'])
    return rows

def summary(rows):
    return {'signals':len(rows),'relevant_signals':sum(r['segment']!=NR for r in rows),'unique_relevant':sum(r['segment']!=NR and r['status']!='Duplicate' for r in rows),'qualified':sum(r['status']=='Qualified' for r in rows),'nurture':sum(r['status']=='Nurture' for r in rows),'review':sum(r['status']=='Review required' for r in rows),'expired':sum(r['status']=='Expired' for r in rows),'duplicates':sum(r['status']=='Duplicate' for r in rows),'not_relevant':sum(r['status']=='Not relevant' for r in rows)}

FIELDS=['id','organisation','country','city','segment','status','score','priority','owner','owner_email','deadline','days_remaining','value_eur','source','supporting_ids','canonical_id','reason','priority_reason','routing_reason','next_action','solution_area','origin','reference_date']
def csv_bytes(rows):
    f=io.StringIO(); w=csv.DictWriter(f,fieldnames=FIELDS,extrasaction='ignore'); w.writeheader()
    for r in rows:
        d={k:('; '.join(v) if isinstance(v,list) else v) for k,v in r.items() if k in FIELDS}
        # Avoid spreadsheet formula injection in exported text fields.
        for k in FIELDS:
            if isinstance(d.get(k),str) and d[k].lstrip().startswith(('=','+','-','@')): d[k]="'"+d[k]
        w.writerow(d)
    return f.getvalue().encode('utf-8-sig')

def save_outputs(rows,out=None):
    out=out or ROOT/'outputs'; out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'qualified_leads.csv').write_bytes(csv_bytes([r for r in rows if r['status']=='Qualified']))
    (out/'all_signals.csv').write_bytes(csv_bytes(rows))
    (out/'summary.json').write_text(json.dumps(summary(rows),indent=2))
