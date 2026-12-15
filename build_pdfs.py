from pathlib import Path
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Preformatted, PageBreak
from reportlab.lib.units import mm

base=Path(__file__).parent
src=base/'docs'/'updated'
out=base/'docs'/'updated'/'pdf'
out.mkdir(parents=True,exist_ok=True)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='DocTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=19, leading=23, alignment=TA_CENTER, spaceAfter=12, textColor=colors.HexColor('#172554')))
styles.add(ParagraphStyle(name='H1x', parent=styles['Heading1'], fontSize=15, leading=19, spaceBefore=12, spaceAfter=7, textColor=colors.HexColor('#1e3a8a')))
styles.add(ParagraphStyle(name='H2x', parent=styles['Heading2'], fontSize=12, leading=15, spaceBefore=9, spaceAfter=5, textColor=colors.HexColor('#1f2937')))
styles.add(ParagraphStyle(name='Bodyx', parent=styles['BodyText'], fontSize=9, leading=13, spaceAfter=6))
styles.add(ParagraphStyle(name='Smallx', parent=styles['BodyText'], fontSize=8, leading=10, textColor=colors.HexColor('#4b5563')))

def esc(s):
    return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def inline(s):
    s=esc(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`(.+?)`',r'<font name="Courier">\1</font>',s)
    s=re.sub(r'\*(.+?)\*',r'<i>\1</i>',s)
    return s
for md in src.glob('*.md'):
    if md.name=='INTENT_README_v0.2.md': name='INTENT_README_v0.2.pdf'
    elif 'Research' in md.name: name='INTENT_Research_and_Architecture_Proposal_v0.2.pdf'
    elif 'Technical' in md.name: name='INTENT_Technical_Specification_v0.2.pdf'
    elif 'Builder' in md.name: name='INTENT_Builder_Skill_v0.2.pdf'
    else: continue
    story=[]; in_code=False; code=[]; bullets=[]
    def flush_bullets():
        nonlocal_dummy=None
    lines=md.read_text(encoding='utf-8').splitlines()
    for line in lines:
        if line.startswith('```'):
            if in_code:
                story.append(Preformatted('\n'.join(code), ParagraphStyle('code', fontName='Courier', fontSize=7, leading=9, backColor=colors.HexColor('#f3f4f6'), borderPadding=6, spaceBefore=4, spaceAfter=8)))
                code=[]; in_code=False
            else: in_code=True
            continue
        if in_code: code.append(line); continue
        if not line.strip(): story.append(Spacer(1,3)); continue
        if line.startswith('# '): story.append(Paragraph(inline(line[2:]),styles['DocTitle']))
        elif line.startswith('## '): story.append(Paragraph(inline(line[3:]),styles['H1x']))
        elif line.startswith('### '): story.append(Paragraph(inline(line[4:]),styles['H2x']))
        elif line.startswith('|'):
            story.append(Paragraph(inline(line.replace('|','  |  ')),styles['Smallx']))
        elif line.startswith('- ') or re.match(r'^\d+\. ',line):
            txt=line[2:] if line.startswith('- ') else re.sub(r'^\d+\. ','',line)
            story.append(Paragraph('• '+inline(txt),styles['Bodyx']))
        elif line.startswith('---'):
            story.append(Spacer(1,5))
        else: story.append(Paragraph(inline(line),styles['Bodyx']))
    doc=SimpleDocTemplate(str(out/name),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=17*mm,title=name.replace('_',' '),author='INTENT Project')
    doc.build(story)
    print(out/name)
