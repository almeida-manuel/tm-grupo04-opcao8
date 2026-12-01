import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import corpus as c  # noqa: E402

SAMPLE = """The Project Gutenberg eBook of Exemplo

This eBook is for the use of anyone anywhere.

*** START OF THE PROJECT GUTENBERG EBOOK EXEMPLO ***

EXEMPLO

CAPITULO I

Era uma vez um physico mysterioso, que vivia n'um monte e passava os
dias a olhar d'uma janella. [Illustration: capa do livro]

* * *

12

— Onde está a Thereza? — perguntou elle.

Parte do dinheiro foi gasto em Villa Real.

*** END OF THE PROJECT GUTENBERG EBOOK EXEMPLO ***

Licença do Projecto Gutenberg: texto que não pode ir para o corpus.
"""


def test_strip_gutenberg_remove_cabecalho_e_licenca():
    t = c.strip_gutenberg(SAMPLE)
    assert "Project Gutenberg" not in t and "Licença" not in t
    assert "Era uma vez" in t


def test_strip_gutenberg_remove_rodape_antigo():
    # Formato antigo: esta linha vem antes do marcador *** END e traz o nome do autor.
    antigo = SAMPLE.replace("*** END OF", "End of Project Gutenberg's Exemplo, by Autor\n\n*** END OF")
    t = c.strip_gutenberg(antigo)
    assert "by Autor" not in t and "Parte do dinheiro" in t


def test_paragrafos_removem_ruido_e_juntam_linhas():
    ps = c.to_paragraphs(c.strip_gutenberg(SAMPLE))
    junto = " ".join(ps)
    assert "CAPITULO" not in junto and "EXEMPLO" not in junto
    assert "Illustration" not in junto and "* * *" not in junto
    assert not any(p.strip() == "12" for p in ps)
    assert "passava os dias" in junto  # linha quebrada reunida
    assert "Parte do dinheiro foi gasto" in junto  # frase que começa por "Parte" não é título


def test_is_heading():
    assert c.is_heading("CAPITULO I")
    assert c.is_heading("XII.")
    assert not c.is_heading("— Sim, respondeu ela.")
    assert not c.is_heading("Parte do dinheiro foi gasto em Villa Real.")


def test_normalizacao():
    n = c.normalize_orthography
    assert n("n'um monte") == "num monte"
    assert n("d'uma janella") == "duma janela"
    assert n("D'elle") == "Dele"
    assert n("d'amor") == "de amor"
    assert n("physico mysterioso") == "fisico misterioso"
    assert n("Thereza") == "Tereza"
    assert n("Villa Real") == "Vila Real"
    assert n("Cannaviaes") == "Canaviaes"
    assert n("PHILIPPE") == "FILIPE"
    assert n("accrescentou") == "acrescentou"
    assert n("Sciencia e scena") == "Ciencia e cena"
    assert n("consciencia") == "consciencia"  # o sc só muda no início da palavra
    assert n("acção passa") == "acção passa"  # fora do âmbito das regras: não se altera
    assert n("ação") == "ação"
    assert c.normalize_orthography("ação", strip_accents=True) == "acao"


def test_normalizacao_nao_toca_em_ss_rr():
    assert c.normalize_orthography("passar terra") == "passar terra"


def test_normalizacao_tipografica():
    t = c.normalize_typography
    assert t("o _cuco_ e o **arcebispo**") == "o cuco e o arcebispo"
    assert t("hom[oe]opathia") == "homoeopathia"
    assert t("—Sim, d’elle") == "--Sim, d'elle"
    assert t("«Olá» e “adeus”") == '"Olá" e "adeus"'


def test_segmentacao_tamanhos_e_sem_perda():
    paras = [" ".join(["palavra"] * 60) + "." for _ in range(50)]  # 3000 palavras
    ex = c.segment(paras, target=400, max_words=500, min_words=200)
    assert all(200 <= len(e.split()) <= 500 for e in ex)
    assert sum(len(e.split()) for e in ex) <= 3000
    assert sum(len(e.split()) for e in ex) >= 3000 - 200  # só se descarta o resto final curto


def test_segmentacao_paragrafo_gigante_parte_por_frases():
    giant = " ".join(["Isto é uma frase com algumas palavras para contar."] * 200)  # ~2000 palavras
    ex = c.segment([giant], 400, 500, 200)
    assert len(ex) >= 4 and all(len(e.split()) <= 500 for e in ex)


def test_cut_markers_incluem_a_primeira_e_a_ultima_frase():
    t = "capa\nEra uma vez um rei.\ntexto\nE viveram felizes.\nFIM\nerratas"
    assert c.cut_markers(t, r"Era\s+uma\s+vez", r"viveram\s+felizes\.") == "Era uma vez um rei.\ntexto\nE viveram felizes."


def test_cut_markers_recusa_marcador_repetido():
    with pytest.raises(ValueError, match="aparece 2 vezes"):
        c.cut_markers("Era uma vez. Era uma vez.", r"Era uma vez", None)


def test_zipf_slope_de_distribuicao_zipfiana():
    cnt = c.Counter({f"w{r}": int(10000 / r) for r in range(1, 2001)})
    assert -1.1 < c.zipf_slope(cnt) < -0.9


def test_cortado_a_meio():
    assert c.cortado_a_meio("Não queria dizer mal «da")
    assert c.cortado_a_meio("havia de vir,")
    assert not c.cortado_a_meio("Podia ter trazido a Alphonsine!")
    assert not c.cortado_a_meio("E foram tomar Xerez á _Taverna Ingleza_.")
    assert not c.cortado_a_meio("")


def test_quebras_duplicadas(tmp_path):
    f = tmp_path / "ebook.txt"
    f.write_bytes(b"linha um\r\r\nlinha dois\r\n")
    assert c.quebras_duplicadas(f) == 1


def test_descarga_mantem_os_paragrafos(tmp_path, monkeypatch):
    # Reproduz o erro de 2026-11-01: em Windows, um ebook com CRLF ficava com cada linha num parágrafo.
    class Resposta:
        status_code = 200
        content = SAMPLE.replace("\n", "\r\n").encode("utf-8")

    monkeypatch.setattr(c, "RAW", tmp_path)
    monkeypatch.setattr(c, "PAUSE", 0)
    monkeypatch.setattr(c.requests, "get", lambda *a, **k: Resposta())
    ps = c.clean_work(c.download(1).read_text(encoding="utf-8"), {})
    assert any("passava os dias" in p for p in ps)


def test_config_sem_ids_repetidos_e_um_teste_por_autor():
    cfg = c.load_config()
    ids = [w["id"] for _, w in c.iter_works(cfg)]
    assert len(ids) == len(set(ids))
    for a in cfg["authors"]:
        assert sum(bool(w.get("test")) for w in a["works"]) == 1, a["name"]


WS_HTML = """<div class="headertemplate"><span>O Livro por Autor</span></div>
<p>Primeiro par&#225;grafo,<sup class="reference"><a href="#n1">[1]</a></sup> com <i>it&#225;lico</i>.<br/>Linha seguinte.
</p><p><span class="pagenum ws-pagenum" id="7"></span>Segundo   par&#225;grafo.</p><p> </p>
<a href="/wiki/O_Livro/II">II</a> <a href="/wiki/O_Livro/I">I</a> <a href="/wiki/O_Livro/II">II</a>
<a href="/wiki/Autor:Autor">Autor</a> <a href="/wiki/O_Livro_Outro">outro</a> <a href="/wiki/O_Livro/I#cap">I</a>"""


def test_wikisource_paragrafos_sem_notas_nem_etiquetas():
    ps = c._ws_paragrafos(WS_HTML)
    assert ps == ["Primeiro parágrafo, com itálico. Linha seguinte.", "Segundo parágrafo."]


def test_wikisource_capitulos_pela_ordem_do_indice_sem_repetir():
    assert c._ws_subpaginas(WS_HTML, "O Livro") == ["O_Livro/II", "O_Livro/I"]


def test_wikisource_sem_cabecalho_do_gutenberg():
    texto = "Primeira linha\nde um parágrafo.\n\nSegundo parágrafo."
    assert c.clean_work(texto, {"wikisource": "O Livro"}) == ["Primeira linha de um parágrafo.", "Segundo parágrafo."]
    with pytest.raises(ValueError):  # sem o campo wikisource, procura o cabeçalho do Gutenberg
        c.clean_work(texto, {})


def test_tipografia_uniformiza_as_convencoes_das_duas_fontes():
    ws = "-- Que pra\u00adzer ! disse ela . . . Despediram–se – Adeus …"
    gut = "--Que prazer! disse ela... Despediram-se--Adeus ..."
    assert c.normalize_typography(ws) == c.normalize_typography(gut) == gut
    # travessões do Wikisource com um só hífen ou com espaços passam à forma do Gutenberg (colados às palavras)
    ws2 = "- Temos o homem - disse o reitor; - e tu? -- Vamos -- dizia ela --Adeus. Um homem bem-disposto."
    gut2 = "--Temos o homem--disse o reitor;--e tu?--Vamos--dizia ela--Adeus. Um homem bem-disposto."
    assert c.normalize_typography(ws2) == c.normalize_typography(gut2) == gut2
    assert c.normalize_typography("Calou-se --") == "Calou-se --"  # fala interrompida no fim do parágrafo fica
    assert c.normalize_typography("S. exc.^a e as snr.^{as} e S. S.ᵃ e o N.ᵒ 1") == "S. exc.a e as snr.as e S. S.a e o N.o 1"
    assert c.normalize_typography("a Mᵐᵉ e as D.ᵃˢ") == "a Mme e as D.as"
    assert c.normalize_typography("a <<criada>> <span id=\"chapI\">e o {{d|Livro}} =nome= hom[~e]") == \
        'a "criada" e o Livro nome home'
    assert not c.TYPO_MARKS.search(c.normalize_typography(ws + " " + gut))


def test_wikisource_sem_o_aviso_de_direitos():
    texto = ("Primeiro parágrafo do romance.\n\nTodas as obras escritas por autores brasileiros falecidos até 31 de "
             "dezembro de 1935 se encontram em domínio público.\n\nSegundo parágrafo.")
    assert c.clean_work(texto, {"wikisource": "O Livro"}) == ["Primeiro parágrafo do romance.", "Segundo parágrafo."]


def test_normalizacao_do_pronome_depois_do_verbo():
    antigo = "Queria vel-a e dizel-o; Deixal-as! partil-o, vêl-o, pôl-o, fel-o, eil-o. El-rei não muda."
    assert c.normalize_orthography(antigo) == \
        "Queria vê-la e dizê-lo; Deixá-las! parti-lo, vê-lo, pô-lo, fê-lo, ei-lo. El-rei não muda."
    assert c.normalize_orthography("vê-la e dizê-lo") == "vê-la e dizê-lo"  # a grafia moderna fica igual
