import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import extracao as ex  # noqa: E402


def test_palavras_dos_nomes_anotados():
    assert ex.palavras("João da Ega, Lisboa") == {"João", "Ega", "Lisboa"}
    assert ex.palavras("-") == set() and ex.palavras(float("nan")) == set()


def test_precisao_revocacao_e_f1():
    ouro = [{"Jorge", "Lisboa"}, {"Luiza"}]
    sistema = [{"Jorge", "Deus"}, {"Luiza"}]
    p, r, f, certos, n_s, n_o = ex.prf(ouro, sistema)
    assert (certos, n_s, n_o) == (2, 3, 3)
    assert round(p, 3) == round(r, 3) == round(f, 3) == 0.667


def test_regra_do_corpus_usa_a_lista_de_nomes():
    textos = pd.Series(["Disse o Jorge a Deus que ia a Lisboa.", "Nada aqui."])
    assert ex.regra_do_corpus(textos, {"Jorge", "Lisboa"}) == [{"Jorge", "Lisboa"}, set()]


def test_concordancia_separa_os_pares_com_pre_anotacao():
    # e1: anotado no ficheiro 1 e outra vez no 4 (pré-anotado); e2: no ficheiro 2 e outra vez no 1
    feita = pd.DataFrame({"excerto": ["e1", "e2"], "ficheiro": ["anotacao_1.csv", "anotacao_2.csv"],
                          "pessoas": ["Jorge, Luiza", "Amaro"], "locais": ["Lisboa", "-"], "anotado": True})
    dupla = pd.DataFrame({"excerto": ["e1", "e2"], "ficheiro": ["anotacao_4.csv", "anotacao_1.csv"],
                          "pessoas": ["Jorge", "Amaro"], "locais": ["Lisboa", "-"], "anotado": True})
    linhas = ex.concordancia(dupla, feita)
    assert len(linhas) == 4  # título, todos, só entre pessoas, pessoa e pré-anotação revista
    assert "todos (2 excertos; ficheiros 1-2, 1-4): nomes 0.857 (3/4/3)" in linhas[1]
    assert "só entre pessoas (1 excerto; ficheiros 1-2): nomes 1.000 (1/1/1)" in linhas[2]
    assert "pessoa e pré-anotação revista (1 excerto; ficheiros 1-4): nomes 0.800 (2/3/2)" in linhas[3]
    assert ex.concordancia(dupla.assign(anotado=False), feita) == []


def test_amostra_tem_5_por_autor_e_100_ao_todo():
    dev = pd.DataFrame({"author_key": [a for a in "abcdefghijklmnopqrs" for _ in range(10)], "x": range(190)})
    a = ex.amostra(dev, semente=1)
    assert len(a) == 100 and a.index.is_unique and (a.author_key.value_counts() >= 5).all()
