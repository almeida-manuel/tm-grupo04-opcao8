"""Testes do tabelas_teste.py com previsões inventadas (sem corpus nem rede).

Verifica que o script recusa trabalhar sem previsões, que os números das tabelas são os do
classificacao.py (mesmas funções, mesma semente) e que a obra mal atribuída fica marcada.
"""
import pandas as pd
import pytest

import classificacao as cl
import tabelas_teste as tt


def previsoes_inventadas() -> pd.DataFrame:
    """Uma obra por autor do corpus.yaml, 10 excertos cada; a obra do primeiro autor falha quase toda."""
    autores = tt.autores_do_corpus()["chave"].tolist()
    linhas = []
    for n, k in enumerate(autores):
        for i in range(10):
            previsto = k if (n > 0 or i < 2) else autores[1]
            linhas.append({"excerpt_id": f"{n}-{i:04d}", "obra": f"Obra {n}", "autor": k, "previsto": previsto,
                           "previsto SVM linear (embeddings, 0.01)": k,
                           "previsto SVM linear (palavras funcionais, 1)": autores[(n + 1) % len(autores)]})
    return pd.DataFrame(linhas)


@pytest.fixture
def monta(tmp_path, monkeypatch):
    prev = previsoes_inventadas()
    prev.to_csv(tmp_path / "previsoes_teste.csv", index=False)
    autores = tt.autores_do_corpus()
    pd.DataFrame({"autor": autores["nome"], "excertos_dev": range(len(autores))}).to_csv(
        tmp_path / "tabela_autores.csv", index=False)
    monkeypatch.setattr(tt, "SAIDA", tmp_path)
    monkeypatch.setattr(tt, "PREVISOES", tmp_path / "previsoes_teste.csv")
    monkeypatch.setattr(tt, "AUTORES_CSV", tmp_path / "tabela_autores.csv")
    monkeypatch.setattr(tt, "FIGURAS", tmp_path / "figuras")
    return tmp_path, prev, autores


def test_recusa_sem_previsoes(tmp_path, monkeypatch):
    monkeypatch.setattr(tt, "PREVISOES", tmp_path / "nao_existe.csv")
    with pytest.raises(SystemExit):
        tt.main()


def test_tabelas_e_figura(monta):
    pasta, prev, autores = monta
    tt.main()
    principal = (pasta / "tabela_teste.tex").read_text(encoding="utf-8")
    por_autor = (pasta / "tabela_teste_autores.tex").read_text(encoding="utf-8")
    assert (pasta / "figuras" / "matriz_confusao_teste.png").stat().st_size > 0
    # o F1-macro do principal é o do classificacao.py, com vírgula decimal
    f1 = cl.metricas(prev["autor"], prev["previsto"], sorted(prev["autor"].unique()))["F1-macro"]
    assert tt.v(f1) in principal
    assert f"{len(autores) - 1} de {len(autores)}" in principal  # só a obra do primeiro autor falha
    # a baseline prevê o autor com mais excertos de desenvolvimento (aqui, o último da lista)
    assert "Baseline" in principal and principal.count(r"\\") == 1 + 4  # cabeçalho + 4 linhas
    assert por_autor.count(r"$^{\dagger}$") == 1  # só a obra falhada nos caracteres; o BERTimbau acerta todas
    assert por_autor.count(r"\emph{Obra") == len(autores)
