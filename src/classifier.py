import hashlib,json,os,re,unicodedata
from pathlib import Path
from urllib.request import Request,urlopen
from src.ingestion import ROOT,CB,DE,NR
from src.schemas import Assessment

PROMPT=(ROOT/'prompts/classification_v1.txt').read_text(encoding='utf-8')
def norm(s): return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))
def has(t,p): return bool(re.search(p,t))

def heuristic(signal):
    """Offline rule baseline. No model or sample-ID lookup; limited multilingual patterns."""
    t=norm(signal.text); role=norm(signal.contact_role)
    def out(seg,reason,fit,intent,review=False):
        # Original signal is preserved, rather than fabricating a supporting quotation.
        evidence=[signal.text] if signal.text else []
        return Assessment(segment=seg,reason=reason,fit=fit,intent=intent,review=review,evidence=evidence).check(signal.text)
    if has(t,r'unheated|roof repaired|student post|thermostat in my flat|unbeheizt') or role=='private person':
        return out(NR,'The signal describes an unrelated, unheated, academic or private-consumer matter, not an in-scope opportunity.','none','none')
    if not t or has(t,r'ruckruf wegen angebot') or (not signal.organisation and len(t)<65):
        return out(NR,'Insufficient project information to establish an in-scope opportunity.','none','none',True)
    if has(t,r'apartments|housing cooperative|wohnungen') and not has(t,r'heat network|district heating|fernwarme|fjernvarme'):
        return out(NR,'Residential-only project; network connection and HydronicS ownership are not established.','none','planning',True)
    cross=has(t,r'data cent(re|er)|rechenzentrum') and has(t,r'waste heat|heat recovery|abwarme') and has(t,r'heat network|district heating|fernwarme')
    building=has(t,r'office|buro|verwaltungsgebaude|hotel|hospital|school|schule|universitat|labore|lab building|hospitalsfloj|bms|laborator')
    network=has(t,r'district heating|district energy|heat network|fernwarme|fjernvarme|substation|netzkomponenten|kompaktstation')
    if cross: seg=DE
    elif building and not has(t,r'utility|council approves|network for the|export waste heat|energieversorger'): seg=CB
    elif network: seg=DE
    else: return out(NR,'No clear commercial-building or network scope identified by the offline rules.','none','none',True)
    explicit=has(t,r'hydronic|hydraulisch|balancing|regelventil|regelung|controls|control valves|substation|kompaktstation|fernwarme-ubergabestation|optimise temperatures|remote monitoring|fernuberwachung|suspect the valves|netzkomponenten|return temperatures')
    fit='possible' if cross else 'explicit' if explicit else 'inferred'
    if has(t,r'asked|looking for advice|book a demo|who can help|interesse|wants remote monitoring|contact form'): intent='direct'
    elif has(t,r'tender:|tender for bms|ausschreibung'): intent='tender'
    elif has(t,r'looking for partners'): intent='partner_search'
    elif has(t,r'hiring|tender.*expected'): intent='indirect'
    elif has(t,r'permit granted|baugenehmigung|council approves'): intent='approved'
    else: intent='planning'
    reason=('Data-centre waste heat could create a network-side opportunity; ownership needs review.' if cross else ('The signal concerns an individual commercial building.' if seg==CB else 'The signal concerns a district energy network or substations.') + (' A relevant technical need is explicit.' if explicit else ' Solution fit is inferred from project scope and needs confirmation.'))
    return out(seg,reason,fit,intent,cross)

def cache_key(signal,offers,endpoint,model):
    payload=[signal.as_dict(),offers,endpoint,model,PROMPT]
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True).encode()).hexdigest()

def llm_assess(signal,offers,endpoint,model,key='',cache_dir=None,force=False):
    """OpenAI-compatible /chat/completions endpoint; no external tools, no auto-send."""
    cache_dir=Path(cache_dir or ROOT/'outputs'/'llm_cache'); cache_dir.mkdir(parents=True,exist_ok=True)
    p=cache_dir/(cache_key(signal,offers,endpoint,model)+'.json')
    if p.exists() and not force:
        try: return Assessment.model_validate_json(p.read_text(encoding='utf-8')).check(signal.text),'LLM cache'
        except (ValueError,OSError): pass
    messages=[{'role':'system','content':PROMPT},{'role':'user','content':json.dumps({'signal':signal.as_dict(),'offer_hints':offers,'output_schema':Assessment.model_json_schema()},ensure_ascii=False)}]
    payload={'model':model,'messages':messages,'temperature':0,'response_format':{'type':'json_object'}}
    headers={'Content-Type':'application/json'}
    if key: headers['Authorization']='Bearer '+key
    last=None
    for attempt in range(2):
        try:
            req=Request(endpoint.rstrip('/')+'/chat/completions',data=json.dumps(payload).encode(),headers=headers,method='POST')
            with urlopen(req,timeout=60) as response: raw=json.load(response)
            a=Assessment.model_validate_json(raw['choices'][0]['message']['content']).check(signal.text)
            tmp=p.with_suffix('.tmp'); tmp.write_text(a.model_dump_json(indent=2),encoding='utf-8'); tmp.replace(p)
            return a,'LLM live'
        except Exception as e: last=e
    raise RuntimeError(f'Model request or validation failed ({type(last).__name__}); check endpoint, model, quota and JSON support') from last
