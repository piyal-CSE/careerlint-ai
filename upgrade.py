import os,json,re,urllib.request,math
from collections import Counter
from fastapi import HTTPException
from pydantic import BaseModel
TEMPLATES={
'classic':('24332b','Times New Roman','Times-Roman',10.5,0.75,False), 'modern':('245c45','Calibri','Helvetica',10.5,0.72,False), 'technical':('293e65','Arial','Helvetica',10,0.65,False), 'graduate':('374151','Calibri','Helvetica',11,0.8,True), 'academic':('333333','Times New Roman','Times-Roman',11,0.85,False), 'executive':('334155','Georgia','Times-Roman',11,0.8,True), 'minimal':('222222','Arial','Helvetica',10,0.7,False), 'compact':('222222','Calibri','Helvetica',9.5,0.55,False), 'research':('304c63','Cambria','Times-Roman',10.5,0.8,False), 'consultant':('594536','Georgia','Times-Roman',10.5,0.75,True), 'engineering':('334b57','Arial','Helvetica',10,0.65,False), 'professional':('222222','Cambria','Times-Roman',11,0.85,True)}
ALIASES={'relational database':'sql','relational databases':'sql','amazon web services':'aws','continuous integration':'ci/cd','continuous delivery':'ci/cd','application programming interface':'api','restful':'rest','unit tests':'testing','containerisation':'containers','containerization':'containers','data visualisation':'data visualization','machine learning':'machine_learning'}
def semantic(r,j):
 def tokens(t):
  t=t.lower()
  for a,b in sorted(ALIASES.items(),key=lambda x:-len(x[0])): t=re.sub(r'\b'+re.escape(a)+r'\b',b,t)
  return Counter(re.findall(r'[a-z][a-z_+#/.-]{2,}',t))
 a,b=tokens(r),tokens(j); denom=math.sqrt(sum(v*v for v in a.values())*sum(v*v for v in b.values())); return round(100*sum(a[k]*b[k] for k in a.keys()&b.keys())/denom) if denom else 0
