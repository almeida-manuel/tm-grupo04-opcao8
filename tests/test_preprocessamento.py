"""Testes do pré-processamento com texto sintético (não descarregam os dados do NLTK)."""
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import preprocessamento as pre  # noqa: E402


def test_tokenizacao_e_alternativa_com_apostrofo():
    frase = ["D'elle disse-lhe: elle."]
    assert pre.contar(frase) == Counter({"d": 1, "elle": 2, "disse": 1, "lhe": 1})
    assert pre.contar(frase, pre.COM_APOSTROFO) == Counter({"d'elle": 1, "disse": 1, "lhe": 1, "elle": 1})
    assert pre.contar(frase, minusculas=False)["D"] == 1


def test_origem_do_d():
    assert pre.origem_d("D. Maria d'elle, D'amor e d'aquella.") == {
        "total": 4, "elisao": 3, "abreviatura": 1, "outros": 0}


def test_sem_acentos_junta_palavras_diferentes():
    cnt = Counter({"e": 5, "é": 2, "esta": 1})
    assert pre.agrupar(cnt, pre.sem_acentos) == Counter({"e": 7, "esta": 1})
    assert pre.grupos(cnt, pre.sem_acentos, 5) == [["e", "é"]]


def test_stopwords_que_a_grafia_antiga_esconde():
    cnt = Counter({"elle": 3, "ele": 1, "de": 2, "luar": 4})
    sw = {"ele", "de"}
    assert pre.stopwords_antigas(cnt, sw) == Counter({"elle": 3})
    assert pre.pct_stopwords(cnt, sw) == 30


def test_formas_por_espacos():
    assert pre.formas_por_espacos(["Elle disse: elle, elle. D'elle"], "elle") == Counter(
        {"Elle": 1, "elle,": 1, "elle.": 1})


def test_tabela_vocabulario_muda_uma_coisa_de_cada_vez():
    dev = pd.DataFrame({"text": ["Elle e é d'elle."], "text_norm": ["Ele e é dele."]})
    t = pre.tabela_vocabulario(dev, sw={"e", "é"}, stem=lambda w: w[:2]).set_index(["versao", "passo"])
    ref = t.loc[("text", pre.REFERENCIA)]
    assert (ref.formas, ref.tokens, ref.var_formas_pct) == (4, 5, 0)  # elle, e, é, d
    assert t.loc[("text", "Palavras com maiúsculas")].formas == 5      # Elle e elle separados
    assert t.loc[("text", "Sem acentos")].formas == 3                  # e e é juntos
    assert t.loc[("text", "Sem stopwords")].tokens_pct == 60           # apaga e, é
    assert t.loc[("text_norm", pre.REFERENCIA)].formas == 4            # ele, e, é, dele
    latex = pre.latex_vocabulario(t.reset_index())
    assert r"\multicolumn{6}{l}{\textit{Variantes da referência}}" in latex
    assert r"\quad Sem acentos & 3 & $-$25,0 &" in latex
