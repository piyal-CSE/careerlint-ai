from io import BytesIO
from docx import Document
import fitz
from importer import docx_text,pdf_text,is_heading

def test_docx_order_bullets_header():
 d=Document(); d.sections[0].header.paragraphs[0].text='Alex Morgan'; d.add_paragraph('Work Experience'); t=d.add_table(rows=1,cols=1); t.cell(0,0).text='Acme Engineer'; d.add_paragraph('Built software',style='List Bullet'); d.add_paragraph('Education'); d.add_paragraph('University'); text=docx_text(d); assert text.index('Alex Morgan')<text.index('Work Experience')<text.index('Acme Engineer')<text.index('Built software')<text.index('Education'); assert '• Built software' in text

def test_pdf_two_columns():
 d=fitz.open(); p=d.new_page(); p.insert_text((40,40),'Alex Morgan - Software Engineer and Research Specialist',fontsize=15); p.insert_text((40,100),'Skills'); p.insert_text((40,150),'Python'); p.insert_text((350,100),'Experience'); p.insert_text((350,150),'Acme Engineer'); text,w=pdf_text(d); assert text.index('Skills')<text.index('Python')<text.index('Experience')<text.index('Acme Engineer'); assert w

def test_heading_detection():
 assert is_heading('Professional Experience:'); assert is_heading('Technical Skills'); assert not is_heading('AWS'); assert not is_heading('ACME TECHNOLOGIES')

def test_practice_heading():
 assert is_heading('RELEVANT PRACTICE')
 assert is_heading('Coursework & Lab Assignments')
 assert not is_heading('CSE Undergraduate Coursework - USTC')
