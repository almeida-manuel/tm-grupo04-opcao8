# -*- coding: utf-8 -*-
"""Insere as figuras do projeto na apresentacao e acrescenta dois slides
novos de comparacao de modelos (classificacao e clustering).

O que faz, por ordem:
  1. substitui os cartoes '[ IMAGEM ]' dos slides de resultados pelas figuras
     que ja existem em paper/figuras (F1 por autor, matriz de confusao,
     comparacao de representacoes, entidades por autor);
  2. cria dois slides novos no estilo dos slides de resultados:
     slide 8  - Comparacao de modelos de classificacao
     slide 10 - Comparacao de algoritmos de clustering;
  3. renumera os numeros de pagina (sao caixas de texto manuais) e atualiza o
     slide-guia final (tabela de correspondencia e nota).

Trabalha diretamente sobre o OOXML (lxml), sem dependencias externas alem do
Pillow para ler as dimensoes dos PNG.  Antes de gravar, guarda uma copia do
ficheiro original em _tmp_pptx/apresentacao_antes_figuras.pptx.

NAO e idempotente: deve correr sobre a versao da apresentacao ainda sem
imagens inseridas.  Para repetir o resultado, restaure primeiro essa copia.
Uso: python atualizar_apresentacao_figuras.py [caminho_para_o_pptx]
Validacao: python _tmp_pptx/validar.py <pptx>
"""
import copy
import os
import re
import shutil
import sys
import zipfile

from lxml import etree
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__)).replace('\\_tmp_pptx', '')
PPTX = (sys.argv[1] if len(sys.argv) > 1 else
        os.path.join(ROOT, 'apresentacao_atribuicao_autoria_literatura_portuguesa.pptx'))
FIG = os.path.join(ROOT, 'paper', 'figuras')
TMP = os.path.join(ROOT, '_tmp_pptx')
BACKUP = os.path.join(TMP, 'apresentacao_antes_figuras.pptx')

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
RELS = 'http://schemas.openxmlformats.org/package/2006/relationships'
CTS = 'http://schemas.openxmlformats.org/package/2006/content-types'
EXT = 'http://schemas.openxmlformats.org/officeDocument/2006/extended-properties'
VT = 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes'
BASE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
RT_SLIDE = BASE + '/slide'
RT_IMAGE = BASE + '/image'
RT_LAYOUT = BASE + '/slideLayout'
CT_SLIDE = ('application/vnd.openxmlformats-officedocument'
            '.presentationml.slide+xml')

INSET = 120000   # margem interna entre o cartao e a imagem
MAT = 80000      # moldura do cartao em redor da imagem
X_NUM = 11064240  # deslocamento x da caixa do numero de pagina
Y_TITULO = 256032
Y_CABECALHO = 1417320
Y_BULLETS = 1965960


def q(ns, tag):
    return '{%s}%s' % (ns, tag)


def bytes_xml(raiz):
    return (b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
            + etree.tostring(raiz))


def ler_partes(caminho):
    with zipfile.ZipFile(caminho) as z:
        ordem = list(z.namelist())
        return {n: z.read(n) for n in ordem}, ordem


def escrever_pptx(caminho, partes, ordem):
    with zipfile.ZipFile(caminho, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in ordem:
            z.writestr(n, partes[n])
        for n in partes:
            if n not in ordem:
                z.writestr(n, partes[n])


def texto_de(no):
    return ''.join(t.text or '' for t in no.iter(q(A, 't')))


def xfrm_de(no):
    x = no.find('.//' + q(A, 'xfrm'))
    o, e = x.find(q(A, 'off')), x.find(q(A, 'ext'))
    return (int(o.get('x')), int(o.get('y')), int(e.get('cx')),
            int(e.get('cy')))


def definir_xfrm(no, off=None, ext=None):
    x = no.find('.//' + q(A, 'xfrm'))
    o, e = x.find(q(A, 'off')), x.find(q(A, 'ext'))
    if off is not None:
        o.set('x', str(int(off[0])))
        o.set('y', str(int(off[1])))
    if ext is not None:
        e.set('cx', str(int(ext[0])))
        e.set('cy', str(int(ext[1])))


def forma_por_y(raiz, y):
    """Primeira forma de texto colocada na coordenada y indicada."""
    for sp in raiz.iter(q(P, 'sp')):
        if xfrm_de(sp)[1] == y:
            return sp
    raise RuntimeError('forma em y=%d nao encontrada' % y)


def novo_id(raiz):
    maior = 1
    for c in raiz.iter(q(P, 'cNvPr')):
        try:
            maior = max(maior, int(c.get('id')))
        except (TypeError, ValueError):
            pass
    return maior + 1


def limpar_texto(sp):
    tx = sp.find(q(P, 'txBody'))
    for par in tx.findall(q(A, 'p')):
        tx.remove(par)
    etree.SubElement(tx, q(A, 'p'))


def corpo_texto(no):
    tx = no.find(q(P, 'txBody'))
    if tx is None:
        tx = no.find(q(A, 'txBody'))
    if tx is None:
        raise RuntimeError('forma sem corpo de texto')
    return tx


def definir_texto(sp, texto):
    """Escreve `texto` mantendo a formatacao do primeiro paragrafo."""
    tx = corpo_texto(sp)
    paragrafos = tx.findall(q(A, 'p'))
    modelo = paragrafos[0]
    for extra in paragrafos[1:]:
        tx.remove(extra)
    for r in list(modelo.findall(q(A, 'r'))):
        modelo.remove(r)
    for br in list(modelo.findall(q(A, 'br'))):
        modelo.remove(br)
    r = etree.SubElement(modelo, q(A, 'r'))
    t = etree.SubElement(r, q(A, 't'))
    t.text = texto


def definir_bullets(sp, textos):
    tx = sp.find(q(P, 'txBody'))
    paragrafos = tx.findall(q(A, 'p'))
    modelo = copy.deepcopy(paragrafos[0])
    for par in paragrafos:
        tx.remove(par)
    for txt in textos:
        novo = copy.deepcopy(modelo)
        for r in list(novo.findall(q(A, 'r'))):
            novo.remove(r)
        r = etree.SubElement(novo, q(A, 'r'))
        t = etree.SubElement(r, q(A, 't'))
        t.text = txt
        tx.append(novo)


# ---------------------------------------------------------------- imagens --
def adicionar_imagem(partes, ordem, png):
    n = 1
    while ('ppt/media/image%d.png' % n) in partes:
        n += 1
    nome = 'ppt/media/image%d.png' % n
    with open(png, 'rb') as f:
        partes[nome] = f.read()
    ordem.append(nome)
    return nome


def ligar_imagem(partes, slide_parte, media_parte):
    rel_nome = 'ppt/slides/_rels/%s.rels' % slide_parte.rsplit('/', 1)[-1]
    if rel_nome in partes:
        raiz = etree.fromstring(partes[rel_nome])
    else:
        raiz = etree.Element(q(RELS, 'Relationships'))
    maior = 0
    for e in raiz:
        m = re.match(r'rId(\d+)$', e.get('Id') or '')
        if m:
            maior = max(maior, int(m.group(1)))
    rid = 'rId%d' % (maior + 1)
    e = etree.SubElement(raiz, q(RELS, 'Relationship'))
    e.set('Id', rid)
    e.set('Type', RT_IMAGE)
    e.set('Target', '../media/' + media_parte.rsplit('/', 1)[-1])
    partes[rel_nome] = bytes_xml(raiz)
    return rid


def construir_pic(rid, id_sp, off, ext):
    pic = etree.Element(q(P, 'pic'))
    nv = etree.SubElement(pic, q(P, 'nvPicPr'))
    c = etree.SubElement(nv, q(P, 'cNvPr'))
    c.set('id', str(id_sp))
    c.set('name', 'Figura %d' % id_sp)
    cn = etree.SubElement(nv, q(P, 'cNvPicPr'))
    etree.SubElement(cn, q(A, 'picLocks')).set('noChangeAspect', '1')
    etree.SubElement(nv, q(P, 'nvPr'))
    bf = etree.SubElement(pic, q(P, 'blipFill'))
    etree.SubElement(bf, q(A, 'blip')).set(q(R, 'embed'), rid)
    st = etree.SubElement(bf, q(A, 'stretch'))
    etree.SubElement(st, q(A, 'fillRect'))
    sp = etree.SubElement(pic, q(P, 'spPr'))
    xf = etree.SubElement(sp, q(A, 'xfrm'))
    o = etree.SubElement(xf, q(A, 'off'))
    o.set('x', str(int(off[0])))
    o.set('y', str(int(off[1])))
    e = etree.SubElement(xf, q(A, 'ext'))
    e.set('cx', str(int(ext[0])))
    e.set('cy', str(int(ext[1])))
    g = etree.SubElement(sp, q(A, 'prstGeom'))
    g.set('prst', 'rect')
    etree.SubElement(g, q(A, 'avLst'))
    return pic


def preencher_placeholder(raiz, partes, ordem, slide_parte, png, x_min=0,
                          x_max=0):
    """Troca o primeiro cartao '[ IMAGEM ]' pela imagem, ajustando o cartao."""
    for sp in raiz.iter(q(P, 'sp')):
        if not texto_de(sp).startswith('[ IMAGEM ]'):
            continue
        x, y, cx, cy = xfrm_de(sp)
        if x < x_min:
            cx -= x_min - x
            x = x_min
        if x_max:
            cx = x_max - x
        px, py = Image.open(png).size
        esc = min((cx - 2 * INSET) / px, (cy - 2 * INSET) / py)
        w, h = int(px * esc), int(py * esc)
        ccx, ccy = x + cx // 2, y + cy // 2
        definir_xfrm(sp, (ccx - (w + 2 * MAT) // 2, ccy - (h + 2 * MAT) // 2),
                     (w + 2 * MAT, h + 2 * MAT))
        limpar_texto(sp)
        media = adicionar_imagem(partes, ordem, png)
        rid = ligar_imagem(partes, slide_parte, media)
        sp.addnext(construir_pic(rid, novo_id(raiz),
                                 (ccx - w // 2, ccy - h // 2), (w, h)))
        return media.rsplit('/', 1)[-1]
    raise RuntimeError('sem espaco [ IMAGEM ] em ' + slide_parte)


# ------------------------------------------------------------- conteudos --
# (parte, ficheiro, x_minimo, x_maximo) - limites evitam sobreposicoes
PREENCHIMENTOS = [
    ('ppt/slides/slide6.xml', 'f1_por_autor.png', 6500000, 11600000),
    ('ppt/slides/slide7.xml', 'matriz_confusao_svm_caracteres_logo.png',
     0, 0),
    ('ppt/slides/slide8.xml', 'comparacao_representacoes_clustering.png',
     0, 0),
    ('ppt/slides/slide9.xml', 'entidades_por_autor.png', 0, 0),
]

NOVOS = [
    dict(parte='ppt/slides/slide13.xml',
         png='comparacao_modelos_classificacao.png',
         titulo='Comparação de modelos de classificação',
         cabecalho='Nove melhores de vinte e uma combinações',
         bullets=[
             '•  SGD com lemas: 87,57% accuracy e 74,90% Macro-F1, a melhor '
             'combinação do corpus.',
             '•  KNN com caracteres: 81,73% accuracy e 70,84% Macro-F1, o '
             'melhor equilíbrio entre as duas métricas.',
             '•  SVM linear estável em todas as representações (Macro-F1 entre '
             '68,14% e 69,44%).',
             '•  Regressão Logística perto de 80% de accuracy mas apenas '
             '63,05% de Macro-F1.',
             '•  Accuracy sempre acima do Macro-F1: efeito do desequilíbrio '
             'entre autores.',
             '•  Divisão fixa treino/teste: compara famílias de modelos, não '
             'substitui a validação LOWO.',
         ]),
    dict(parte='ppt/slides/slide14.xml',
         png='comparacao_modelos_clustering.png',
         titulo='Comparação de algoritmos de clustering',
         cabecalho='Nove algoritmos, oito grupos impostos',
         bullets=[
             '•  K-Means na frente: ARI 0,6212 e NMI 0,7546.',
             '•  Aglomerativo hierárquico com Ward muito próximo: ARI 0,5604 '
             'e NMI 0,7483.',
             '•  Misturas gaussianas (ARI 0,5196) e BIRCH (ARI 0,4373) '
             'fecham o grupo da frente.',
             '•  DBSCAN e Mean Shift colapsam tudo num único grupo; OPTICS '
             'fica-se pelos 0,2418.',
             '•  NMI acima do ARI em todos os métodos: grupos de tamanhos '
             'muito desiguais.',
             '•  K-Medoids estimado numa amostra estratificada de 800 '
             'excertos.',
         ]),
]

NOTA_GUIA = ('Nota: as figuras dos slides 6, 7, 9 e 11 e as comparações dos '
             'slides 8 e 10 já estão inseridas; falta obter o gráfico de '
             'distribuição do corpus (slide 3), o fluxo de pré-processamento '
             '(slide 4) e o esquema LOWO (slide 5).')
RENOME_GUIA = {'Slide 8': 'Slide 9', 'Slide 9': 'Slide 11'}
NOVAS_LINHAS = [
    ['Slide 8', 'Comparação de modelos de classificação',
     'comparacao_modelos_classificacao.png'],
    ['Slide 10', 'Comparação de algoritmos de clustering',
     'comparacao_modelos_clustering.png'],
]
ALTURA_LINHA = 457200
ALTURA_CABECALHO = 548640
Y_NOTA = 6035000


def garantir_png(partes):
    ct = etree.fromstring(partes['[Content_Types].xml'])
    existentes = {d.get('Extension').lower()
                  for d in ct.findall(q(CTS, 'Default'))}
    if 'png' not in existentes:
        d = etree.Element(q(CTS, 'Default'))
        d.set('Extension', 'png')
        d.set('ContentType', 'image/png')
        ct.insert(0, d)
        partes['[Content_Types].xml'] = bytes_xml(ct)


def criar_rels_slide(partes, ordem, parte, alvo_layout):
    rel_nome = 'ppt/slides/_rels/%s.rels' % parte.rsplit('/', 1)[-1]
    raiz = etree.Element(q(RELS, 'Relationships'))
    e = etree.SubElement(raiz, q(RELS, 'Relationship'))
    e.set('Id', 'rId1')
    e.set('Type', RT_LAYOUT)
    e.set('Target', alvo_layout)
    partes[rel_nome] = bytes_xml(raiz)
    if rel_nome not in ordem:
        ordem.append(rel_nome)


def registar_slide(partes, ordem, parte):
    if parte not in ordem:
        ordem.append(parte)
    ct = etree.fromstring(partes['[Content_Types].xml'])
    ov = etree.SubElement(ct, q(CTS, 'Override'))
    ov.set('PartName', '/' + parte)
    ov.set('ContentType', CT_SLIDE)
    partes['[Content_Types].xml'] = bytes_xml(ct)


def layout_de(partes, slide_parte):
    rel_nome = 'ppt/slides/_rels/%s.rels' % slide_parte.rsplit('/', 1)[-1]
    for e in etree.fromstring(partes[rel_nome]):
        if e.get('Type') == RT_LAYOUT:
            return e.get('Target')
    raise RuntimeError('slide sem layout: ' + slide_parte)


def construir_novo(arvore, partes, ordem, cfg, alvo_layout):
    definir_texto(forma_por_y(arvore, Y_TITULO), cfg['titulo'])
    definir_texto(forma_por_y(arvore, Y_CABECALHO), cfg['cabecalho'])
    definir_bullets(forma_por_y(arvore, Y_BULLETS), cfg['bullets'])
    definir_texto(forma_por_y(arvore, 6473952), '')
    criar_rels_slide(partes, ordem, cfg['parte'], alvo_layout)
    return preencher_placeholder(arvore, partes, ordem, cfg['parte'],
                                 os.path.join(FIG, cfg['png']))


def atualizar_guia(arvore):
    """Renomeia os 'Slide N' da tabela, acrescenta linhas e atualiza a nota."""
    quadro = arvore.find('.//' + q(P, 'graphicFrame'))
    tbl = quadro.find('.//' + q(A, 'tbl'))
    linhas = tbl.findall(q(A, 'tr'))
    for linha in linhas[1:]:
        celula = linha.findall(q(A, 'tc'))[0]
        atual = texto_de(celula).strip()
        if atual in RENOME_GUIA:
            definir_texto(celula, RENOME_GUIA[atual])
        linha.set('h', str(ALTURA_LINHA))
    linhas[0].set('h', str(ALTURA_CABECALHO))
    molde = copy.deepcopy(linhas[2])
    novas = []
    for valores in NOVAS_LINHAS:
        nova = copy.deepcopy(molde)
        for ext_lst in nova.findall(q(A, 'extLst')):
            nova.remove(ext_lst)
        for celula, texto in zip(nova.findall(q(A, 'tc')), valores):
            definir_texto(celula, texto)
        nova.set('h', str(ALTURA_LINHA))
        novas.append(nova)

    def numero(linha):
        m = re.search(r'(\d+)', texto_de(linha.findall(q(A, 'tc'))[0]))
        return int(m.group(1)) if m else 0

    corpo = linhas[1:] + novas
    for linha in linhas[1:]:
        tbl.remove(linha)
    for linha in sorted(corpo, key=numero):
        tbl.append(linha)
    quadro.find(q(P, 'xfrm')).find(q(A, 'ext')).set(
        'cy', str(ALTURA_CABECALHO + len(corpo) * ALTURA_LINHA))
    nota = [sp for sp in arvore.iter(q(P, 'sp'))
            if texto_de(sp).startswith('Nota:')][0]
    definir_xfrm(nota, off=(777240, Y_NOTA))
    definir_texto(nota, NOTA_GUIA)


def renumerar(tudo, ordem_slides):
    for i, parte in enumerate(ordem_slides, start=1):
        for sp in tudo[parte].iter(q(P, 'sp')):
            if xfrm_de(sp)[0] == X_NUM:
                definir_texto(sp, '' if i == 1 else str(i))


def atualizar_app(partes, total):
    """Poe a contagem de diapositivos de docProps/app.xml em dia."""
    nome = 'docProps/app.xml'
    raiz = etree.fromstring(partes[nome])
    raiz.find(q(EXT, 'Slides')).text = str(total)
    cabecalhos = raiz.find(q(EXT, 'HeadingPairs') + '/' + q(VT, 'vector'))
    cabecalhos.findall('.//' + q(VT, 'i4'))[-1].text = str(total)
    titulos = raiz.find(q(EXT, 'TitlesOfParts') + '/' + q(VT, 'vector'))
    rotulos = titulos.findall(q(VT, 'lpstr'))
    modelo = rotulos[-1].text
    for _ in range(2):
        etree.SubElement(titulos, q(VT, 'lpstr')).text = modelo
    titulos.set('size', str(len(rotulos) + 2))
    partes[nome] = bytes_xml(raiz)



def main():
    shutil.copyfile(PPTX, BACKUP)
    partes, ordem = ler_partes(PPTX)
    garantir_png(partes)
    arvores = {n: etree.fromstring(partes[n]) for n in partes
               if re.match(r'ppt/slides/slide\d+\.xml$', n)}
    base = arvores['ppt/slides/slide7.xml']
    alvo_layout = layout_de(partes, 'ppt/slides/slide7.xml')

    novos = {}
    for cfg in NOVOS:                       # clonar antes de preencher o 7
        arvore = copy.deepcopy(base)
        construir_novo(arvore, partes, ordem, cfg, alvo_layout)
        novos[cfg['parte']] = arvore
        registar_slide(partes, ordem, cfg['parte'])

    for parte, png, x_min, x_max in PREENCHIMENTOS:
        preencher_placeholder(arvores[parte], partes, ordem, parte,
                              os.path.join(FIG, png), x_min, x_max)

    atualizar_guia(arvores['ppt/slides/slide12.xml'])
    tudo = dict(arvores)
    tudo.update(novos)

    pres = etree.fromstring(partes['ppt/presentation.xml'])
    lst = pres.find(q(P, 'sldIdLst'))
    atuais = list(lst)
    for e in atuais:
        lst.remove(e)
    rel_pres = 'ppt/_rels/presentation.xml.rels'
    prels = etree.fromstring(partes[rel_pres])
    rid_atual = max(int(re.match(r'rId(\d+)$', e.get('Id')).group(1))
                    for e in prels if re.match(r'rId(\d+)$', e.get('Id') or ''))
    id_atual = max(int(e.get('id')) for e in atuais)
    criados = {}
    for cfg in NOVOS:
        rid_atual += 1
        id_atual += 1
        e = etree.SubElement(prels, q(RELS, 'Relationship'))
        e.set('Id', 'rId%d' % rid_atual)
        e.set('Type', RT_SLIDE)
        e.set('Target', 'slides/' + cfg['parte'].rsplit('/', 1)[-1])
        el = etree.Element(q(P, 'sldId'))
        el.set('id', str(id_atual))
        el.set(q(R, 'id'), 'rId%d' % rid_atual)
        criados[cfg['parte']] = el
    ordem_final = (atuais[:7] + [criados['ppt/slides/slide13.xml']]
                   + atuais[7:8] + [criados['ppt/slides/slide14.xml']]
                   + atuais[8:])
    for e in ordem_final:
        lst.append(e)
    mapa = {e.get('Id'): e.get('Target') for e in prels}
    partes[rel_pres] = bytes_xml(prels)
    partes['ppt/presentation.xml'] = bytes_xml(pres)

    renumerar(tudo, ['ppt/' + mapa[e.get(q(R, 'id'))] for e in ordem_final])
    atualizar_app(partes, len(ordem_final))

    for parte, arvore in tudo.items():
        partes[parte] = bytes_xml(arvore)
    escrever_pptx(PPTX, partes, ordem)
    print('slides na apresentacao:', len(ordem_final))
    for i, e in enumerate(ordem_final, start=1):
        print('  %2d  %s' % (i, mapa[e.get(q(R, 'id'))]))
    print('media:', sorted(n for n in partes if n.startswith('ppt/media/')))
    print('backup:', BACKUP)


if __name__ == '__main__':
    main()



