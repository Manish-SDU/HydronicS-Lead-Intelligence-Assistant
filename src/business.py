import json,re
from datetime import date,datetime
from src.ingestion import ROOT,CB,DE,NR
from src.classifier import norm

CONFIG=json.loads((ROOT/'config/scoring.json').read_text())
SOURCES=json.loads((ROOT/'config/sources.json').read_text())

def route(country,segment,team):
    if segment==NR: return '', '', 'No segment assignment'
    if not country: return '', '', 'Country missing; manual review'
    country=country.casefold().strip()
    covered=[r for r in team if not r['fallback'] and country in [c.casefold() for c in r['countries']]]
    matches=[r for r in covered if segment in r['segments']]
    if len(matches)==1: r=matches[0]; return r['name'],r['email'],'Exact country + segment match'
    if len(matches)>1: return '', '', 'Multiple owners; manual review'
    if covered: return '', '', 'Country covered but no segment owner; manual review'
    r=next(r for r in team if r['fallback']); return r['name'],r['email'],'Uncovered country; directory fallback'

MONTHS={m.casefold():i for i,m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],1)}
def deadline(text):
    # Only explicit submission deadline markers, not completion dates or milestones.
    found=[]
    for match in re.finditer(r'\b(?:angebotsfrist|frist|deadline|submission deadline|closing date)\s*[:\-]?\s*(\d{1,2})[.\-/](\d{1,2})[.\-/](\d{4})',text,re.I):
        try: found.append(date(int(match[3]),int(match[2]),int(match[1])))
        except ValueError: return None,True
    for match in re.finditer(r'\b(?:deadline|submission deadline|closing date)\s*[:\-]?\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})',text,re.I):
        try: found.append(date(int(match[3]),MONTHS[match[2][:3].casefold()],int(match[1])))
        except (ValueError,KeyError): return None,True
    for match in re.finditer(r'\b(?:deadline|submission deadline|closing date|frist)\s*[:\-]?\s*(\d{4})-(\d{2})-(\d{2})',text,re.I):
        try: found.append(date(int(match[1]),int(match[2]),int(match[3])))
        except ValueError: return None,True
    if len(set(found))>1: return None,True
    if found: return found[0],False
    marker=bool(re.search(r'\b(?:deadline|angebotsfrist|frist|closing date|submission deadline|tender open until)\b',text,re.I))
    return None,marker

def score(signal,a,ref,config=CONFIG):
    due,unclear=deadline(signal.text); days=(due-ref).days if due else None
    if days is not None: urgency='expired' if days<0 else 'within_14_days' if days<=14 else 'within_45_days' if days<=45 else 'future'
    elif a.intent=='direct': urgency='direct'
    elif a.intent!='tender' and re.search(r'\b20(?:2[7-9]|3\d)\b|\bspring\b|\bsummer\b|\bforaret\b',norm(signal.text)): urgency='future'
    else: urgency='unknown'
    quality='complete' if signal.organisation and signal.text and signal.contact_role else 'identified' if signal.organisation and signal.text else 'limited' if signal.text and signal.contact_role else 'insufficient'
    points={'fit':config['fit'][a.fit],'intent':config['intent'][a.intent],'urgency':config['urgency'][urgency],'information':config['information'][quality]}
    total=sum(points.values()); priority='High' if total>=config['thresholds']['high'] else 'Medium' if total>=config['thresholds']['medium'] else 'Low'
    return total,priority,points,due,days,unclear,urgency,quality

def next_action(row):
    s=row['status']; intent=row['intent']
    if s=='Duplicate': return 'Use the canonical opportunity; do not initiate separate outreach.'
    if s=='Expired': return 'Archive the tender; check approved procurement channels for reopening before any outreach.'
    if s=='Not relevant': return 'Exclude from HydronicS sales; consider other channels only if appropriate.'
    if s=='Review required': return 'Ask a sales reviewer to confirm scope, ownership or missing information before outreach.'
    if intent=='tender': return 'Obtain the tender reference and specifications, confirm the deadline and follow the official procurement procedure.'
    if intent=='direct': return 'Respond to the enquiry, confirm technical requirements and agree on a technical discussion or demo.'
    if intent=='partner_search': return 'Identify the project lead and confirm partner selection criteria and network design requirements.'
    return 'Verify the project stage and relevant decision-maker; monitor the procurement milestone and qualify the technical scope.'

def solutions(row):
    if row['segment']==CB: return 'Explore hydronic balancing and HVAC controls; confirm application and specifications.'
    if row['segment']==DE: return 'Explore network components, substations or optimisation software; confirm the actual scope before selection.'
    return 'No solution recommendation until scope is confirmed.'

def deduplicate(rows):
    # Conservative demo heuristic: same named entity, location, segment, non-null equal budget,
    # AND shared project-domain terms. Do not equate every project of one customer.
    groups={}; used=set()
    for i,r in enumerate(rows):
        if i in used or r['segment']==NR or r['value_eur'] is None or not r['organisation'] or not r['country'] or not r['city']: continue
        for j in range(i+1,len(rows)):
            q=rows[j]
            if j in used or q['segment']!=r['segment'] or q['value_eur']!=r['value_eur']: continue
            if any(norm(r[k])!=norm(q[k]) for k in ('organisation','city','country')): continue
            if r['deadline'] and q['deadline'] and r['deadline']!=q['deadline']: continue
            terms={'hvac','hospital','substations','network','office','school','cooling','heating','hydronic','retrofit','renovation'}
            shared=terms & set(re.findall(r'\w+',norm(r['text']))) & set(re.findall(r'\w+',norm(q['text'])))
            if len(shared)<2: continue
            # Prefer a record with an explicit deadline, then score, then ID order.
            primary,secondary=sorted([r,q],key=lambda x:(not bool(x['deadline']),-x['score'],x['id']))
            if primary['status'] in ('Review required','Not relevant') or secondary['status']=='Review required' and secondary['deadline_unclear'] is False: continue
            primary['supporting_ids']=sorted(set(primary['supporting_ids']+[secondary['id']]))
            primary['supporting_evidence']+= [{'id':secondary['id'],'quotes':secondary['evidence'],'source':secondary['source']}]
            secondary['status']='Duplicate'; secondary['canonical_id']=primary['id']; secondary['routing_reason']='Duplicate; refer to '+primary['id']; secondary['owner']=primary['owner']; secondary['owner_email']=primary['owner_email']
            groups[secondary['id']]=primary['id']; used.update([i,j]); break
    return groups
