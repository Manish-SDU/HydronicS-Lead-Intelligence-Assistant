import argparse,csv,json
from pathlib import Path
from src.ingestion import ROOT
p=argparse.ArgumentParser();p.add_argument('--results',default=str(ROOT/'outputs/results.json'));p.add_argument('--out',default=str(ROOT/'outputs/evaluation.json'));a=p.parse_args()
rows={r['id']:r for r in json.loads(Path(a.results).read_text(encoding='utf-8'))};base=list(csv.DictReader((ROOT/'data/evaluation_baseline.csv').open(encoding='utf-8')))
report={'note':'Agreement with a provisional, sample-informed manual baseline, not independent ground truth or production accuracy.','n':len(base),'modes':sorted({r['origin'] for r in rows.values()}),'results':{},'mismatches':[]}
for field in ('segment','owner','status'):
    report['results'][field]=sum(b['id'] in rows and b['expected_'+field]==rows[b['id']][field] for b in base)
for b in base:
    for field in ('segment','owner','status'):
        if b['id'] not in rows or b['expected_'+field]!=rows[b['id']][field]: report['mismatches'].append({'id':b['id'],'field':field,'expected':b['expected_'+field],'actual':rows.get(b['id'],{}).get(field)})
report['verbatim_evidence_checks']=sum(all(q in r['text'] for q in r['evidence']) for r in rows.values());report['llm_live_count']=sum(r['origin']=='LLM live' for r in rows.values());report['llm_cache_count']=sum(r['origin']=='LLM cache' for r in rows.values())
Path(a.out).write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
