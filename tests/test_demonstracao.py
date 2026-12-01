import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import demonstracao as dm  # noqa: E402

FRASE = "O homem falou com a mulher na sala e disse que voltava amanhã cedo para a casa velha."  # 18 palavras


def test_documento_do_gutenberg_fica_sem_cabecalho_creditos_nem_licenca():
    corpo = "\n\n".join([FRASE] * 60)  # 1080 palavras
    texto = ("Cabeçalho do livro\n*** START OF THE PROJECT GUTENBERG EBOOK TESTE ***\n\nProduced by Alguém\n\n"
             f"{corpo}\n\n*** END OF THE PROJECT GUTENBERG EBOOK TESTE ***\nLicença do Gutenberg")
    partes = dm.excertos(texto)
    assert len(partes) >= 2
    juntas = " ".join(partes)
    assert "Cabeçalho" not in juntas and "Produced" not in juntas and "Licença" not in juntas
    assert all(200 <= len(p.split()) <= 500 for p in partes)


def test_documento_curto_fica_inteiro_e_muito_curto_nao_da_excertos():
    assert len(dm.excertos("\n\n".join([FRASE] * 5))) == 1  # 90 palavras: um só excerto, mais curto do que os do corpus
    assert dm.excertos("\n\n".join([FRASE] * 2)) == []     # 36 palavras: menos do que PALAVRAS_MINIMO


def test_versao_do_documento_troca_nomes_e_tira_acentos():
    textos, trocados = dm.versao_do_documento(["Disse o Jorge à Luísa: o Jorge vem. E Lisboa?"], {"Lisboa"},
                                              "normalizada sem nomes nem acentos")
    # Jorge: 2 vezes com maiúscula a meio da frase (regra da classificação); Lisboa: na lista do desenvolvimento;
    # Luísa: só 1 vez, por isso fica (sem acento)
    assert textos == ["Disse o ZZZ a Luisa: o ZZZ vem. E ZZZ?"]
    assert trocados == Counter({"Jorge": 2, "Lisboa": 1})


def test_recusa_obras_de_teste_antes_do_teste_final(monkeypatch):
    monkeypatch.setattr(dm.cl, "TESTE_APROVADO", False)
    obra = min(dm.obras_de_teste())  # recusa antes de descarregar ou ler o texto: o teste não usa a rede
    with pytest.raises(SystemExit, match="obra de teste"):
        dm.main(["--gutenberg", str(obra)])


def test_avisa_quando_o_documento_esta_no_desenvolvimento():
    palavras = [f"palavra{i}" for i in range(40)]
    dev = pd.DataFrame({"text_norm": ["antes " + " ".join(palavras) + " depois", "outra coisa"],
                        "work_title": ["Obra Vista", "Outra Obra"]})
    assert dm.ja_vistos([" ".join(palavras)], dev) == ["Obra Vista"]
    assert dm.ja_vistos([" ".join(reversed(palavras))], dev) == []
