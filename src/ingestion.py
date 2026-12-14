from dataclasses import dataclass, asdict
from datetime import date, datetime
from pathlib import Path
from openpyxl import load_workbook
import math

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / 'data' / 'Case_A_Lead_Signals_Sample_Data.xlsx'
CB, DE, NR = 'Commercial Building', 'District Energy', 'Not relevant'
@dataclass(frozen=True)
class Signal:
    id: str
    received: str
    source: str
    country: str
    city: str
    organisation: str
    text: str
    value_eur: float | None
    contact_role: str
    def as_dict(self): return asdict(self)

def clean(x): return '' if x is None else str(x).strip()
def split(x): return [v.strip() for v in clean(x).split(';') if v.strip()]

def read_workbook(file=SAMPLE):
    w=load_workbook(file, read_only=True, data_only=True)
    def records(sheet, required):
        if sheet not in w.sheetnames: raise ValueError(f'Missing sheet: {sheet}')
        ws=w[sheet]; ws.reset_dimensions(); rows=iter(ws.values)
        headers=[clean(v) for v in next(rows)]
        missing=set(required)-set(headers)
        if missing: raise ValueError(f'{sheet}: missing columns {sorted(missing)}')
        return [dict(zip(headers,r)) for r in rows if any(v is not None for v in r)]
    try:
        raw=records('Signals',['Signal ID','Date received','Source','Country','City','Organisation','Signal text','Est. project value (EUR)','Contact role'])
        team=records('Sales team',['Sales employee (fictional)','Countries covered','Segments','E-mail'])
        offers=records('Offer hints',['Segment','Typical customer','What usually fits (verify on danfoss.com)'])
        signals=[]; seen=set()
        for r in raw:
            sid=clean(r['Signal ID']); txt=clean(r['Signal text'])
            if not sid or sid in seen: raise ValueError(f'Empty or duplicate signal ID: {sid}')
            seen.add(sid)
            received=r['Date received']; received=received.date().isoformat() if isinstance(received,datetime) else clean(received)
            val=r['Est. project value (EUR)']
            if val is not None:
                try: val=float(val)
                except (ValueError,TypeError): raise ValueError(f'{sid}: invalid project value')
                if not math.isfinite(val) or val<0: raise ValueError(f'{sid}: invalid project value')
            signals.append(Signal(sid,received,clean(r['Source']),clean(r['Country']),clean(r['City']),clean(r['Organisation']),txt,val,clean(r['Contact role'])))
        directory=[]
        for r in team:
            countries=split(r['Countries covered']); segments=split(r['Segments'])
            fallback=any('any country not listed' in x.casefold() for x in countries)
            directory.append(dict(name=clean(r['Sales employee (fictional)']),countries=countries,segments=segments,email=clean(r['E-mail']),fallback=fallback))
        if len([r for r in directory if r['fallback']])!=1: raise ValueError('Expected exactly one fallback entry')
        return signals,directory,offers
    finally: w.close()
