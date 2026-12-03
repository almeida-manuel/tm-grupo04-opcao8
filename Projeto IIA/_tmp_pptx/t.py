# -*- coding: utf-8 -*-
"""Despe o texto dos slides indicados: python t.py <pptx> <slideN.xml> ..."""
import sys
import zipfile
from lxml import etree

A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
P = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
z = zipfile.ZipFile(sys.argv[1])

for nome in sys.argv[2:]:
    r = etree.fromstring(z.read('ppt/slides/%s' % nome))
    print('=' * 12, nome)
    for sp in r.iter(P + 'sp'):
        nv = sp.find('.//' + P + 'nvSpPr/' + P + 'cNvPr')
        linhas = []
        for p in sp.find(P + 'txBody').findall(A + 'p'):
            t = ''.join(e.text or '' for e in p.iter(A + 't'))
            if t:
                linhas.append(t)
        if linhas:
            print('[%s]' % nv.get('name'), ' // '.join(linhas)[:300])
