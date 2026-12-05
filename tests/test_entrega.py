"""Testes do entrega.py num repositório git de brincar (sem rede).

Verificam o que o enunciado pede ao ficheiro da entrega: leva o PDF e o código que está no git, não leva
os dados (data/ está no .gitignore), e só se monta a partir de um commit, sem alterações por gravar.
"""
import subprocess
import zipfile

import pytest

import entrega as en


@pytest.fixture
def repo(tmp_path):
    """Um repositório com um script, um .gitignore que deixa data/ de fora e um commit."""
    pasta = tmp_path / "repo"
    pasta.mkdir()
    (pasta / "script.py").write_text("print('ola')\n", encoding="utf-8")
    (pasta / ".gitignore").write_text("data/\nartigo.pdf\n", encoding="utf-8")
    (pasta / "data").mkdir()
    (pasta / "data" / "excerpts.jsonl").write_text("{}\n", encoding="utf-8")
    (pasta / "artigo.pdf").write_bytes(b"%PDF-1.4 de brincar")
    subprocess.run(["git", "init", "-q"], cwd=pasta, check=True)
    subprocess.run(["git", "add", "."], cwd=pasta, check=True)
    subprocess.run(["git", "-c", "user.name=Teste", "-c", "user.email=teste@exemplo.pt", "commit", "-q", "-m", "x"],
                   cwd=pasta, check=True)
    return pasta


def test_zip_leva_pdf_e_git_sem_dados(repo, tmp_path):
    destino = tmp_path / "saida" / f"{en.NOME}.zip"
    avisos = en.criar_zip(repo / "artigo.pdf", destino, pasta=repo)
    nomes = zipfile.ZipFile(destino).namelist()
    assert f"{en.NOME}/{en.NOME}.pdf" in nomes
    assert f"{en.NOME}/ENTREGA.txt" in nomes
    assert f"{en.NOME}/script.py" in nomes and f"{en.NOME}/.gitignore" in nomes
    assert not any("data/" in n for n in nomes)                 # os dados não vão
    assert avisos == []


def test_recusa_com_alteracoes_por_gravar(repo, tmp_path):
    (repo / "script.py").write_text("print('mudou')\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="alterações por gravar"):
        en.criar_zip(repo / "artigo.pdf", tmp_path / "x.zip", pasta=repo)


def test_recusa_sem_pdf(repo, tmp_path):
    with pytest.raises(SystemExit, match="Falta o PDF"):
        en.criar_zip(repo / "nao_existe.pdf", tmp_path / "x.zip", pasta=repo)
