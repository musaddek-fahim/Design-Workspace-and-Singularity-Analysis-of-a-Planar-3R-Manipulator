"""Build the editable DOCX report from report_source.md with Pandoc and python-docx.
Requires the project results and figures already generated, plus pandoc on PATH.
Rendering QA is a separate delivery step, not part of mathematical simulation.
"""
from pathlib import Path
import subprocess,re,copy
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from model import ROOT

def main():
    report=ROOT/'01_Report';ref=report/'report_style.docx'
    d=Document();sec=d.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
    sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.75);sec.right_margin=Inches(.75)
    sec.header_distance=Inches(.25);sec.footer_distance=Inches(.25)
    for name in ['Normal','Body Text','First Paragraph','Compact']:
        if name in d.styles:
            st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(11);st.font.color.rgb=RGBColor(0,0,0);st.paragraph_format.space_after=Pt(5);st.paragraph_format.line_spacing=1.04
    for name,size in [('Title',23),('Subtitle',12),('Heading 1',16),('Heading 2',12),('Heading 3',11)]:
        st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=RGBColor(0,0,0);st.font.bold=name!='Subtitle';st.paragraph_format.space_before=Pt(9);st.paragraph_format.space_after=Pt(6)
    d.styles['Caption'].font.size=Pt(9);d.styles['Caption'].font.italic=False;d.styles['Caption'].font.color.rgb=RGBColor(0,0,0)
    d.save(ref)
    out=report/'Manipulator_Project_Report.docx'
    subprocess.run(['pandoc',str(report/'report_source.md'),'--from','markdown+raw_attribute','--to','docx','--reference-doc',str(ref),'--resource-path',str(ROOT),'-o',str(out)],check=True)
    d=Document(out);d.core_properties.title='Design Workspace and Singularity Analysis of a Planar 3R Manipulator';d.core_properties.subject='ME 4879 Robotics Course Project 1';d.core_properties.author='';d.core_properties.keywords='3R manipulator, kinematics, workspace, singularities'
    for sec in d.sections:
        hp=sec.header.paragraphs[0];hp.text='ME 4879 Robotics                                              Planar 3R Manipulator';hp.style='Normal'
        for r in hp.runs:r.font.size=Pt(8);r.font.color.rgb=RGBColor(0,0,0)
        fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
        rr=fp.add_run('Page ');rr.font.size=Pt(9)
        fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
    # Rebuild Pandoc tables with explicit Word cell containers and widths.
    for old in list(d.tables):
        new=d.add_table(rows=len(old.rows), cols=len(old.columns))
        for ro,rn in zip(old.rows,new.rows):
            for co,cn in zip(ro.cells,rn.cells):
                for node in list(cn._tc):
                    if node.tag!=qn('w:tcPr'):cn._tc.remove(node)
                for pp in co.paragraphs:
                    cp=copy.deepcopy(pp._p)
                    cn._tc.append(cp)
                for pp in cn.paragraphs:pp.style='Normal'
        old._tbl.addprevious(new._tbl);old._tbl.getparent().remove(old._tbl)
    for ti,table in enumerate(d.tables):
        table.autofit=False
        weights = {0:[6.3,.7],1:[1.5,5.5],2:[2.6,4.4],3:[1.4]*5,4:[1.3,1.6,2.1,2.0],5:[2.0,2.5,2.5],6:[2.7,.8,3.5],7:[5.3,1.7],8:[1.0,1.8,1.8,2.4],9:[3.6,3.4],10:[1.6,5.4]}[ti]
        for col,w in zip(table.columns,weights): col.width=Inches(w)
        for row in table.rows:
            for cell,w in zip(row.cells,weights): cell.width=Inches(w)
        table.alignment=WD_TABLE_ALIGNMENT.CENTER
        pr=table._tbl.tblPr
        tw=pr.find(qn('w:tblW'));tw.set(qn('w:type'),'dxa');tw.set(qn('w:w'),'10080')
        borders=OxmlElement('w:tblBorders')
        for edge in ['top','left','bottom','right','insideH','insideV']:
            e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
        pr.append(borders)
        margins=OxmlElement('w:tblCellMar')
        for edge,val in [('top','65'),('bottom','65'),('left','85'),('right','85')]:
            e=OxmlElement('w:'+edge);e.set(qn('w:w'),val);e.set(qn('w:type'),'dxa');margins.append(e)
        pr.append(margins)
        for i,row in enumerate(table.rows):
            if i==0:
                pass
            for cell in row.cells:
                cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                if i==0:
                    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7EBEF');cell._tc.get_or_add_tcPr().append(shade)
                for p in cell.paragraphs:
                    p.paragraph_format.space_after=Pt(1);p.paragraph_format.space_before=Pt(1);p.paragraph_format.line_spacing=1
                    for run in p.runs:run.font.size=Pt(10);run.font.color.rgb=RGBColor(0,0,0);run.font.bold=i==0
    # Do not allow equation paragraphs to be stranded or split across pages.
    for p in d.paragraphs:
        if p._p.xpath('.//m:oMath'):
            p.paragraph_format.space_before=Pt(2);p.paragraph_format.space_after=Pt(4)
        if p._p.xpath('.//w:drawing'):
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(3)
            for node in p._p.xpath('.//wp:docPr'):
                node.set('descr','Technical project figure; interpretation is provided in its caption and surrounding text.')
    # Use portable equation artwork after native rendering exposed delimiter defects.
    from render_equations import equation_assets
    assets=equation_assets();maths=d.element.xpath('.//m:oMath')
    assert len(assets)==len(maths),(len(assets),len(maths))
    for math,asset in zip(maths,assets):
        dummy=d.add_paragraph();run=dummy.add_run()
        scale=min(1.0,6.75*72/asset['width_pt'])
        run.add_picture(str(ROOT/'01_Report/equations'/asset['filename']),width=Inches(asset['width_pt']/72*scale),height=Inches(asset['height_pt']/72*scale))
        newrun=copy.deepcopy(run._r)
        if not asset['display']:
            prop=newrun.get_or_add_rPr();pos=OxmlElement('w:position');pos.set(qn('w:val'),'-2');prop.append(pos)
        d.element.body.remove(dummy._p)
        parent=math.getparent()
        if parent.tag==qn('m:oMathPara'):
            pp=parent.getparent();pp.replace(parent,newrun)
            ppr=pp.find(qn('w:pPr'))
            if ppr is None:ppr=OxmlElement('w:pPr');pp.insert(0,ppr)
            jc=OxmlElement('w:jc');jc.set(qn('w:val'),'center');ppr.append(jc)
        else:parent.replace(math,newrun)
    for p in d.paragraphs:
        if p.text.startswith('Figure '):
            p.style='Caption';p.paragraph_format.space_after=Pt(5);p.paragraph_format.space_before=Pt(2)
            for r in p.runs:r.font.size=Pt(9)
    # Static contents use internal heading bookmarks generated by Pandoc.
    for name in ['Title','Subtitle','Heading 1','Heading 2','Heading 3']:
        st=d.styles[name];st.font.color.rgb=RGBColor(0,0,0)
        for b in st.element.xpath('.//w:pBdr'):b.getparent().remove(b)
    d.save(out);ref.unlink();print(out)

if __name__=='__main__':main()
