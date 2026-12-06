"""Monta o ficheiro da entrega no Blackboard: TM-GRUPO04-OPCAO8.zip.

    python entrega.py caminho/para/artigo.pdf

O enunciado pede, num único ficheiro compactado, o artigo em PDF com os ficheiros-fonte LaTeX e o código,
sem os dados em bruto nem modelos grandes (o script que os obtém chega). Por isso o ZIP leva:
  * o PDF do artigo (compilado no Overleaf), à cabeça, como TM-GRUPO04-OPCAO8.pdf;
  * todos os ficheiros que estão no git no último commit (código, artigo/, reports/, anotacao/, testes),
    e só esses: data/ (corpus, vetores, modelos) fica de fora porque não está no git;
  * ENTREGA.txt, com o commit, a data e o endereço do repositório.

Recusa montar o ZIP se houver alterações por gravar no git: assim o ZIP é exatamente um commit,
o mesmo que está no repositório indicado no artigo.
"""
from __future__ import annotations

import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

NOME = "TM-GRUPO04-OPCAO8"
REPOSITORIO = "https://github.com/almeida-manuel/tm-grupo04-opcao8"
GRANDE = 5_000_000  # bytes: avisa se algum ficheiro do git passar disto


def git(*args: str, pasta: Path = Path(".")) -> str:
    return subprocess.run(["git", *args], cwd=pasta, capture_output=True, text=True, check=True).stdout


def criar_zip(pdf: Path, destino: Path, pasta: Path = Path(".")) -> list[str]:
    """Escreve o ZIP em `destino` e devolve a lista de avisos (vazia se estiver tudo bem)."""
    if not pdf.is_file() or pdf.suffix.lower() != ".pdf":
        sys.exit(f"Falta o PDF do artigo: {pdf}")
    if git("status", "--porcelain", pasta=pasta).strip():
        sys.exit("Há alterações por gravar no git (git status): fazer o commit primeiro.")
    commit = git("rev-parse", "--short", "HEAD", pasta=pasta).strip()
    ficheiros = git("ls-files", "-z", pasta=pasta).split("\0")
    ficheiros = [f for f in ficheiros if f]

    avisos = [f"{f}: {(pasta / f).stat().st_size / 1e6:.1f} MB" for f in ficheiros
              if (pasta / f).stat().st_size > GRANDE]
    if any(f.startswith("Projeto IIA/") for f in ficheiros):
        avisos.append("a pasta «Projeto IIA/» (rascunho com outro corpus) está no git e vai no ZIP")

    leia = (f"{NOME}: Grupo 04, Opção 8 (atribuição de autoria literária)\n"
            f"Artigo: {NOME}.pdf (fontes LaTeX em artigo/).\n"
            f"Código: o commit {commit} do repositório {REPOSITORIO}, montado a {date.today():%d-%m-%Y}.\n"
            "Os dados não vêm no ZIP: `python corpus.py all` obtém-nos (ver o README.md).\n"
            "Reproduzir a tabela principal: `pip install -r requirements.lock` e `python reproduzir.py`.\n")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(pdf, f"{NOME}/{NOME}.pdf")
        z.writestr(f"{NOME}/ENTREGA.txt", leia)
        for f in ficheiros:
            z.write(pasta / f, f"{NOME}/{f}")
    return avisos


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    destino = Path("..") / f"{NOME}.zip"  # fora do repositório, para não ir parar ao git
    avisos = criar_zip(Path(sys.argv[1]), destino)
    with zipfile.ZipFile(destino) as z:
        n, tamanho = len(z.namelist()), destino.stat().st_size / 1e6
    print(f"escrito {destino.resolve()}: {n} ficheiros, {tamanho:.1f} MB")
    for aviso in avisos:
        print(f"aviso: {aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
