# -*- coding: utf-8 -*-
"""Inspeciona a apresentacao pptx sem dependencias externas."""
import re
import sys
import zipfile

from lxml import etree

PPTX = sys.argv[1]
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def q(ns, tag):
    return '{%s}%s' % (ns, tag)


def desc(node):
    nome, pos = '?', ''
    for sub in ('nvSpPr', 'nvPicPr', 'nvGraphicFramePr'):
        nv = node.find('.//' + q(P, sub))
        if nv is not None:
            c = nv.find(q(P, 'cNvPr'))
            if c is not None:
                nome = c.get('name')
            break
    xfrm = node.find('.//' + q(A, 'xfrm'))
    if xfrm is not None:
        o, e = xfrm.find(q(A, 'off')), xfrm.find(q(A, 'ext'))
        if o is not None and e is not None:
            pos = ' [%d,%d %dx%d EMU]' % (int(o.get('x')), int(o.get('y')),
                                          int(e.get('cx')), int(e.get('cy')))
    return nome, pos


z = zipfile.ZipFile(PPTX)
nomes = z.namelist()
slides = sorted([n for n in nomes if re.match(r'ppt/slides/slide\d+\.xml$', n)],
                key=lambda n: int(re.search(r'(\d+)', n).group(1)))
print('=== slides: %d ===' % len(slides))
print('media:', [n for n in nomes if n.startswith('ppt/media/')])

pres = etree.fromstring(z.read('ppt/presentation.xml'))
sldsz = pres.find(q(P, 'sldSz'))
W, H = int(sldsz.get('cx')), int(sldsz.get('cy'))
print('slide: %.2f x %.2f cm  (%.2f x %.2f polegadas)'
      % (W / 360000.0, H / 360000.0, W / 914400.0, H / 914400.0))

ordem = [e.get(q(R, 'id')) for e in pres.find(q(P, 'sldIdLst'))]
rels = etree.fromstring(z.read('ppt/_rels/presentation.xml.rels'))
mapa = {e.get('Id'): e.get('Target') for e in rels}
print('ordem:', [mapa[i] for i in ordem])

for nome in slides:
    raiz = etree.fromstring(z.read(nome))
    base = nome.rsplit('/', 1)[-1]
    alvos = {}
    rnome = 'ppt/slides/_rels/%s.rels' % base
    if rnome in nomes:
        for e in etree.fromstring(z.read(rnome)):
            alvos[e.get('Id')] = e.get('Target')
    print('\n===== %s | rels: %s ====='
          % (nome, [v for k, v in sorted(alvos.items())]))
    for forma in raiz.iter(q(P, 'sp')):
        nome_forma, pos = desc(forma)
        ph = forma.find('.//' + q(P, 'ph'))
        tipo = ph.get('type') if ph is not None else '-'
        idx = ph.get('idx') if ph is not None else '-'
        texto = ' | '.join(''.join(t.text or '' for t in p.iter(q(A, 't')))
                           for p in forma.iter(q(A, 'p')))
        print('  sp  %-16s ph=%-9s idx=%-4s%s  %s'
              % (nome_forma[:16], tipo, idx, pos, texto[:170]))
    for pic in raiz.iter(q(P, 'pic')):
        nome_forma, pos = desc(pic)
        emb = pic.find('.//' + q(A, 'blip'))
        alvo = alvos.get(emb.get(q(R, 'embed')), '?') if emb is not None else '?'
        print('  PIC %-16s -> %-18s%s' % (nome_forma[:16], alvo, pos))
    for gf in raiz.iter(q(P, 'graphicFrame')):
        nome_forma, pos = desc(gf)
        print('  TBL %-16s%s' % (nome_forma[:16], pos))
