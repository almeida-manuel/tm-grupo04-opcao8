# -*- coding: utf-8 -*-
"""Insere as figuras de paper/figuras no artigo .docx, com legendas e
referencias cruzadas no texto."""
import os
import shutil
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph

ROOT = r'c:\Users\cpereira\OneDrive - CENTI\Ambiente de Trabalho\Projeto IIA'
DOCX = os.path.join(ROOT, 'artigo_text_mining_atribuicao_autoria.docx')
BACKUP = os.path.join(ROOT, 'artigo_text_mining_atribuicao_autoria_sem_figuras.docx')
FIGDIR = os.path.join(ROOT, 'paper', 'figuras')

doc = Document(DOCX)

if doc.inline_shapes:
    sys.exit('O documento já contém figuras. Restaure o backup '
             '(artigo_text_mining_atribuicao_autoria_sem_figuras.docx) '
             'antes de repetir a inserção.')


# ---------------------------------------------------------------- helpers ---
def find_para(snippet, expect=1):
    hits = [p for p in doc.paragraphs if snippet in p.text]
    if len(hits) != expect:
        sys.exit('ERRO: snippet %r encontrou %d paragrafos (esperava %d)'
                 % (snippet, len(hits), expect))
    return hits[0]


def replace_in_para(para, old, new):
    """Substituicao segura: todos os paragrafos-alvo tem um unico run."""
    texto = para.text
    if old not in texto:
        sys.exit('ERRO: texto nao encontrado: %r' % old)
    if len(para.runs) != 1:
        sys.exit('ERRO: paragrafo com %d runs, substituicao insegura' % len(para.runs))
    para.runs[0].text = texto.replace(old, new, 1)


def insert_paragraph_after(anchor_para):
    new_p = OxmlElement('w:p')
    anchor_para._p.addnext(new_p)
    return Paragraph(new_p, anchor_para._parent)


def add_figure(after_para, filename, width_in, label, caption):
    path = os.path.join(FIGDIR, filename)
    if not os.path.isfile(path):
        sys.exit('ERRO: figura em falta: ' + path)

    p_fig = insert_paragraph_after(after_para)          # paragrafo da imagem
    p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig.paragraph_format.space_before = Pt(12)
    p_fig.paragraph_format.space_after = Pt(4)
    p_fig.paragraph_format.keep_with_next = True
    p_fig.add_run().add_picture(path, width=Inches(width_in))

    p_cap = insert_paragraph_after(p_fig)               # paragrafo da legenda
    p_cap.style = doc.styles['Caption']
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(14)
    p_cap.add_run(label + ' \u2014 ').bold = True
    p_cap.add_run(caption).bold = False
    return p_cap


# ------------------------------------------------------- backup do original ---
if not os.path.exists(BACKUP):
    shutil.copy2(DOCX, BACKUP)
    print('Backup criado:', os.path.basename(BACKUP))

# ----------------------------------------------- ancoras (por texto unico) ---
a_zipf = find_para('compatível com o padrão frequentemente associado à lei de Zipf')
a_f1 = find_para('Camilo Castelo Branco obteve F1 de 0,810')
a_matriz = find_para('Também se observam confusões de excertos de Júlio Dinis')
a_clust = find_para('Não existe, portanto, uma representação que domine')
a_ner = find_para('Após normalização, foram contabilizadas')

# ------------------------------------------------ referencias cruzadas texto ---
replace_in_para(
    a_zipf,
    'em escala log-log, compatível',
    'em escala log-log (Figura 1), compatível')
replace_in_para(
    a_f1,
    'Camilo Castelo Branco obteve F1 de 0,810.',
    'Camilo Castelo Branco obteve F1 de 0,810 (Figura 2).')
replace_in_para(
    a_matriz,
    'A matriz de confusão evidencia confusões',
    'A matriz de confusão (Figura 3) evidencia confusões')
replace_in_para(
    a_matriz,
    'confusões de excertos de Júlio Dinis com Camilo Castelo Branco.',
    'confusões de excertos de Júlio Dinis com Camilo Castelo Branco. '
    'A Figura 4 compara as confusões deste classificador com as de um '
    'vizinho mais próximo (KNN) avaliado nas mesmas condições.')
replace_in_para(
    a_clust,
    'que domine simultaneamente nas duas métricas.',
    'que domine simultaneamente nas duas métricas (Figura 5).')
replace_in_para(
    a_ner,
    'referências recorrentes nas narrativas.',
    'referências recorrentes nas narrativas. '
    'A Figura 6 apresenta a repartição percentual por tipo de entidade '
    'em cada autor.')


# ----------------------------------------------------------------- figuras ---
add_figure(
    a_zipf, 'lei_de_zipf.png', 6.00, 'Figura 1',
    'Relação entre frequência e rango do vocabulário do corpus em escala '
    'log-log, com o ajustamento linear (expoente 1,201) sobreposto à '
    'frequência observada.')

add_figure(
    a_f1, 'f1_por_autor.png', 5.80, 'Figura 2',
    'F1-score por autor obtido pelo SVM com TF-IDF de caracteres na validação '
    'Leave-One-Work-Out; a linha tracejada indica o Macro-F1 global (0,6975).')

legenda_matriz = add_figure(
    a_matriz, 'matriz_confusao_svm_caracteres_logo.png', 5.50, 'Figura 3',
    'Matriz de confusão do SVM com TF-IDF de caracteres na validação '
    'Leave-One-Work-Out, expressa em número de excertos (linhas: autor '
    'verdadeiro; colunas: autor previsto).')

add_figure(
    legenda_matriz, 'comparacao_erros_svm_knn.png', 6.20, 'Figura 4',
    'Principais confusões atribuídas ao SVM com TF-IDF de caracteres e a um '
    'classificador KNN com a mesma representação, ambos avaliados por '
    'Leave-One-Work-Out.')

add_figure(
    a_clust, 'comparacao_representacoes_clustering.png', 5.30, 'Figura 5',
    'Concordância entre os agrupamentos obtidos por K-Means e as autorias de '
    'referência (ARI e NMI) nas representações de caracteres e de palavras.')

add_figure(
    a_ner, 'entidades_por_autor.png', 6.20, 'Figura 6',
    'Distribuição percentual das entidades nomeadas identificadas em cada '
    'autor (pessoas, localizações e organizações).')

# --------------------------------- remover instrucoes graficas ja cumpridas ---
h_graf = find_para('Elementos gráficos a inserir na versão final')
p_instr = find_para('As figuras produzidas no ambiente local do projeto')
p_nota = find_para('Nota editorial: confirmar a ordem e grafia dos nomes')

p_instr._p.getparent().remove(p_instr._p)
h_graf.runs[0].text = 'Nota editorial'
replace_in_para(
    p_nota,
    'Nota editorial: confirmar a ordem',
    'Confirmar a ordem')

doc.save(DOCX)
print('OK: documento gravado ->', DOCX)

