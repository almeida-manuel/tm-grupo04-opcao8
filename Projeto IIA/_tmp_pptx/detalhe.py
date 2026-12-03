# -*- coding: utf-8 -*-
"""Despe texto integral das formas e tabelas dos slides indicados."""
import re
import sys
import zipfile

from lxml import etree

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def q(ns, tag):
    return '{%s}%s' % (ns, tag)


def pos_no(node):
    xfrm = node.find('.//' + q(A, 'xfrm'))
    if xfrm is None:
        xfrm = node.find('.//' + q(A, 'xfrm'))
    if xfrm is not None:
        o, e = xfrm.find(q(A, 'off')), xfrm.find(q(A, 'ext'))
        if o is not None and e is not None:
            return (int(o.get('x')), int(o.get('y')), int(e.get('cx')),
                    int(e.get('cy')))
    return None


def nome_no(node):
    for sub in ('cNvPr',):
        for nv in ('nvSpPr', 'nvPicPr', 'nvGraphicFramePr', 'nvGrpSpPr'):
            n = node.find('.//' + q(P, nv))
            if n is not None:
                c = n.find(q(P, sub))
                if c is not None:
                    return c.get('name'), c.get('id')
    return '?', '?'


def cm(v):
    return '%.2f' % (v / 360000.0)


z = zipfile.ZipFile(sys.argv[1])
for numero in sys.argv[2:]:
    raiz = etree.fromstring(z.read('ppt/slides/slide%s.xml' % numero))
    print('\n########## SLIDE %s ##########' % numero)
    for node in raiz.iter():
        if node.tag == q(P, 'sp'):
            nome, _ = nome_no(node)
            p = pos_no(node)
            texto = ' || '.join(''.join(t.text or '' for t in par.iter(q(A, 't')))
                                for par in node.iter(q(A, 'p')))
            pr = node.find('.//' + q(A, 'bodyPr'))
            print('\n[%s] pos=%s' % (nome, ('%s,%s %sx%s cm'
                                            % (cm(p[0]), cm(p[1]), cm(p[2]),
                                               cm(p[3])) if p else 'herdada')))
            if texto.strip():
                for linha in texto.split(' || '):
                    print('    | ' + linha)
        elif node.tag == q(A, 'tbl'):
            print('  TABELA:')
            for tr in node.findall(q(A, 'tr')):
                celulas = []
                for tc in tr.findall(q(A, 'tc')):
                    celulas.append(' '.join(''.join(t.text or '' for t in par.iter(q(A, 't')))
                                            for par in tc.iter(q(A, 'p'))).strip())
                print('    ' + ' | '.join(celulas))
        elif node.tag == q(P, 'pic'):
            nome, _ = nome_no(node)
            emb = node.find('.//' + q(A, 'blip'))
            print('\n[IMAGEM %s] %s' % (nome, pos_no(node)))
