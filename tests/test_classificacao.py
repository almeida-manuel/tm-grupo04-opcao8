"""Testes da classificação com texto sintético (não descarregam os dados do NLTK nem leem o corpus)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import classificacao as cl  # noqa: E402


def test_nomes_trocados_pelo_marcador_tambem_no_inicio_e_depois_de_d():
    textos = ["Disse a Jorge que sim. Jorge riu.",
              "Foi com D. Luiza e o Jorge à Casa.",
              "Viu a Luiza na Casa e chamou a Luiza.",
              "Uma casa, outra casa."]
    nomes = cl.lista_nomes(textos)
    assert nomes == {"Jorge", "Luiza"}  # «Casa» também aparece em minúscula; «D» tem uma letra
    assert cl.tirar_nomes("Jorge viu D. Luiza.", nomes) == "ZZZ viu D. ZZZ."


def test_versoes_do_texto():
    df = pd.DataFrame({"text": ["Disse a Jorge: elle é só d'elle. Jorge riu."] * 2,
                       "text_norm": ["Disse a Jorge: ele é só dele. Jorge riu."] * 2})
    assert cl.versao_texto(df, "original")[0] == df["text"][0]
    assert cl.versao_texto(df, "sem nomes")[0] == "Disse a ZZZ: elle é só d'elle. ZZZ riu."
    assert cl.versao_texto(df, "normalizada sem nomes")[0] == "Disse a ZZZ: ele é só dele. ZZZ riu."
    assert cl.versao_texto(df, "normalizada sem nomes nem acentos")[0] == "Disse a ZZZ: ele e so dele. ZZZ riu."
    assert cl.VERSAO_PRINCIPAL in cl.VERSOES


def test_intervalo_por_obra_reamostra_as_obras_de_cada_autor():
    df = pd.DataFrame({"author_key": ["a"] * 4 + ["b"] * 4, "work_id": [1, 1, 2, 2, 3, 3, 4, 4]})
    assert list(cl.intervalo_por_obra(df, df["author_key"].to_numpy(), repeticoes=50)) == [1.0, 1.0]
    # a obra 2 do autor «a» é toda atribuída a «b»: conforme as obras sorteadas, o F1 vai de mau a perfeito
    previstos = np.array(["a", "a", "b", "b", "b", "b", "b", "b"])
    baixo, alto = cl.intervalo_por_obra(df, previstos, repeticoes=200)
    assert baixo < alto == 1.0


def test_intervalos_do_teste_para_cada_metrica():
    verdadeiros = np.array(["a", "b"] * 20)
    limites = cl.intervalos_bootstrap(verdadeiros, verdadeiros, ["a", "b"], repeticoes=20)
    assert list(limites.index) == ["exatidão", "F1-macro", "a", "b"]
    assert (limites.to_numpy() == 1.0).all()


def test_palavras_funcionais_so_contam_a_lista(monkeypatch):
    monkeypatch.setattr(cl, "palavras_funcionais", lambda: ("a", "de", "o"))
    X = cl.tfidf_funcionais().fit_transform(["O rio de Lisboa", "a casa de pedra"])
    assert X.shape == (2, 3)


def test_pedacos_de_tamanho_igual_com_no_maximo_200_palavras():
    texto = " ".join(["palavra"] * 401)
    assert [len(p.split()) for p in cl.embeddings.pedacos(texto)] == [134, 134, 133]
    assert cl.embeddings.pedacos("") == [""]


def test_embeddings_sem_aprender_nada_e_com_escala_do_treino(monkeypatch):
    vetores = {"a": [1.0, 10.0], "b": [3.0, 30.0], "c": [5.0, 50.0]}
    monkeypatch.setattr(cl.embeddings, "vetores", lambda textos: np.array([vetores[t] for t in textos]))
    rep = cl.vetores_embeddings().fit(["a", "b"])  # média (2, 20) e desvio (1, 10), só do treino
    assert rep.transform(["c"]).tolist() == [[3.0, 3.0]]


def test_teste_so_corre_depois_de_aprovado(monkeypatch):
    monkeypatch.setattr(cl, "TESTE_APROVADO", False)
    with pytest.raises(SystemExit):
        cl.avaliacao_final(pd.DataFrame())
