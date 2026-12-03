# -*- coding: utf-8 -*-
"""Insere as figuras novas de comparacao (classificacao e clustering) no
artigo e redige a respetiva analise.

Parte do documento com seis figuras e produz o documento com oito:

    Figura 5  comparacao_modelos_classificacao.png  (fim da seccao 6.1)
    Figura 7  comparacao_modelos_clustering.png     (fim da seccao 6.2)

As figuras antes numeradas como 5 e 6 passam a 6 e 8, tambem nas referencias
do corpo do texto. Todo o formato (paragrafo de corpo, paragrafo de imagem e
estilo Legenda) e copiado de paragrafos ja existentes, por clonagem de XML.

Uso:
    python inserir_figuras_novas.py

O script aborta se o documento nao tiver exatamente seis figuras e seis
legendas, para impedir duplicacoes. Para repetir a operacao, comecar a partir
de artigo_text_mining_atribuicao_autoria_6_figuras.docx.
"""
import copy
import os
import re

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches
from docx.text.paragraph import Paragraph

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(ROOT, 'artigo_text_mining_atribuicao_autoria.docx')
FIG = os.path.join(ROOT, 'paper', 'figuras')

CLASS_PNG = os.path.join(FIG, 'comparacao_modelos_classificacao.png')
CLUS_PNG = os.path.join(FIG, 'comparacao_modelos_clustering.png')
LARGURA = Inches(6.2)

RENUM = {5: 6, 6: 8}
RX_FIG = re.compile(r'(Figura\s+)(\d+)')
RX_REF = re.compile(r'Figura\s+(\d+)')

# --- ancora dos dois blocos: ultimo paragrafo de cada subseccao -----------
ANCLASS = 'Estes resultados mostram que a accuracy global'
ANCLUS = 'As experiências com DBSCAN e Mean Shift'

LEG_CLASS = ('Comparação das nove melhores combinações entre classificador e '
             'representação textual na avaliação com divisão fixa treino/'
             'teste, ordenadas por Macro-F1; as restantes doze combinações do '
             'plano experimental obtiveram valores inferiores.')

LEG_CLUS = ('Concordância entre os agrupamentos obtidos por nove algoritmos '
            'de clustering e as autorias de referência (ARI e NMI), sobre a '
            'mesma representação TF-IDF reduzida e com oito grupos impostos.')

PAR_A1 = ('Para além da comparação entre os dois modelos de referência, o plano '
          'experimental avaliou outras famílias de classificadores cruzadas com '
          'as três representações textuais, num total de vinte e uma '
          'combinações, todas avaliadas com divisão fixa treino/teste. A '
          'Figura 5 sintetiza as nove melhores, ordenadas por Macro-F1. O SGD '
          'Classifier com lematização destaca-se como a configuração mais '
          'forte do corpus, com 0,8757 de accuracy e 0,7490 de Macro-F1, sendo '
          'a única a ultrapassar o limiar de 0,74 naquela métrica; a mesma '
          'família mantém um nível elevado com TF-IDF de palavras (0,8682 e '
          '0,7356). Segue-se o KNN com TF-IDF de caracteres (0,8173 e 0,7084) '
          'que, tendo uma accuracy inferior à do SVM, apresenta o melhor '
          'equilíbrio entre as duas métricas no conjunto apresentado. O SVM '
          'linear revela um desempenho muito estável entre representações, com '
          'Macro-F1 entre 0,6814 e 0,6944, confirmando a sua robustez, mas sem '
          'vantagem face às restantes famílias lineares; já a Regressão '
          'Logística, apesar de uma accuracy próxima de 0,80, se fica por um '
          'Macro-F1 de 0,6305, o valor mais baixo do painel.')

PAR_A2 = ('Dois padrões transversais merecem registo. O primeiro é o '
          'afastamento sistemático entre accuracy e Macro-F1, da ordem de 0,109 '
          'a 0,174 pontos em todos os modelos: uma vez que o Macro-F1 penaliza '
          'o desequilíbrio entre classes, a diferença confirma que os acertos '
          'se concentram nos autores mais representados, como as Figuras 2 e 3 '
          'já ilustravam. O segundo é a interação entre a família do '
          'classificador e o tipo de representação: as diferenças entre modelos '
          'lineares residem sobretudo na função de perda e na regularização, '
          'com o SGD a revelar maior sensibilidade às representações '
          'lematizadas e léxicas, ao passo que o SVM linear permanece quase '
          'invariante; o KNN, baseado em distâncias, retira pelo contrário '
          'vantagem dos n-gramas de caracteres (0,7084 contra 0,6438 com '
          'palavras), mais robustos à variação lexical. As famílias mais '
          'distantes das primeiras posições (Naive Bayes até 0,5726, Random '
          'Forest até 0,4651 e Árvore de Decisão até 0,2851) ficaram de fora do '
          'gráfico por margem clara, o que reforça a adequação dos '
          'classificadores lineares a espaços de características esparsos e de '
          'elevada dimensionalidade como os que resultam da vectorização '
          'TF-IDF. Vale aqui a ressalva já feita sobre a divisão fixa: estes '
          'valores servem para comparar famílias de modelos entre si, não para '
          'estimar a capacidade de generalização a obras inéditas.')

PAR_B1 = ('A Figura 7 alarga a comparação a nove algoritmos, abrangendo métodos '
          'de partição (K-Means e K-Medoids), aglomerativos hierárquicos com '
          'critério de Ward e de Average, modelos de mistura gaussianos, BIRCH '
          'e os métodos de densidade referidos, sempre sobre a mesma '
          'representação TF-IDF reduzida e com oito grupos impostos. O K-Means '
          '(ARI 0,6212; NMI 0,7546) e o aglomerativo hierárquico com critério '
          'de Ward (0,5604; 0,7483) lideram, seguidos dos modelos de mistura '
          'gaussianos (0,5196; 0,7057) e do BIRCH (0,4373; 0,6945): quatro '
          'abordagens conceptualmente distintas que convergem para uma leitura '
          'autorial razoável dos dados. O K-Medoids com distância de cosseno '
          '(0,3283; 0,4795) e o hierárquico com critério Average (0,2678; '
          '0,5275) situam-se num plano intermédio, e o OPTICS (0,2418; 0,5929) '
          'confirma o perfil assimétrico já mencionado, preservando informação '
          'mútua razoável mas deixando 1 378 excertos sem grupo atribuído, o '
          'que penaliza fortemente o ARI.')

PAR_B2 = ('Dois indicadores complementares merecem destaque. O NMI supera o ARI '
          'em todos os métodos, consequência dos tamanhos de grupo muito '
          'desiguais: há informação mútua considerável entre grupo e autoria '
          'mesmo quando a concordância pareada é modesta, o que explica que '
          'métodos com ARI baixo, como o OPTICS, não sejam propriamente '
          'inúteis. A clivagem mais nítida não é, assim, entre algoritmos '
          'melhores ou piores, mas entre famílias: os métodos que impõem o '
          'número de grupos, caso da partição, dos hierárquicos, das misturas '
          'gaussianas e do BIRCH, aproveitam a estrutura do espaço TF-IDF, ao '
          'passo que os que a tentam inferir a partir da densidade local não '
          'encontram regiões densas num espaço onde as distâncias de cosseno se '
          'concentram num intervalo estreito. Resta uma ressalva de leitura: o '
          'K-Medoids foi estimado sobre uma amostra estratificada de 800 '
          'excertos, pelo que os seus valores não são perfeitamente comparáveis '
          'com os das restantes metodologias.')

NOTA = ('Notas desta revisão: a Figura 5 condensa as nove melhores combinações '
        'de um plano experimental com vinte e uma, assente na divisão fixa '
        'treino/teste, estando as restantes doze registadas em '
        'results/metrics/comparacao_21_experiencias.csv; o K-Medoids da Figura '
        '7 foi estimado sobre uma amostra estratificada de 800 excertos, pelo '
        'que a sua barra não é diretamente comparável com a das outras oito '
        'metodologias; e acresce a possibilidade de incluir uma figura de '
        'distribuição do corpo documental por autor, cuja assimetria é hoje '
        'descrita apenas por palavras na secção 4. Mantêm-se excluídos a matriz '
        'de confusão do modelo exploratório com palavras e o gráfico de '
        'comparação entre distribuições de Zipf, cujo ficheiro se encontra '
        'vazio.')


def legendas(doc):
    return [p for p in doc.paragraphs if p.style.name == 'Caption']


def numero_legenda(par):
    m = RX_FIG.search(par.text)
    return int(m.group(2)) if m else None


def por_marca(doc, marca):
    for p in doc.paragraphs:
        if marca in p.text:
            return p
    raise RuntimeError('paragrafo nao encontrado: ' + marca)


def renumerar(doc):
    """Aplica RENUM a todas as ocorrencias de 'Figura N' no documento."""
    def troca(m):
        n = int(m.group(2))
        return m.group(1) + str(RENUM.get(n, n))
    for par in doc.paragraphs:
        for run in par.runs:
            if RX_FIG.search(run.text):
                run.text = RX_FIG.sub(troca, run.text)


def _definir_texto(run_el, texto):
    for filho in list(run_el):
        if filho.tag != qn('w:rPr'):
            run_el.remove(filho)
    no = OxmlElement('w:t')
    no.set(qn('xml:space'), 'preserve')
    no.text = texto
    run_el.append(no)


def clonar_corpo(template, texto):
    p = copy.deepcopy(template._p)
    runs = p.findall(qn('w:r'))
    if not runs:
        raise RuntimeError('modelo de corpo sem runs')
    for extra in runs[1:]:
        p.remove(extra)
    _definir_texto(runs[0], texto)
    return p


def clonar_legenda(template, numero, texto):
    p = copy.deepcopy(template._p)
    runs = p.findall(qn('w:r'))
    if len(runs) < 2:
        raise RuntimeError('modelo de legenda sem dois runs')
    for extra in runs[2:]:
        p.remove(extra)
    _definir_texto(runs[0], 'Figura %d — ' % numero)
    _definir_texto(runs[1], texto)
    return p


def modelo_imagem(doc):
    for par in doc.paragraphs:
        if par._p.findall('.//' + qn('w:drawing')):
            p = copy.deepcopy(par._p)
            for r in p.findall(qn('w:r')):
                p.remove(r)
            return p
    raise RuntimeError('documento sem paragrafo de imagem')


def inserir_apos(doc, ancora, numero, png, legenda, textos, mod_imagem,
                 mod_legenda):
    """Insere depois de `ancora`: paragrafos de texto, imagem e legenda."""
    anterior = ancora._p
    for texto in textos:
        el = clonar_corpo(ancora, texto)
        anterior.addnext(el)
        anterior = el
    el_img = copy.deepcopy(mod_imagem)
    anterior.addnext(el_img)
    Paragraph(el_img, ancora._parent).add_run().add_picture(png,
                                                            width=LARGURA)
    anterior = el_img
    el_cap = clonar_legenda(mod_legenda, numero, legenda)
    anterior.addnext(el_cap)
    return el_cap


def acrescentar_nota(doc):
    ultimo = doc.paragraphs[-1]
    ultimo._p.addnext(clonar_corpo(ultimo, NOTA))


def main():
    doc = Document(DOCX)
    n_fig, n_leg = len(doc.inline_shapes), len(legendas(doc))
    print('estado inicial: figuras=%d legendas=%d paragrafos=%d'
          % (n_fig, n_leg, len(doc.paragraphs)))
    if n_fig != 6 or n_leg != 6:
        raise SystemExit('esperava 6 figuras e 6 legendas; nada alterado')
    for png in (CLASS_PNG, CLUS_PNG):
        if not os.path.exists(png):
            raise SystemExit('figura em falta: ' + png)

    renumerar(doc)
    mod_img = modelo_imagem(doc)
    mod_leg = legenda_por_numero(doc, 4)
    inserir_apos(doc, por_marca(doc, ANCLASS), 5, CLASS_PNG, LEG_CLASS,
                 [PAR_A1, PAR_A2], mod_img, mod_leg)
    inserir_apos(doc, por_marca(doc, ANCLUS), 7, CLUS_PNG, LEG_CLUS,
                 [PAR_B1, PAR_B2], mod_img, mod_leg)
    acrescentar_nota(doc)
    doc.save(DOCX)

    v = Document(DOCX)
    nums = [numero_legenda(p) for p in legendas(v)]
    refs = sorted({int(m.group(1)) for p in v.paragraphs
                   for m in RX_REF.finditer(p.text)})
    print('guardado: figuras=%d legendas=%d paragrafos=%d'
          % (len(v.inline_shapes), len(legendas(v)), len(v.paragraphs)))
    print('numeracao:', nums, '| referencias:', refs)
    if nums != list(range(1, 9)) or refs != list(range(1, 9)):
        raise SystemExit('VERIFICAR numeracao/referencias')


def legenda_por_numero(doc, numero):
    for par in legendas(doc):
        if numero_legenda(par) == numero:
            return par
    raise RuntimeError('legenda da Figura %d nao encontrada' % numero)


if __name__ == '__main__':
    main()



