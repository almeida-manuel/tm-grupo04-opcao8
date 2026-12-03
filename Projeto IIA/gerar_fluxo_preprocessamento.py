# -*- coding: utf-8 -*-
"""Gera o diagrama do fluxo de pre-processamento do corpus.

A figura e desenhada para o cartao do slide 4 da apresentacao (14,73 x
5,08 cm). A apresentacao tira 120000 EMU de margem e 80000 de moldura em
redor da imagem, e a altura e o que aperta: la fica a 12,79 x 4,41 cm,
ou 87% do corpo de letra desta figura (titulos 9,1 -> 7,9 pt, corpo
7,5 -> 6,5 pt).

Etapas e numeros foram retirados dos notebooks 01, 02, 04 e 05 e de
data/processed/corpus_preprocessado.csv:
  * 30 obras, 11 autores, 2 363 excertos, 1 889 313 palavras;
  * divisao fixa por obra com 1 554 excertos de treino e 531 de teste;
  * avaliacao LOWO com 27 obras;
  * TF-IDF com 50 000 features na classificacao e 10 000 + SVD(100) no
    clustering.

Saida: paper/figuras/fluxo_preprocessamento.png
Uso: python gerar_fluxo_preprocessamento.py [caminho_para_o_png]
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt              # noqa: E402
from matplotlib import font_manager          # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    RAIZ, 'paper', 'figuras', 'fluxo_preprocessamento.png')

CM = 1 / 2.54
LARGURA, ALTURA = 14.73 * CM, 5.08 * CM      # tamanho do cartao no diapositivo
DPI = 300

# Paleta do tema da apresentacao (ppt/slides/slide4.xml)
AZUL = '#182A44'
VERDE = '#228084'
CINZA = '#637080'
CLARO = '#F3F6F9'

TITULO = 'Fluxo de pré-processamento'
NOTA = ('TF-IDF ajustado só nos dados de treino · até 50 000 features '
        '(classificação) · 10 000 + SVD(100) no clustering')

# (titulo, linha 1, linha 2) por ordem de execucao
ETAPAS = [
    ('BNDigital', '30 obras · 11 autores', 'PDF digitalizados'),
    ('Extração de texto', 'PyMuPDF', 'duplicados e OCR revistos'),
    ('Corpus', '2 363 excertos', '1 889 313 palavras'),
    ('spaCy pt_core_news_sm', 'tokens e lemas',
     'entidades PER / LOC / ORG'),
    ('TF-IDF', 'palavras 1–2 g · lemas 1–2 g', 'caracteres 3–5 g'),
    ('Divisão por obra', '1 554 treino · 531 teste', 'LOWO: 27 obras'),
]

# Geometria em fracoes do eixo (x: 0..1 da largura, y: 0..1 da altura)
MARGEM = 0.0220
BOX_L, BOX_A = 0.2867, 0.2550                # largura e altura do cartao
PASSO_COLUNA = 0.3347
COLUNAS = [MARGEM, MARGEM + PASSO_COLUNA, MARGEM + 2 * PASSO_COLUNA]
FILEIRA_CIMA, FILEIRA_BAIXO = 0.6550, 0.2750
Y_TITULO = 0.9250
Y_NOTA = 0.0480
DESLOCA_TITULO, DESLOCA_LINHA = 0.0550, 0.0680
FIG = None


def escolher_tipo():
    """Escolhe o tipo de letra do tema quando exista no sistema."""
    disponiveis = {f.name for f in font_manager.fontManager.ttflist}
    for nome in ('Aptos', 'Calibri', 'Arial', 'Segoe UI', 'DejaVu Sans'):
        if nome in disponiveis:
            return nome
    return 'DejaVu Sans'


def centro(indice):
    """Centro (x, y) do cartao da etapa `indice` (0 a 5)."""
    if indice < 3:               # fileira de cima, da esquerda para a direita
        return COLUNAS[indice] + BOX_L / 2, FILEIRA_CIMA
    return COLUNAS[indice - 3] + BOX_L / 2, FILEIRA_BAIXO


def cabecalho(ax):
    ax.text(MARGEM, Y_TITULO, TITULO, ha='left', va='center', fontsize=11,
            color=AZUL, fontweight='bold')
    ax.add_patch(FancyBboxPatch((MARGEM, Y_TITULO - 0.0560), 0.0750, 0.0180,
                                boxstyle='square,pad=0', linewidth=0,
                                facecolor=VERDE))


def desenhar_etapa(ax, indice):
    """Desenha um cartao de etapa e devolve os objetos de texto usados."""
    cx, cy = centro(indice)
    titulo, linha1, linha2 = ETAPAS[indice]
    ax.add_patch(FancyBboxPatch(
        (cx - BOX_L / 2, cy - BOX_A / 2), BOX_L, BOX_A,
        boxstyle='round,pad=0,rounding_size=0.020', linewidth=0.9,
        edgecolor=VERDE, facecolor=CLARO,
        mutation_aspect=BOX_L * LARGURA / (BOX_A * ALTURA)))
    y = cy + BOX_A / 2 - DESLOCA_TITULO
    textos = [ax.text(cx, y, titulo, ha='center', va='center', fontsize=9.1,
                      color=AZUL, fontweight='bold')]
    for k, linha in enumerate((linha1, linha2), start=1):
        textos.append(ax.text(cx, y - DESLOCA_LINHA * k, linha, ha='center',
                              va='center', fontsize=7.5, color=CINZA))
    return textos


def ajustar(fig, objetos, largura_max, altura_max, fator=0.93, tentativas=14):
    """Encolhe os textos ate caberem no cartao; devolve o menor corpo."""
    render = fig.canvas.get_renderer()
    for _ in range(tentativas):
        caixas = [o.get_window_extent(renderer=render) for o in objetos]
        larga = max(c.width for c in caixas)
        alta = max(c.y1 for c in caixas) - min(c.y0 for c in caixas)
        if larga <= largura_max and alta <= altura_max:
            break
        for o in objetos:
            o.set_fontsize(o.get_fontsize() * fator)
    return min(o.get_fontsize() for o in objetos)


def ligacoes(ax):
    """Setas entre etapas consecutivas e a volta da etapa 3 para a 4."""
    meio = (FILEIRA_CIMA + FILEIRA_BAIXO) / 2 - 0.0100
    for indice in (0, 1, 3, 4):
        cx, cy = centro(indice)
        outro, _ = centro(indice + 1)
        ax.annotate('', xy=(outro - BOX_L / 2 - 0.0040, cy),
                    xytext=(cx + BOX_L / 2 + 0.0040, cy),
                    arrowprops=dict(arrowstyle='-|>', color=VERDE, lw=1.1,
                                    shrinkA=0, shrinkB=0, mutation_scale=9))
    saida_x, saida_y = centro(2)
    entra_x, entra_y = centro(3)
    ax.plot([saida_x, saida_x], [saida_y - BOX_A / 2 - 0.0060, meio],
            color=VERDE, lw=1.0, linestyle=(0, (3, 2)))
    ax.plot([saida_x, entra_x], [meio, meio], color=VERDE, lw=1.0,
            linestyle=(0, (3, 2)))
    ax.annotate('', xy=(entra_x, entra_y + BOX_A / 2 + 0.0030),
                xytext=(entra_x, meio),
                arrowprops=dict(arrowstyle='-|>', color=VERDE, lw=1.0,
                                linestyle=(0, (3, 2)), shrinkA=0, shrinkB=0,
                                mutation_scale=9))


def main():
    global FIG
    tipo = escolher_tipo()
    plt.rcParams['font.family'] = tipo
    plt.rcParams['axes.unicode_minus'] = False
    FIG = plt.figure(figsize=(LARGURA, ALTURA), dpi=DPI)
    ax = FIG.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    cabecalho(ax)
    largura_px = (BOX_L - 0.0200) * LARGURA * DPI
    altura_px = (BOX_A - 0.0300) * ALTURA * DPI
    menores = [ajustar(FIG, desenhar_etapa(ax, i), largura_px, altura_px)
               for i in range(len(ETAPAS))]
    ligacoes(ax)
    nota = ax.text(0.5, Y_NOTA, NOTA, ha='center', va='center', fontsize=6.5,
                   color=CINZA)
    ajustar(FIG, [nota], 0.9550 * LARGURA * DPI, 0.0450 * ALTURA * DPI)

    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    FIG.savefig(SAIDA, dpi=DPI)
    plt.close(FIG)
    print('figura:', SAIDA)
    print('tipo de letra: %s' % tipo)
    print('corpo de letra mais pequeno nas etapas: %.1f pt' % min(menores))
    print('dimensao: %.2f x %.2f cm a %d dpi'
          % (LARGURA * 2.54, ALTURA * 2.54, DPI))


if __name__ == '__main__':
    main()


