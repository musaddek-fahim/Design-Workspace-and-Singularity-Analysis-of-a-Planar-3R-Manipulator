"""Render LaTeX equations to sharp transparent PNGs for portable Word layout.
The original LaTeX remains editable in report_source.md. Requires pdflatex,
preview.sty and PyMuPDF. Cached images are included with the project.
"""
from pathlib import Path
import re,json,subprocess,tempfile,hashlib
import fitz
from model import ROOT

def equation_assets():
    src=(ROOT/'01_Report/report_source.md').read_text();matches=list(re.finditer(r'\$\$(.*?)\$\$|\$([^$\n]+)\$',src,re.S))
    items=[{'latex':m.group(1) if m.group(1) is not None else m.group(2),'display':m.group(1) is not None} for m in matches]
    target=ROOT/'01_Report/equations';target.mkdir(exist_ok=True)
    signature=hashlib.sha256(json.dumps(items).encode()).hexdigest();cache=target/'index.json'
    if cache.exists():
        data=json.loads(cache.read_text())
        if data.get('signature')==signature and all((target/a['filename']).exists() for a in data['equations']):return data['equations']
    pre=r'''\documentclass[11pt]{article}
\usepackage{amsmath,amssymb}
\usepackage[active,tightpage]{preview}
\setlength\PreviewBorder{0.5pt}
\begin{document}
'''
    tex=pre+'\n'.join(r'\begin{preview}\('+('\\displaystyle ' if x['display'] else '')+x['latex']+r'\)\end{preview}' for x in items)+r'\end{document}'
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp);(path/'equations.tex').write_text(tex)
        p=subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error','equations.tex'],cwd=tmp,capture_output=True,text=True)
        if p.returncode:raise RuntimeError(p.stdout[-3000:])
        pdf=fitz.open(path/'equations.pdf');assert len(pdf)==len(items)
        for i,(page,item) in enumerate(zip(pdf,items)):
            item.update(filename=f'equation_{i+1:03d}.png',width_pt=page.rect.width,height_pt=page.rect.height)
            page.get_pixmap(matrix=fitz.Matrix(4,4),alpha=True).save(target/item['filename'])
    cache.write_text(json.dumps({'signature':signature,'equations':items},indent=2))
    return items

if __name__=='__main__':print(f'Rendered {len(equation_assets())} equation occurrences')
