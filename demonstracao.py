#!/usr/bin/env python3
"""Opção 8 (atribuição de autoria) — demonstração: atribuir um documento novo a um dos 19 autores do corpus.

Uso (na pasta do repositório, com o data/processed/excerpts.jsonl):
    python demonstracao.py texto.txt              # com o modelo principal (o 1.º de MODELOS_TESTE)
    python demonstracao.py texto.txt --modelo 3   # com outro modelo da lista (3 = palavras funcionais)
    python demonstracao.py --gutenberg 29740      # descarrega o livro 29740 do Gutenberg e atribui-o

O documento tem de estar num ficheiro de texto (.txt). Um livro do Gutenberg serve como vem (o cabeçalho e a
licença saem). Um .docx ou .pdf tem de ser guardado antes como texto; notas do editor ou do transcritor no
início convém apagá-las. Com o número de uma obra de teste, o programa recusa correr até o teste final.

O documento passa pelo mesmo caminho que as obras do corpus:
  1. limpeza (corpus.py): cabeçalho do Gutenberg, se houver; notas, números de página e títulos; tipografia;
  2. corte em excertos de cerca de 400 palavras (corpus.segment, com os valores do corpus.yaml);
  3. a versão do texto da classificação (VERSAO_PRINCIPAL): ortografia normalizada, nomes trocados por ZZZ e
     sem acentos. Os nomes vêm da regra da classificação (lista_nomes) aplicada ao documento, juntos com os do
     desenvolvimento: num texto curto, um nome que aparece uma só vez escapava à regra;
  4. cada excerto é atribuído a um autor e o documento fica com o autor que tem mais excertos (votação, como
     nas obras de teste).

O modelo é treinado só com os excertos de desenvolvimento (o mesmo que se avalia no teste). Fica guardado em
data/processed/ para a demonstração seguinte ser rápida, e treina-se de novo se mudar o modelo, a versão do
texto ou o corpus. Com o modelo de embeddings, os vetores do documento são calculados pelo BERTimbau (na CPU,
cerca de 1 s por excerto) e ficam guardados no bertimbau.npz, como os do corpus.

Limites, a dizer na apresentação: o modelo escolhe sempre um dos 19 autores, mesmo que o texto seja de outro;
uma votação dividida é sinal de dúvida. Se o documento estiver no desenvolvimento, o programa avisa (o modelo
já o viu). Antes do teste final, não usar com textos das obras de teste.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

import classificacao as cl
import corpus as c
from preprocessamento import sem_acentos

GUARDADO = c.OUT / "modelo_demonstracao_{}.joblib"  # um ficheiro por modelo da lista MODELOS_TESTE
# Créditos e notas de quem transcreveu, no início dos livros do Gutenberg (no corpus saem com os marcadores)
CREDITOS = re.compile(r"^(?:Produced by|This (?:e-?book|file) was produced|E-?text prepared by|Notas? d[ea] transcri"
                      r"|Transcriber'?s? notes?)", re.I)
PALAVRAS_MINIMO = 50  # abaixo disto não há estilo que se meça
MOSTRAR = 30  # excertos listados um a um


# --------------------------------------------------------------------------- o documento
def excertos(texto: str) -> list[str]:
    """Limpa o documento e corta-o em excertos como os do corpus (texto original, como a coluna `text`).

    Um documento mais curto do que um excerto do corpus (menos de 200 palavras) fica inteiro, se tiver pelo menos
    PALAVRAS_MINIMO palavras; senão não há excertos.
    """
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    if c.START.search(texto):
        texto = c.strip_gutenberg(texto)
    paragrafos = [p for p in (c.normalize_typography(p) for p in c.to_paragraphs(texto)) if p and not CREDITOS.match(p)]
    s = c.load_config()["settings"]
    partes = c.segment(paragrafos, s["excerpt_words"], s["max_words"], s["min_words"])
    if not partes and len(" ".join(paragrafos).split()) >= PALAVRAS_MINIMO:
        partes = [" ".join(paragrafos)]
    return partes


def versao_do_documento(partes: list[str], nomes_dev: set[str], versao: str) -> tuple[list[str], Counter]:
    """O texto de cada excerto na versão da classificação (ver classificacao.VERSOES) e os nomes trocados por ZZZ."""
    coluna, sem_nomes, tirar_acentos = cl.VERSOES[versao]
    textos = [c.normalize_orthography(t) for t in partes] if coluna == "text_norm" else list(partes)
    trocados: Counter = Counter()
    if sem_nomes:
        nomes = nomes_dev | cl.lista_nomes(textos)
        trocados = Counter(p for t in textos for p in cl.MAIUSCULA.findall(t) if p in nomes)
        textos = [cl.tirar_nomes(t, nomes) for t in textos]
    if tirar_acentos:
        textos = [sem_acentos(t) for t in textos]
    return textos, trocados


def ja_vistos(partes_norm: list[str], dev: pd.DataFrame, amostras: int = 5) -> list[str]:
    """Obras de desenvolvimento que contêm pedaços do documento (12 palavras seguidas iguais, em até 5 excertos)."""
    obras: set[str] = set()
    for t in partes_norm[:: max(1, len(partes_norm) // amostras)][:amostras]:
        palavras = t.split()
        meio = len(palavras) // 2
        pedaco = " ".join(palavras[meio:meio + 12])
        if len(pedaco.split()) == 12:
            obras.update(dev.loc[dev["text_norm"].str.contains(pedaco, regex=False), "work_title"])
    return sorted(obras)


# --------------------------------------------------------------------------- o modelo
def modelo_treinado(n: int, dev: pd.DataFrame) -> dict:
    """O n.º modelo de MODELOS_TESTE treinado com o desenvolvimento (lido do disco se já estiver treinado)."""
    representacao, nome, valor = cl.MODELOS_TESTE[n - 1]
    versao = cl.VERSAO_PRINCIPAL
    espec = (representacao, nome, valor, versao, cl.EXCERTOS.stat().st_size)
    ficheiro = Path(str(GUARDADO).format(n))
    if ficheiro.exists():
        guardado = joblib.load(ficheiro)
        if guardado["espec"] == espec:
            return guardado
    print(f"A treinar {nome} ({representacao}, {valor}) com os {len(dev)} excertos de desenvolvimento "
          "(só da primeira vez)...", flush=True)
    inicio = time.perf_counter()
    mod = cl.modelo(representacao, nome, valor).fit(cl.versao_texto(dev, versao), dev["author_key"])
    guardado = {"espec": espec, "modelo": mod, "nomes": cl.lista_nomes(dev[cl.VERSOES[versao][0]]),
                "treino_s": time.perf_counter() - inicio, "excertos": len(dev), "obras": dev["work_id"].nunique()}
    joblib.dump(guardado, ficheiro)
    return guardado


def pontuacoes(mod, textos: list[str]) -> pd.DataFrame:
    """A pontuação de cada autor em cada excerto: quanto maior, mais parecido com esse autor.

    SVM e regressão logística: a função de decisão; Naive Bayes: o logaritmo da probabilidade. O autor previsto
    é o de maior pontuação (é o que faz o predict).
    """
    clf = mod[-1]
    p = mod.decision_function(textos) if hasattr(clf, "decision_function") else mod.predict_log_proba(textos)
    return pd.DataFrame(p, columns=clf.classes_)


def o_que_pesou(mod, textos: list[str], autor: str, n: int = 12) -> list[str]:
    """Os atributos que mais puxaram o documento para `autor`: o valor no documento vezes o peso nesse autor
    (os pesos do passo 6). Nos n-gramas de caracteres, «_» marca o espaço no início ou no fim de uma palavra."""
    soma = np.asarray(mod[0].transform(textos).sum(axis=0)).ravel()
    pesos = cl.pesos_por_autor(mod).loc[autor]
    contributo = pd.Series(soma * pesos.to_numpy(), index=pesos.index)
    topo = contributo[contributo > 0].nlargest(n)
    return [f.replace(" ", "_") for f in topo.index]


# --------------------------------------------------------------------------- a demonstração
def demonstrar(caminho: Path, n_modelo: int = 1) -> int:
    inicio = time.perf_counter()
    partes = excertos(c._decode(caminho.read_bytes()))
    if not partes:
        sys.exit(f"O documento tem menos de {PALAVRAS_MINIMO} palavras de texto: não há estilo que se meça.")

    dev = cl.desenvolvimento(cl.carregar())
    autores = dict(zip(dev["author_key"], dev["author"]))
    paises = cl.paises()
    g = modelo_treinado(n_modelo, dev)
    mod = g["modelo"]
    representacao, nome, valor, versao, _ = g["espec"]
    textos, trocados = versao_do_documento(partes, g["nomes"], versao)
    vistos = ja_vistos([c.normalize_orthography(t) for t in partes], dev)
    preparacao = time.perf_counter() - inicio

    inicio = time.perf_counter()
    pont = pontuacoes(mod, textos)
    ordem = np.argsort(-pont.to_numpy(), axis=1)
    previstos = pont.columns[ordem[:, 0]]
    segundos = pont.columns[ordem[:, 1]]
    previsao = time.perf_counter() - inicio

    votos = Counter(previstos)
    vencedor, n_votos = votos.most_common(1)[0]
    palavras = sum(len(p.split()) for p in partes)
    nome_autor = lambda k: f"{autores[k]} ({paises.get(k, '?')})"  # noqa: E731

    linhas = [
        f"Documento: {caminho.name}: {palavras:,} palavras depois da limpeza".replace(",", " ")
        + f", {len(partes)} excerto(s).",
        f"Modelo: {nome} ({representacao}, {valor}), treinado com {g['excertos']} excertos de {g['obras']} obras "
        f"de desenvolvimento. Texto: {versao}.",
        "",
        "Nomes trocados por ZZZ: " + (", ".join(f"{p} {k}" for p, k in trocados.most_common(15)) or "nenhum"),
        "",
        "Votação dos excertos:",
        *[f"  {nome_autor(k):<34} {v:>4}  ({v / len(partes):.0%})" for k, v in votos.most_common(5)],
    ]
    if len(votos) > 5:
        linhas.append(f"  (mais {len(votos) - 5} autores com {sum(v for _, v in votos.most_common()[5:])} excertos)")
    linhas += ["", f"ATRIBUIÇÃO: {nome_autor(vencedor)}, com {n_votos} de {len(partes)} excertos "
                   f"({n_votos / len(partes):.0%})."]
    if representacao != "embeddings":  # as 768 dimensões de um embedding não têm um significado que se leia
        linhas += ["", f"O que mais pesou para {autores[vencedor]}: " + " · ".join(o_que_pesou(mod, textos, vencedor))]

    linhas += ["", "Excerto a excerto (autor previsto; entre parênteses, o segundo):"]
    for i, (parte, p, s) in enumerate(zip(partes, previstos, segundos), 1):
        if i > MOSTRAR:
            linhas.append(f"  ... e mais {len(partes) - MOSTRAR} excertos.")
            break
        inicio_txt = " ".join(parte.split()[:9])
        linhas.append(f"  {i:>3}  {p:<10} ({s:<10})  {inicio_txt}...")

    linhas += ["", "Avisos:",
               "  - O modelo escolhe sempre um dos 19 autores do corpus: se o texto for de outro autor, a resposta "
               "está necessariamente errada. Uma votação dividida é sinal de dúvida."]
    if len(partes) == 1 and palavras < 200:
        linhas.append(f"  - O documento tem só {palavras} palavras, menos do que um excerto do corpus (200 a 500): "
                      "a atribuição é menos segura.")
    if vistos:
        linhas.append("  - ATENÇÃO: partes deste texto estão no corpus de desenvolvimento (" + "; ".join(vistos) +
                      "). O modelo foi treinado com elas, por isso esta atribuição não mede nada.")
    linhas.append(f"  - Tempo: preparação {preparacao:.1f} s (inclui ler o corpus); previsão {previsao:.2f} s; "
                  f"treino {g['treino_s']:.0f} s (feito uma vez e guardado).")
    print("\n".join(linhas))
    return 0


def obras_de_teste() -> set[int]:
    """Os números das obras de teste (só do corpus.yaml; o texto delas não é lido)."""
    return {w["id"] for _, w in c.iter_works(c.load_config()) if w.get("test")}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Atribui um documento novo a um dos autores do corpus.")
    p.add_argument("ficheiro", nargs="?", type=Path, help="o documento, em texto (.txt)")
    p.add_argument("--gutenberg", type=int, help="em vez do ficheiro: o número de um livro do Gutenberg "
                                                  "(descarrega-o para data/raw/)")
    p.add_argument("--modelo", type=int, default=1, choices=range(1, len(cl.MODELOS_TESTE) + 1),
                   help="qual dos MODELOS_TESTE usar (1 = o principal)")
    a = p.parse_args(argv)
    if not a.gutenberg and not a.ficheiro:
        p.error("indicar o ficheiro do documento ou --gutenberg N")
    numero = a.gutenberg or (int(a.ficheiro.stem) if a.ficheiro.stem.isdigit() else None)
    if numero in obras_de_teste() and not cl.TESTE_APROVADO:  # antes de ler ou descarregar o texto
        sys.exit("É uma obra de teste: só pode ser usada depois do teste final (TESTE_APROVADO = True).")
    caminho = c.download(a.gutenberg) if a.gutenberg else a.ficheiro
    if not caminho.exists():
        sys.exit(f"Não encontro o ficheiro {caminho}.")
    return demonstrar(caminho, a.modelo)


if __name__ == "__main__":
    sys.exit(main())
