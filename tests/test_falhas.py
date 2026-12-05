"""Testes do falhas.py com dados inventados.

Estes testes montam um mini-corpus em memória, com um autor português e um brasileiro, e verificam
as coisas que têm de estar certas antes de alguém usar o relatório:

  * a recusa enquanto o teste não estiver aprovado;
  * a regra de escolha das falhas (sorteio com a semente do projeto: sempre o mesmo, e não só da
    primeira obra);
  * as categorias país e comprimento;
  * que as categorias se medem em todos os excertos, certos e errados, para a linha de referência
    comparar alguma coisa (correção de 05-12-2026, depois do teste: antes, só nos errados).
"""
import pandas as pd
import pytest

import classificacao as cl
import falhas as fh


def dois_por_pais() -> tuple[str, str]:
    """Um author_key de Portugal e um do Brasil, do corpus.yaml (o falhas.py usa os dois)."""
    paises = fh.paises()
    pt = next(k for k, v in paises.items() if v == "PT")
    br = next(k for k, v in paises.items() if v == "BR")
    return pt, br


def mini_corpus(n_por_obra: int = 4) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Duas obras de desenvolvimento e duas de teste; na obra de teste do português, um erro."""
    pt, br = dois_por_pais()
    planos = [(1, pt, "desenvolvimento", "romance"), (2, pt, "teste", "romance"),
              (3, br, "desenvolvimento", "collection"), (4, br, "teste", "collection")]
    linhas = []
    for obra, autor, split, kind in planos:
        for i in range(n_por_obra):
            texto = f"Casa de sala de jantar, e uma outra sala com muita gente. {i}"
            linhas.append({"excerpt_id": f"{obra}-{i:04d}", "author_key": autor, "author": autor,
                           "work_id": obra, "work_title": f"Obra {obra}", "kind": kind,
                           "split": split, "n_words": 400 - obra, "text": texto, "text_norm": texto})
    todos = pd.DataFrame(linhas)
    previsoes = pd.DataFrame({"excerpt_id": todos[todos.split == "teste"].excerpt_id,
                              "obra": todos[todos.split == "teste"].work_title,
                              "autor": todos[todos.split == "teste"].author_key})
    errado = previsoes.excerpt_id.eq(f"2-{0:04d}")
    previsoes["previsto"] = previsoes["autor"].mask(errado, br)
    previsoes[f"previsto palavras funcionais (SVM linear, 1)"] = previsoes["previsto"]
    return todos, previsoes


@pytest.fixture
def monta(tmp_path, monkeypatch):
    """Aponta o falhas.py para o mini-corpus e faz de conta que o teste foi aprovado."""
    todos, previsoes = mini_corpus()
    caminho = tmp_path / "previsoes_teste.csv"
    previsoes.to_csv(caminho, index=False)
    monkeypatch.setattr(cl, "TESTE_APROVADO", True)
    monkeypatch.setattr(cl, "carregar", lambda *a, **k: todos)
    monkeypatch.setattr(fh, "PREVISOES", caminho)
    monkeypatch.setattr(fh, "SAIDA_TXT", tmp_path / "falhas_teste.txt")
    monkeypatch.setattr(fh, "SAIDA_CSV", tmp_path / "falhas_teste.csv")
    return todos, previsoes


def test_recusa_antes_do_teste_aprovado(monkeypatch, tmp_path):
    monkeypatch.setattr(cl, "TESTE_APROVADO", False)
    monkeypatch.setattr(fh, "PREVISOES", tmp_path / "previsoes_teste.csv")
    with pytest.raises(SystemExit, match="não foi aprovado"):
        fh.prepara()


def test_escolhe_todas_quando_ha_menos_de_30(monta):
    df, _ = fh.prepara()
    assert len(df) == 8                                          # só os excertos de teste
    falhas, certos = fh.escolhe(df)
    assert list(falhas.excerpt_id) == ["2-0000"]                  # o único errado
    assert len(certos) == 7 and not certos["errado"].any()       # os 7 certos, todos


def test_sorteio_repete_se_e_nao_fica_na_primeira_obra():
    """3 obras de 40 excertos, todos errados: a regra antiga (as 30 primeiras por excerpt_id) dava
    só excertos da obra 1; o sorteio tem de espalhar e dar sempre os mesmos 30."""
    ids = [f"{obra}-{i:04d}" for obra in (1, 2, 3) for i in range(40)]
    df = pd.DataFrame({"excerpt_id": ids, "work_id": [int(x.split("-")[0]) for x in ids], "errado": True})
    falhas, certos = fh.escolhe(df)
    assert len(falhas) == fh.N_FALHAS and falhas.excerpt_id.is_unique and certos.empty
    assert falhas.work_id.nunique() > 1                           # não só a primeira obra
    assert list(falhas.excerpt_id) == sorted(falhas.excerpt_id)   # mostradas por ordem de excerpt_id
    assert list(fh.escolhe(df)[0].excerpt_id) == list(falhas.excerpt_id)  # sempre o mesmo sorteio


def test_categoria_pais_e_comprimento(monta):
    df, _ = fh.prepara()
    falha = df[df["errado"]].iloc[0]
    assert falha["c_pais"]                                        # português previsto como brasileiro
    assert not falha["c_comprimento"]                             # 396 palavras, dentro das regras
    assert not df[~df["errado"]]["c_pais"].any()                  # num certo, o país é sempre o certo


def test_categorias_medidas_em_todos_os_excertos(monta):
    """Curto e errado conta, e curto e certo também: sem isso, a linha de referência dá sempre 0."""
    todos, _ = monta
    todos.loc[todos.excerpt_id == "2-0000", "n_words"] = 120      # curto e errado
    todos.loc[todos.excerpt_id == "2-0001", "n_words"] = 130      # curto e certo
    df, _ = fh.prepara()
    assert df[df.excerpt_id == "2-0000"]["c_comprimento"].iloc[0]
    assert df[df.excerpt_id == "2-0001"]["c_comprimento"].iloc[0]
    falhas, certos = fh.escolhe(df)
    assert certos["c_comprimento"].sum() == 1                    # o certo curto entra na referência


def test_relatorio_e_csv(monta):
    df, cortes = fh.prepara()
    falhas, certos = fh.escolhe(df)
    texto = fh.relatorio(df, falhas, certos, cortes, fh.modelos_extra(df))
    assert "Categorias fixadas a 01-12-2026 e regra de escolha a 05-12-2026" in texto
    assert f"sorteadas com a semente {cl.SEMENTE}" in texto
    assert "Errados pelo modelo principal: 1" in texto
    assert "também erra em 1 de 1" in texto                  # o modelo de comparação erra o mesmo
    assert "Correção de 05-12-2026, depois do teste" in texto
    linha_pais = next(l for l in texto.splitlines() if l.strip().startswith("pais "))
    assert linha_pais.split()[1:] == ["1", "(100", "%)", "0", "(0", "%)", "1", "(100", "%)", "0", "(0", "%)"]
    fh.SAIDA_TXT.write_text(texto, encoding="utf-8", newline="\n")
    falhas[["excerpt_id", "author_key", "previsto"] + fh.COLUNAS_CATEGORIA].to_csv(
        fh.SAIDA_CSV, index=False, lineterminator="\n")
    lido = pd.read_csv(fh.SAIDA_CSV, dtype={"excerpt_id": str})
    assert list(lido.excerpt_id) == ["2-0000"] and lido["c_pais"].iloc[0]
