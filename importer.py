"""Text-first import with conservative section detection and layout warnings."""
import re
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table

HEADINGS = r'(?:professional |career |personal |executive |technical |core |key |relevant |work |employment |academic |research |selected |additional |volunteer |voluntary |clinical |teaching |industry |software |personal )*(?:summary|profile|objective|experience|employment|history|education|skills|competencies|qualifications|projects|certifications|certificates|publications|awards|honours|honors|achievements|languages|interests|references|training|volunteering|activities|research|presentations|professional development|professional affiliations|memberships|contact information)'
def is_heading(s):
    return bool(re.fullmatch(HEADINGS+r'\s*:?', s.strip(), re.I))

def clean_lines(lines):
    out=[]
    for line in lines:
        line=line.replace('\u00a0',' ').rstrip()
        if is_heading(line) and out and out[-1].strip(): out.append('')
        if line.strip() or (out and out[-1].strip()): out.append(line)
    return '\n'.join(out).strip()

def docx_text(doc):
    def paragraph(p):
        s=p.text
        if not s.strip(): return ['']
        props=p._p.pPr
        numbered=(props is not None and props.numPr is not None) or (p.style and p.style.name.startswith('List Bullet'))
        if numbered and not re.match(r'^\s*(?:[-•▪]|\d+[.)])\s',s): s='• '+s
        return s.splitlines()
    def walk(parent, elements):
        for el in elements:
            if el.tag==qn('w:p'): yield from paragraph(Paragraph(el,parent))
            elif el.tag==qn('w:tbl'):
                table=Table(el,parent)
                seen=set()
                for row in table.rows:
                    for cell in row.cells:
                        if cell._tc in seen: continue
                        seen.add(cell._tc)
                        yield from walk(cell,cell._tc)
            elif el.tag==qn('w:sdt'):
                content=el.find(qn('w:sdtContent'))
                if content is not None: yield from walk(parent,content)
    lines=list(walk(doc,doc.element.body))
    headers=[]; footers=[]
    for sec in doc.sections:
        for part,target in [(sec.header,headers),(sec.footer,footers)]:
            if part.is_linked_to_previous: continue
            for line in walk(part,part._element):
                if line.strip() and line not in target and line not in lines: target.append(line)
    return clean_lines(headers+lines+footers)

def pdf_text(doc):
    pages=[]; warnings=[]
    for page in doc:
        blocks=[]
        for b in page.get_text('dict',flags=0)['blocks']:
            if b['type']!=0: continue
            lines=[]
            for l in b['lines']:
                s=''; end=None
                for span in l['spans']:
                    if end is not None and span['bbox'][0]-end>2 and s and not s.endswith(' '): s+=' '
                    s+=span['text']; end=span['bbox'][2]
                if s.strip(): lines.append(s)
            if lines: blocks.append((b['bbox'],lines))
        # Detect two separated text columns with overlapping vertical ranges.
        w=page.rect.width
        left=[b for b in blocks if b[0][2]<w*.60 and b[0][0]<w*.40]
        right=[b for b in blocks if b[0][0]>w*.40]
        split=None
        if left and right:
            gap=min(b[0][0] for b in right)-max(b[0][2] for b in left)
            overlap=min(max(b[0][3] for b in left),max(b[0][3] for b in right))-max(min(b[0][1] for b in left),min(b[0][1] for b in right))
            if gap>=8 and overlap>=25: split=(min(b[0][0] for b in right)+max(b[0][2] for b in left))/2
        if split is not None:
            warnings.append('Possible two-column layout detected; columns extracted separately. Review reading order.')
            spanning=sorted([b for b in blocks if b[0][0]<split<b[0][2]],key=lambda b:b[0][1]); pending=[b for b in blocks if b not in spanning]; ordered=[]
            for anchor in spanning+[None]:
                group=[b for b in pending if anchor is None or b[0][1]<anchor[0][1]]
                ordered.extend(sorted(group,key=lambda b:(b[0][0]>=split,b[0][1],b[0][0])))
                pending=[b for b in pending if b not in group]
                if anchor: ordered.append(anchor)
        else: ordered=sorted(blocks,key=lambda b:(round(b[0][1]/3),b[0][0]))
        lines=[]
        for _,ls in ordered: lines.extend(ls)
        pages.append(clean_lines(lines))
        if len(' '.join(lines).strip())<20: warnings.append('Some pages contain little extractable text. Scanned pages need OCR.')
    return '\n\n'.join(pages),list(dict.fromkeys(warnings))
