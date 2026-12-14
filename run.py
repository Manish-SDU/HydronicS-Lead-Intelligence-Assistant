import argparse,os,json
from datetime import date
from pathlib import Path
from src.ingestion import SAMPLE,read_workbook
from src.pipeline import process,save_outputs,summary
p=argparse.ArgumentParser(description='HydronicS lead qualification CLI')
p.add_argument('--file',default=str(SAMPLE));p.add_argument('--mode',choices=['offline','llm'],default='offline');p.add_argument('--endpoint',default=os.getenv('LLM_ENDPOINT','http://localhost:11434/v1'));p.add_argument('--model',default=os.getenv('LLM_MODEL','qwen2.5:7b'));p.add_argument('--date',default='2026-12-07');p.add_argument('--out',default='outputs');p.add_argument('--force',action='store_true'); a=p.parse_args()
s,t,o=read_workbook(a.file); rows=process(s,t,o,date.fromisoformat(a.date),a.mode,a.endpoint,a.model,os.getenv('LLM_API_KEY',''),a.force,lambda i,n:print(f'Processed {i}/{n}',flush=True) if a.mode=='llm' else None); save_outputs(rows,Path(a.out));print(json.dumps(summary(rows),indent=2)); print('Modes:',sorted(set(r['origin'] for r in rows)))
