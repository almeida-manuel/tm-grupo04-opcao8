# -*- coding: utf-8 -*-
"""Valida a apresentacao: zip, XML, content types, relacoes, imagens e textos."""
import posixpath
import sys
import zipfile

from lxml import etree

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
CTS = 'http://schemas.openxmlformats.org/package/2006/content-types'
SLIDE_W, SLIDE_H = 12192000, 6858000


def q(ns, tag):
    return '{%s}%s' % (ns, tag)


def texto(no):
    return ''.join(t.text or '' for t in no.iter(q(A, 't')))


def cx(no):
    return no.find('.//' + q(A, 'xfrm'))


def sobrepoe(a, b):
    return (a[0] < b[0] + b[2] and b[0] < a[0] + a[2]
            and a[1] < b[1] + b[3] and b[1] < a[1] + a[3])


def caixa(x):
    o, e = x.find(q(A, 'off')), x.find(q(A, 'ext'))
    return (int(o.get('x')), int(o.get('y')), int(e.get('cx')),
            int(e.get('cy')))


def main(caminho):
    erros, avisos = [], []
    with zipfile.ZipFile(caminho) as z:
        if z.testzip() is not None:
            erros.append('zip corrompido')
        nomes = z.namelist()
        partes = {n: z.read(n) for n in nomes}

    for n in nomes:
        if n.endswith(('.xml', '.rels')):
            try:
                etree.fromstring(partes[n])
            except etree.XMLSyntaxError as exc:
                erros.append('XML invalido em %s: %s' % (n, exc))

    ct = etree.fromstring(partes['[Content_Types].xml'])
    padroes = {d.get('Extension').lower() for d in ct.findall(q(CTS, 'Default'))}
    suprassecos = {o.get('PartName') for o in ct.findall(q(CTS, 'Override'))}
    for n in nomes:
        if n == '[Content_Types].xml':
            continue
        ext = n.rsplit('.', 1)[-1].lower()
        if ('/' + n) not in suprassecos and ext not in padroes:
            erros.append('sem content type: ' + n)

    for n in nomes:
        if not n.endswith('.rels'):
            continue
        pasta = posixpath.dirname(posixpath.dirname(n))
        for rel in etree.fromstring(partes[n]):
            alvo = rel.get('Target')
            if alvo.startswith('http'):
                continue
            resolvido = posixpath.normpath(posixpath.join(pasta, alvo))
            if resolvido not in nomes:
                erros.append('%s -> alvo inexistente %s' % (n, resolvido))

    pres = etree.fromstring(partes['ppt/presentation.xml'])
    prels = {r.get('Id'): r.get('Target')
             for r in etree.fromstring(partes['ppt/_rels/presentation.xml.rels'])}
    ordem = [prels[s.get(q(R, 'id'))] for s in pres.find(q(P, 'sldIdLst'))]
    print('ordem dos slides:', len(ordem))

    for i, alvo in enumerate(ordem, start=1):
        parte = 'ppt/' + alvo
        raiz = etree.fromstring(partes[parte])
        rels = {r.get('Id'): r.get('Target') for r in etree.fromstring(
            partes['ppt/slides/_rels/%s.rels' % parte.rsplit('/', 1)[-1]])}
        titulo, numero = '', None
        for sp in raiz.iter(q(P, 'sp')):
            x = cx(sp)
            if x is None:
                continue
            c, t = caixa(x), texto(sp).strip()
            if c[0] == 11064240:
                numero = t
            elif c[1] == 256032 and t:
                titulo = t
            if c[0] + c[2] > SLIDE_W + 1000 or c[1] + c[3] > SLIDE_H + 1000:
                avisos.append('%s: forma fora dos limites %s' % (parte, c))
        imagens = []
        for pic in raiz.iter(q(P, 'pic')):
            c = caixa(cx(pic))
            destino = posixpath.normpath(posixpath.join(
                'ppt/slides', rels[pic.find('.//' + q(A, 'blip')).get(
                    q(R, 'embed'))]))
            if destino not in nomes:
                erros.append('%s: imagem em falta %s' % (parte, destino))
                continue
            imagens.append((posixpath.basename(destino),
                            len(partes[destino]), c))
            for sp in raiz.iter(q(P, 'sp')):
                if not texto(sp).strip() or cx(sp) is None:
                    continue
                if sobrepoe(c, caixa(cx(sp))):
                    erros.append('%s: imagem sobreposta a "%s"'
                                 % (parte, texto(sp)[:28]))
        falta = [texto(sp)[:30] for sp in raiz.iter(q(P, 'sp'))
                 if '[ IMAGEM ]' in texto(sp)]
        print('%2d  %-15s n=%-3s imgs=%d  %-40s %s'
              % (i, alvo.rsplit('/', 1)[-1], numero or '-', len(imagens),
                 titulo[:40],
                 '| por preencher: ' + '; '.join(falta) if falta else ''))
        for nome_img, tam, c in imagens:
            print('        %-46s %5d KB  x=%d y=%d cx=%d cy=%d'
                  % (nome_img, tam // 1024, c[0], c[1], c[2], c[3]))

    nome_guia = None
    for alvo in ordem:
        raiz = etree.fromstring(partes['ppt/' + alvo])
        quadro = raiz.find('.//' + q(P, 'graphicFrame'))
        if quadro is not None:
            nome_guia, guia, quadro = alvo, raiz, quadro
            break
    if nome_guia is None:
        erros.append('slide-guia com tabela nao encontrado')
    else:
        print('\ntabela do guia em %s (cy=%s):'
              % (nome_guia,
                 quadro.find(q(P, 'xfrm')).find(q(A, 'ext')).get('cy')))
        for tr in guia.iter(q(A, 'tr')):
            print('   h=%-7s %s' % (tr.get('h'),
                                    ' | '.join(texto(tc).strip()
                                               for tc in tr.findall(q(A, 'tc')))))
        for sp in guia.iter(q(P, 'sp')):
            if texto(sp).startswith('Nota:'):
                print('nota y=%s: %s' % (cx(sp).find(q(A, 'off')).get('y'),
                                         texto(sp)))

    print('\nERROS:', len(erros))
    for e in erros:
        print('  !', e)
    print('AVISOS:', len(avisos))
    for a in avisos:
        print('  ~', a)


if __name__ == '__main__':
    main(sys.argv[1])


