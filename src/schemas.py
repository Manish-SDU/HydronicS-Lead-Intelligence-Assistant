from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class Assessment(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    segment: Literal['Commercial Building','District Energy','Not relevant']
    reason: str = Field(min_length=1,max_length=450)
    fit: Literal['explicit','inferred','possible','none']
    intent: Literal['tender','direct','approved','partner_search','planning','indirect','none']
    review: bool
    evidence: list[str] = Field(max_length=4)

    def check(self,text):
        if text and not self.evidence: raise ValueError('Evidence missing')
        if any(not q.strip() or q not in text for q in self.evidence): raise ValueError('Evidence not present verbatim')
        if self.segment=='Not relevant' and self.fit!='none': raise ValueError('Inconsistent segment and fit')
        if self.segment!='Not relevant' and self.fit=='none': raise ValueError('Inconsistent segment and fit')
        return self
