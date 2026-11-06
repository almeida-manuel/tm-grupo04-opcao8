import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import caracterizacao as car  # noqa: E402


def test_cobertura_e_hapax():
    cnt = Counter({"de": 6, "a": 3, "luar": 1})
    assert car.cobertura(cnt, 1) == 60
    assert car.cobertura(cnt, 3) == 100
    assert car.hapax(cnt) == 1


def test_contar_usa_os_tokens_do_corpus():
    assert car.contar(["D'elle e d'ella.", "E elle"]) == Counter({"d": 2, "e": 2, "elle": 2, "ella": 1})


def test_distribuicao_por_autor_e_conjunto():
    df = pd.DataFrame({
        "excerpt_id": ["1-0", "1-1", "2-0", "3-0"], "author": ["Eça", "Eça", "Eça", "Camilo"],
        "work_id": [1, 1, 2, 3], "split": ["desenvolvimento", "desenvolvimento", "teste", "desenvolvimento"],
        "n_words": [400, 410, 420, 300],
    })
    d = car.distribuicao(df).set_index(["autor", "conjunto"])
    assert d.loc[("Eça", "desenvolvimento"), "excertos"] == 2
    assert d.loc[("Eça", "desenvolvimento"), "pct_excertos"] == 66.7
    assert d.loc[("Eça", "teste"), "pct_excertos"] == 100
    assert list(car.distribuicao(df).conjunto) == ["desenvolvimento", "desenvolvimento", "teste"]


def test_tabela_obras_usa_o_yaml_e_marca_o_teste():
    cfg = {"authors": [{"name": "Eça", "works": [
        {"id": 1, "title": "Os Maias", "kind": "novel", "test": True, "published": 1888, "edition_year": 1888},
        {"id": 2, "title": "Lendas", "kind": "collection", "published": 1851, "edition_year": None}]}]}
    df = pd.DataFrame({"work_id": [1, 1, 2], "n_words": [400, 410, 420],
                       "text": ["elle disse", "a sciencia", "o rei"], "text_norm": ["ele disse", "a ciencia", "o rei"]})
    t = car.tabela_obras(df, cfg)
    assert list(t.excertos) == [2, 1] and list(t.tipo) == ["romance", "contos"]
    assert t.loc[0, "antigas_por_mil"] > 0 and t.loc[0, "antigas_por_mil_norm"] == 0
    tex = car.latex_obras(t)
    assert r"Os Maias$^\dagger$" in tex and "Lendas &" in tex  # só a obra de teste leva †
    assert "& s.d. &" in tex and "Total (2 obras) & & & & 3 &" in tex


def test_pt_usa_virgula_decimal():
    assert car.pt(-1.024, 2) == "-1,02"
