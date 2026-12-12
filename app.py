from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pathlib import Path
from io import BytesIO
import re, zipfile, json, urllib.request, urllib.parse
import fitz
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from xml.sax.saxutils import escape
from upgrade import TEMPLATES, semantic
from importer import pdf_text, docx_text, is_heading
from gateway import router, public, env, mode
from hosted import HostedGuard, hosted_origin
from embeddings import relevance
from fastapi import Request
from fastapi.responses import JSONResponse
from urllib.parse import urlsplit
from docx.enum.text import WD_ALIGN_PARAGRAPH
app=FastAPI(title='CareerLint AI',version='0.1.2',description='Local-first resume editing, estimated job alignment, document export and optional AI. Scores are heuristic, not employer ATS rankings.')
class Input(BaseModel):
    resume: str
    job: str=''
    template: str='classic'
class Repo(BaseModel):
    username: str
SKILLS={'Python':['python'],'JavaScript':['javascript','js'],'TypeScript':['typescript'],'React':['react','react.js'],'Next.js':['next.js','nextjs'],'Node.js':['node.js','nodejs'],'SQL':['sql'],'PostgreSQL':['postgresql','postgres'],'AWS':['aws','amazon web services'],'Azure':['azure'],'Docker':['docker'],'Kubernetes':['kubernetes','k8s'],'CI/CD':['ci/cd','continuous integration','continuous delivery'],'Git':['git'],'FastAPI':['fastapi'],'Java':['java'],'C++':['c++'],'C#':['c#'],'Machine learning':['machine learning','ml'],'Deep learning':['deep learning'],'RAG':['rag','retrieval augmented generation'],'LangChain':['langchain'],'TensorFlow':['tensorflow'],'PyTorch':['pytorch'],'REST APIs':['rest api','restful api','rest apis'],'Communication':['communication'],'Project management':['project management'],'Excel':['excel'],'Power BI':['power bi'],'Data analysis':['data analysis'],'Agile':['agile'],'Linux':['linux'],'HTML':['html'],'CSS':['css'],'Figma':['figma'],'Testing':['testing','unit tests'],'Cybersecurity':['cybersecurity'],'Go':['golang','go programming'],'Rust':['rust'],'MongoDB':['mongodb'],'Redis':['redis'],'GCP':['gcp','google cloud'],'Terraform':['terraform'],'GraphQL':['graphql'],'Spark':['apache spark','pyspark'],'Leadership':['leadership'],'Research':['research'],'Statistics':['statistics']}
STOP=set('the a an and or to of in for with on is are be as at by from will you your our we have has this that job role work working looking candidate required preferred experience skills ability strong years including about using use team teams knowledge good excellent relevant professional must should can all other'.split())
def has(t,k): return bool(re.search(r'(?<![\w])'+re.escape(k)+r'(?![\w])',t,re.I))
def skills(t): return [k for k,v in SKILLS.items() if any(has(t,a) for a in v)]
def terms(t): return set(re.findall(r'[a-z][a-z0-9+#.-]{2,}',t.lower()))-STOP
def analyse(r,j):
    if not r.strip(): raise HTTPException(400,'Enter or upload a resume first.')
    if not j.strip(): raise HTTPException(400,'Enter a target job description.')
    req=skills(j); found=skills(r); matched=[x for x in req if x in found]; missing=[x for x in req if x not in found]
    jt=terms(j); rt=terms(r); overlap=sorted(jt&rt); absent=sorted(jt-rt)
    sections=list(dict.fromkeys(line.strip().rstrip(':').lower() for line in r.splitlines() if is_heading(line)))
    checks=[{'label':'Email address detected','ok':bool(re.search(r'[\w.+-]+@[\w.-]+\.[a-z]{2,}',r,re.I))},{'label':'Recognisable section headings','ok':len(sections)>=2},{'label':'Sufficient extracted text','ok':len(r.split())>=50},{'label':'No replacement characters','ok':'�' not in r}]
    keyword=round(100*len(overlap)/len(jt)) if jt else None
    skill=round(100*len(matched)/len(req)) if req else None
    structure=round(100*sum(x['ok'] for x in checks)/len(checks))
    metrics=[{'name':'Keyword overlap','value':keyword,'weight':40},{'name':'Recognised skills','value':skill,'weight':40},{'name':'Text structure','value':structure,'weight':20}]; available=[x for x in metrics if x['value'] is not None]
    score=round(sum(x['value']*x['weight'] for x in available)/sum(x['weight'] for x in available))
    suggestions=[f'Review whether you have evidence for {x}; add it only if accurate.' for x in missing[:6]]+[x['label']+' — review this check.' for x in checks if not x['ok']]
    if not req: suggestions.append('No recognised skills in the job description; review requirements manually.')
    return dict(score=score,metrics=metrics,matched=matched,missing=missing,keywords=overlap,absent=absent[:35],checks=checks,sections=sections,suggestions=suggestions,words=len(r.split()),semantic=semantic(r,j))
@app.post('/api/analyse')
def run_analysis(p:Input):
    if len(p.resume)+len(p.job)>100000: raise HTTPException(413,"Text too long.")
    d=analyse(p.resume,p.job); d["embedding_similarity"]=None if mode()=='hosted' else relevance(p.resume,p.job); return d
@app.post('/api/parse')
async def parse(file:UploadFile):
    data=await file.read(8_000_001)
    if len(data)>8_000_000: raise HTTPException(413,'Maximum file size is 8 MB.')
    ext=Path(file.filename or '').suffix.lower(); warnings=[]
    try:
        if ext=='.pdf':
            with fitz.open(stream=data,filetype='pdf') as d:
                if len(d)>30: raise HTTPException(400,'Maximum 30 pages.')
                text, warnings = pdf_text(d)
        elif ext=='.docx':
            with zipfile.ZipFile(BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist())>40_000_000: raise HTTPException(400,'Document expands beyond size limit.')
            d=Document(BytesIO(data)); text=docx_text(d)
            if d.tables: warnings.append('Tables extracted in document order; review complex table layouts.')
            if d.element.xpath('.//w:txbxContent'): warnings.append('Text boxes may not be included. Compare with the original.')
        elif ext=='.txt': text=data.decode('utf-8-sig')
        else: raise HTTPException(400,'Use PDF, DOCX or TXT.')
    except HTTPException: raise
    except Exception: raise HTTPException(400,'Could not read this document. Check file type or encryption.')
    if mode()=='hosted' and len(text)>100000: raise HTTPException(413,'Extracted text exceeds demo limit.')
    if not text.strip(): warnings.append('No readable text found.')
    return dict(text=text,warnings=warnings)
@app.post('/api/export/{fmt}')
def export(fmt:str,p:Input):
    if not p.resume.strip(): raise HTTPException(400,'Resume is empty.')
    if mode()=='hosted' and (len(p.resume)>30000 or len(p.resume.splitlines())>500): raise HTTPException(413,'Resume exceeds hosted export limit.')
    if len(p.resume)>100000: raise HTTPException(400,'Resume too long.')
    b=BytesIO(); accent,dfont,pfont,size,margin,center=TEMPLATES.get(p.template,TEMPLATES['classic']); lines=p.resume.strip().splitlines()
    if fmt=='docx':
        d=Document(); sec=d.sections[0]; sec.top_margin=sec.bottom_margin=Inches(.65); sec.left_margin=sec.right_margin=Inches(margin)
        normal=d.styles['Normal']; normal.font.name=dfont; normal.font.size=Pt(size); normal.paragraph_format.space_after=Pt(4)
        for i,line in enumerate(lines):
            if not line.strip(): continue
            if i==0 or is_heading(line):
                par=d.add_heading(line,0 if i==0 else 2); par.runs[0].font.color.rgb=RGBColor.from_string(accent)
                if i==0 and center: par.alignment=WD_ALIGN_PARAGRAPH.CENTER
            else: d.add_paragraph(line)
        d.save(b); mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    elif fmt=='pdf':
        styles=getSampleStyleSheet(); body=ParagraphStyle('ResumeBody',fontName=pfont,fontSize=size,leading=size*1.35,spaceAfter=4); heading=ParagraphStyle('ResumeHeading',parent=body,fontName=pfont+'-Bold' if pfont!='Times-Roman' else 'Times-Bold',fontSize=11,textColor=colors.HexColor('#'+accent),spaceBefore=10); name=ParagraphStyle('ResumeName',parent=heading,fontSize=22,leading=26,alignment=1 if center else 0)
        story=[Paragraph(escape(l),name if i==0 else heading if is_heading(l) else body) if l.strip() else Spacer(1,5) for i,l in enumerate(lines)]; SimpleDocTemplate(b,leftMargin=margin*72,rightMargin=margin*72,topMargin=42,bottomMargin=42).build(story); mime='application/pdf'
    elif fmt=='txt': b.write(p.resume.encode()); mime='text/plain'
    else: raise HTTPException(400,'Unsupported format.')
    b.seek(0); return StreamingResponse(b,media_type=mime,headers={'Content-Disposition':f'attachment; filename="resume.{fmt}"'})
@app.post('/api/github')
def github(p:Repo):
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}',p.username): raise HTTPException(400,'Enter a GitHub username.')
    try:
        req=urllib.request.Request('https://api.github.com/users/'+p.username+'/repos?sort=updated&per_page=20',headers={'User-Agent':'CareerLint-local','Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=10) as response: data=json.load(response)
    except Exception: raise HTTPException(502,'GitHub unavailable or username not found. Try again later.')
    return [{'name':x['name'],'description':x.get('description') or '', 'language':x.get('language') or '', 'url':x['html_url']} for x in data if not x.get('fork')]
app.include_router(router)
@app.middleware('http')
async def security(request:Request, call_next):
    if not public() and mode()!='hosted' and request.url.hostname not in ('127.0.0.1','localhost','::1','testserver'):
        return JSONResponse({'detail':'Local mode accepts loopback hosts only.'},403)
    if request.method in ('POST','PUT','DELETE','PATCH'):
        origin=request.headers.get('origin')
        expected=hosted_origin() if mode()=='hosted' else env('ORIGIN') if public() else str(request.base_url).rstrip('/')
        if (public() and not expected) or (origin and origin!=expected) or request.headers.get('sec-fetch-site')=='cross-site':
            return JSONResponse({'detail':'Cross-origin request denied.'},403)
        if int(request.headers.get('content-length','0') or '0')>9_000_000:
            return JSONResponse({'detail':'Request too large.'},413)
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    if request.url.path.startswith('/api/'): response.headers['Cache-Control']='no-store'
    return response
@app.get('/api/templates')
def template_list(): return list(TEMPLATES)
@app.get('/healthz',include_in_schema=False)
def health(): return {'status':'ok'}
app.add_middleware(HostedGuard)
@app.get('/', include_in_schema=False)
@app.head('/', include_in_schema=False)
def homepage():
    name = 'landing.html' if mode() == 'hosted' else 'index.html'
    return FileResponse(Path(__file__).parent / 'static' / name)

app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='static')
