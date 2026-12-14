import json,re
from src.ingestion import ROOT
snap={'rows':json.loads((ROOT/'outputs/results.json').read_text(encoding='utf-8')),'evaluation':json.loads((ROOT/'outputs/evaluation.json').read_text()),'testSummary':(ROOT/'outputs/test_results.txt').read_text().strip().splitlines()[-1]}
raw=json.dumps(snap,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
html=(ROOT/'docs/dashboard_template.html').read_text(encoding='utf-8').replace('__SNAPSHOT__',raw)
(ROOT/'demo.html').write_text(html,encoding='utf-8')
(ROOT/'index.html').write_text(html,encoding='utf-8')
