import zipfile
from lxml import etree
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
z=zipfile.ZipFile('_tmp_pptx/copia_leitura.pptx')
for nome in ['ppt/slides/slide4.xml']:
    r=etree.fromstring(z.read(nome))
    print('='*10,nome)
    for sp in r.iter(P+'sp'):
        nv=sp.find('.//'+P+'nvSpPr/'+P+'cNvPr')
        x=sp.find('.//'+A+'xfrm/'+A+'off'); s=sp.find('.//'+A+'xfrm/'+A+'ext')
        t=' | '.join(''.join(e.text or '' for e in par.iter(A+'t')) for par in sp.find(P+'txBody').findall(A+'p'))
        print('%-24s x=%-9s y=%-9s cx=%-9s cy=%-9s %s' % (nv.get('name'), x.get('x') if x is not None else '-', y.get('y') if x is not None else '-', s.get('cx') if s is not None else '-', s.get('cy') if s is not None else '-', t[:110]))
    for pic in r.iter(P+'pic'):
        print('PIC')

