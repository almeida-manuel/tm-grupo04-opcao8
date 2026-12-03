# -*- coding: utf-8 -*-
"""Pre-visualizacao aproximada de um slide: caixas de texto e imagens.

Nao e uma renderizacao do PowerPoint (nao ha LibreOffice aqui): serve para
confirmar, a olho, se uma imagem inserida fica no sitio e se as caixas de texto
nao se chocam. Uso:
    python _tmp_pptx/prever.py <pptx> <numero_do_slide> [saida.png]
"""
import io
import posixpath
import sys
import zipfile

from lxml import etree
from PIL import Image, ImageDraw

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def Q(ns, tag):
    return '{%s}%s' % (ns, tag)


def texto(no):
    return ''.join(t.text or '' for t in no.iter(Q(A, 't')))


LARGURA, ALTURA = 12192000, 6858000
ESCALA = 1200.0 / LARGURA               # 1 px ~ 10160 EMU


def caixa(xfrm):
    o, e = xfrm.find(Q(A, 'off')), xfrm.find(Q(A, 'ext'))
    return [int(int(v) * ESCALA) for v in
            (o.get('x'), o.get('y'), e.get('cx'), e.get('cy'))]


def desenhar(caminho, numero, saida):
    with zipfile.ZipFile(caminho) as z:
        nomes = z.namelist()
        partes = {n: z.read(n) for n in nomes}
    parte = 'ppt/slides/slide%d.xml' % numero
    arvore = etree.fromstring(partes[parte])
    rels = {r.get('Id'): r.get('Target') for r in etree.fromstring(
        partes['ppt/slides/_rels/slide%d.xml.rels' % numero])}
    tela = Image.new('RGB', (int(LARGURA * ESCALA), int(ALTURA * ESCALA)),
                     'white')
    pincel = ImageDraw.Draw(tela)
    for sp in arvore.iter(Q(P, 'sp')):
        x = sp.find('.//' + Q(A, 'xfrm'))
        if x is None:
            continue
        cx, cy, cw, ch = caixa(x)
        texto_caixa = texto(sp).strip().replace('\n', ' / ')
        pincel.rectangle([cx, cy, cx + cw, cy + ch], outline=(190, 190, 200))
        if texto_caixa:
            pincel.text((cx + 4, cy + 4), texto_caixa[:110], fill=(30, 30, 40))
    for pic in arvore.iter(Q(P, 'pic')):
        cx, cy, cw, ch = caixa(pic.find('.//' + Q(A, 'xfrm')))
        destino = posixpath.normpath(posixpath.join(
            'ppt/slides', rels[pic.find('.//' + Q(A, 'blip')).get(
                Q(R, 'embed'))]))
        imagem = Image.open(io.BytesIO(partes[destino])).convert('RGB')
        imagem = imagem.resize((max(cw, 1), max(ch, 1)))
        tela.paste(imagem, (cx, cy))
        pincel.rectangle([cx, cy, cx + cw, cy + ch], outline=(0, 128, 128))
    tela.save(saida)
    print('%s -> %s' % (parte, saida))


if __name__ == '__main__':
    desenhar(sys.argv[1], int(sys.argv[2]),
             sys.argv[3] if len(sys.argv) > 3
             else '_tmp_pptx/previsao_slide%s.png' % sys.argv[2])
