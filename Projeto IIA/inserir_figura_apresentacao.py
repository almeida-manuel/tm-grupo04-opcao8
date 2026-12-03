# -*- coding: utf-8 -*-
"""Insere uma figura num espaco reservado '[ IMAGEM ]' da apresentacao.

Complementa o atualizar_apresentacao_figuras.py, que corre uma unica vez sobre
a versao sem imagens. Serve para preencher um espaco reservado isolado - por
exemplo o fluxo de pre-processamento do slide 4 - sem gerar a apresentacao de
novo.

Uso:
    python inserir_figura_apresentacao.py 4 fluxo_preprocessamento.png
    python inserir_figura_apresentacao.py slide4.xml figura.png --guia 4
    python inserir_figura_apresentacao.py 13 comparacao_modelos.png --guia 8
    python inserir_figura_apresentacao.py 5 esquema_lowo.png --sem-guia

  * o slide aceita-se por numero ('4') ou por nome ('slide4.xml');
  * a figura aceita-se por nome de paper/figuras ou por caminho completo;
  * a palavra-chave opcional escolhe o espaco reservado quando o slide tem
    mais do que um;
  * --guia N da o numero da linha da tabela do guia (por omissao, o numero
    do slide; as tabelas de comparacao sao as linhas 8 e 10);
  * --pptx caminho aponta para outra apresentacao;
  * --sem-guia deixa a tabela e a nota do guia como estao.

Na tabela do guia, a ultima coluna da linha passa a levar o nome do ficheiro
- a convencao das figuras que ja estavam inseridas - e a nota e reescrita com
o que ainda falta. Antes de gravar, a apresentacao vai para
_tmp_pptx/antes_de_inserir_*. A imagem e centrada dentro dos limites do espaco
reservado, sem sair da coluna e sem tocar em mais nenhuma caixa de texto.
NAO e idempotente: cada corre acrescenta um PNG novo a ppt/media - para
repetir com outra figura, restaure primeiro essa copia.
Validacao: python _tmp_pptx/validar.py <pptx>
"""
import os
import re
import shutil
import sys

from lxml import etree
from PIL import Image

import atualizar_apresentacao_figuras as af

PPTX = os.path.join(af.ROOT, 'apresentacao_atribuicao_autoria_'
                             'literatura_portuguesa.pptx')
q, P, A = af.q, af.P, af.A


# --------------------------------------------------------------- argumentos --
def nome_do_slide(valor):
    nome = valor if valor.endswith('.xml') else 'slide%s.xml' % valor
    if not re.match(r'^slide\d+\.xml$', nome):
        raise SystemExit('slide invalido: ' + valor)
    return nome


def png_da_figura(valor):
    """Aceita um nome de paper/figuras ou um caminho para o PNG."""
    caminho = valor if valor.endswith('.png') else valor + '.png'
    if not os.path.isabs(caminho) and not os.path.exists(caminho):
        candidato = os.path.join(af.FIG, caminho)
        if os.path.exists(candidato):
            caminho = candidato
    if not os.path.exists(caminho):
        raise SystemExit('figura nao encontrada: ' + valor)
    return caminho


def numero_da_linha(destino):
    """O numero de slide de um texto da tabela ('Slide 4')."""
    achado = re.search(r'(\d+)', destino)
    return int(achado.group(1)) if achado else 0


def argumentos(argv):
    """(pptx, destino, png, palavra-chave, linha do guia ou None)."""
    if not argv:
        raise SystemExit(__doc__.strip())
    pptx = argv[argv.index('--pptx') + 1] if '--pptx' in argv else PPTX
    resto, ignora = [], False
    for arg in argv:
        if ignora:
            ignora = False
        elif arg in ('--guia', '--pptx'):
            ignora = True
        elif not arg.startswith('--'):
            resto.append(arg)
    if len(resto) < 2:
        raise SystemExit('faltam o slide e a figura')
    linha = None
    if '--sem-guia' not in argv:
        if '--guia' in argv:
            linha = argv[argv.index('--guia') + 1]
        else:
            linha = numero_da_linha(nome_do_slide(resto[0]))
    return (pptx, nome_do_slide(resto[0]), png_da_figura(resto[1]),
            resto[2] if len(resto) > 2 else None,
            None if linha is None else int(linha))


# ------------------------------------------------------------------ insercao -
def espaco_reservado(arvore, chave):
    """O '[ IMAGEM ]' cujo texto contem `chave` (ou o primeiro do slide)."""
    for sp in arvore.iter(q(P, 'sp')):
        texto = af.texto_de(sp)
        if not texto.startswith('[ IMAGEM ]'):
            continue
        if chave is None or chave.lower() in texto.lower():
            return sp
    raise SystemExit('nenhum espaco reservado com a palavra-chave: %s' % chave)


def inserir(arvore, partes, ordem, parte, sp, png):
    """Poe a imagem no sitio do espaco reservado, dentro dos limites dele."""
    x, y, cx, cy = af.xfrm_de(sp)
    px, py = Image.open(png).size
    escala = min((cx - 2 * af.INSET) / px, (cy - 2 * af.INSET) / py)
    w, h = int(px * escala), int(py * escala)
    ccx, ccy = x + cx // 2, y + cy // 2
    af.definir_xfrm(sp, (ccx - (w + 2 * af.MAT) // 2,
                         ccy - (h + 2 * af.MAT) // 2),
                    (w + 2 * af.MAT, h + 2 * af.MAT))
    af.limpar_texto(sp)
    media = af.adicionar_imagem(partes, ordem, png)
    rid = af.ligar_imagem(partes, parte, media)
    sp.addnext(af.construir_pic(rid, af.novo_id(arvore),
                                (ccx - w // 2, ccy - h // 2), (w, h)))
    return media, (cx, cy), (w, h)


# --------------------------------------------------------------------- guia --
def tabela_do_guia(partes):
    """(parte, arvore, linhas da tabela do guia sem o cabecalho)."""
    for nome in sorted(partes):
        if not re.match(r'^ppt/slides/slide\d+\.xml$', nome):
            continue
        arvore = etree.fromstring(partes[nome])
        quadro = arvore.find('.//' + q(P, 'graphicFrame'))
        if quadro is None:
            continue
        linhas = quadro.find('.//' + q(A, 'tbl')).findall(q(A, 'tr'))
        return nome, arvore, linhas[1:]
    raise SystemExit('slide-guia com tabela nao encontrado')


def celulas(tr):
    """O texto das celulas de uma linha da tabela."""
    return [af.texto_de(c).strip() for c in tr.findall(q(A, 'tc'))]


def frase(itens):
    """'a, b e c' a partir de uma sequencia de textos."""
    itens = list(itens)
    if len(itens) == 1:
        return itens[0]
    if len(itens) == 2:
        return ' e '.join(itens)
    return ', '.join(itens[:-1]) + ' e ' + itens[-1]


def sem_tipo(texto):
    """'Gráfico de X' -> 'de X': tira o tipo de figura e a maiuscula."""
    for prefixo in ('Gráfico ', 'Grafico ', 'Tabela ', 'Figura '):
        if texto.startswith(prefixo):
            texto = texto[len(prefixo):]
    return texto[:1].lower() + texto[1:] if texto else texto


def nota_da_tabela(linhas):
    """A nota do guia: linhas com '.png' estao inseridas, as outras faltam."""
    celulas_linhas = [celulas(tr) for tr in linhas]
    feitas = sorted(numero_da_linha(c[0]) for c in celulas_linhas
                    if c[-1].lower().endswith('.png'))
    faltam = ['%s (slide %d)' % (sem_tipo(c[1]), numero_da_linha(c[0]))
              for c in celulas_linhas if not c[-1].lower().endswith('.png')]
    if not faltam:
        return 'Nota: todas as figuras da apresentação estão inseridas.'
    return ('Nota: as figuras dos slides %s já estão inseridas; falta %s.'
            % (frase([str(n) for n in feitas]), frase(faltam)))


def atualizar_guia(partes, linha, ficheiro):
    """Poem o nome do ficheiro na linha e reescrevem a nota do guia."""
    parte, arvore, trs = tabela_do_guia(partes)
    alvo = [tr for tr in trs if numero_da_linha(celulas(tr)[0]) == linha]
    if not alvo:
        print('aviso: a tabela do guia nao tem a linha do slide %d' % linha)
    for tr in alvo:
        af.definir_texto(tr.findall(q(A, 'tc'))[-1], ficheiro)
    nota = nota_da_tabela(trs)
    for sp in arvore.iter(q(P, 'sp')):
        if af.texto_de(sp).startswith('Nota:'):
            af.definir_texto(sp, nota)
    partes[parte] = af.bytes_xml(arvore)
    return parte, nota


# --------------------------------------------------------------------- main --
def main(argv):
    pptx, destino, png, chave, linha = argumentos(argv)
    parte = 'ppt/slides/' + destino
    copia = os.path.join(os.path.dirname(af.BACKUP),
                         'antes_de_inserir_' + os.path.basename(pptx))
    shutil.copyfile(pptx, copia)          # nao toca no SEM_IMG do outro script
    partes, ordem = af.ler_partes(pptx)
    if parte not in partes:
        raise SystemExit('slide nao existe na apresentacao: ' + parte)
    arvore = etree.fromstring(partes[parte])
    reservado = espaco_reservado(arvore, chave)
    media, (cx, cy), (w, h) = inserir(arvore, partes, ordem, parte,
                                      reservado, png)
    partes[parte] = af.bytes_xml(arvore)
    guia = (atualizar_guia(partes, linha, os.path.basename(png))
            if linha else None)
    af.garantir_png(partes)
    af.escrever_pptx(pptx, partes, ordem)
    print('%s <- %s' % (os.path.basename(pptx), os.path.basename(png)))
    print('  ficheiro: %s (%d KB)'
          % (media.rsplit('/', 1)[-1], len(partes[media]) // 1024))
    print('  reservado cx=%d cy=%d -> imagem %dx%d EMU centrada'
          % (cx, cy, w, h))
    if guia:
        print('  guia: %s' % guia[1])
    resto = [n.rsplit('/', 1)[-1] for n in sorted(partes)
             if re.match(r'^ppt/slides/slide\d+\.xml$', n)
             and b'[ IMAGEM ]' in partes[n]]
    print('  ainda por preencher: %s' % ', '.join(resto) if resto
          else '  nao ficaram espacos reservados por preencher')
    print('  copia anterior: %s' % copia)
    print('validar: python _tmp_pptx/validar.py "%s"' % pptx)


if __name__ == '__main__':
    main(sys.argv[1:])

