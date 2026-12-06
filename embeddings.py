"""Opção 8 (atribuição de autoria) — embeddings: cada excerto passa a um vetor de 768 números.

É a representação alternativa ao TF-IDF pedida no enunciado. Usa o BERTimbau (Souza et al., 2020), um modelo
BERT pré-treinado em português, sem afinação nenhuma: o vetor de um texto é a média dos vetores das suas palavras
na última camada (mean pooling). Não se usa um modelo de frases treinado para paráfrases, porque esses são
ensinados a dar o mesmo vetor a textos com o mesmo sentido, ou seja, a ignorar a forma, que é o estilo.

O BERT só lê 512 pedaços de palavra de cada vez e um excerto tem até 500 palavras. Por isso cada excerto é
partido em pedaços de tamanho igual, com no máximo 200 palavras, e o vetor do excerto é a média dos pedaços.

Os vetores ficam guardados em data/processed/embeddings/ (fora do repositório, como o corpus), identificados pelo
próprio texto: calcular é lento, ler é imediato.

Uso:
    python embeddings.py         # calcula os vetores dos excertos de desenvolvimento (texto da versão principal da
                                 # classificação) e mede o tempo -> reports/embeddings.txt
    python embeddings.py todas   # calcula de uma vez tudo o que a classificação vai pedir: as 5 versões do texto
                                 # (classificacao.VERSOES) no desenvolvimento e no teste (com GPU, por exemplo no Colab)
    python embeddings.py minimo  # sem GPU: só as versões original e principal no desenvolvimento e a principal
                                 # no teste (cerca de 6 a 7 horas em CPU)
A classificação (passos 4, 5 e 7 e o teste) lê os vetores guardados e calcula os que faltarem.
Usa a GPU se houver (por exemplo no Colab): os vetores servem depois em qualquer computador, porque estão
identificados pelo texto. Na GPU podem diferir dos da CPU nas últimas casas decimais.
"""
import hashlib, math, sys, time
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path

import numpy as np

MODELO = "neuralmind/bert-base-portuguese-cased"  # BERTimbau base
PALAVRAS_POR_PEDACO = 200
GUARDADOS = Path("data/processed/embeddings/bertimbau.npz")


def pedacos(texto: str, maximo: int = PALAVRAS_POR_PEDACO) -> list[str]:
    """Parte o texto em pedaços de tamanho igual com no máximo `maximo` palavras (401 palavras -> 3 de 134)."""
    palavras = texto.split()
    if not palavras:
        return [""]
    n = math.ceil(len(palavras) / maximo)
    tamanho = math.ceil(len(palavras) / n)
    return [" ".join(palavras[i:i + tamanho]) for i in range(0, len(palavras), tamanho)]


def chave(texto: str) -> str:
    """Identifica o vetor guardado pelo próprio texto (outra versão do texto dá outro vetor)."""
    return hashlib.sha1(texto.encode("utf-8")).hexdigest()


@lru_cache(maxsize=None)
def dispositivo() -> str:
    """A GPU, se houver (no Colab: Runtime > Change runtime type > GPU); senão a CPU."""
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=None)
def modelo():
    """Carrega o BERTimbau uma só vez (na 1.ª vez descarrega-o, cerca de 450 MB). Média dos vetores das palavras."""
    from sentence_transformers import SentenceTransformer, models
    bert = models.Transformer(MODELO, max_seq_length=512)
    return SentenceTransformer(modules=[bert, models.Pooling(bert.get_embedding_dimension(), "mean")],
                               device=dispositivo())


@lru_cache(maxsize=None)
def guardados() -> dict[str, np.ndarray]:
    """Os vetores já calculados, lidos do disco uma só vez."""
    if not GUARDADOS.exists():
        return {}
    dados = np.load(GUARDADOS)
    return dict(zip(dados["chaves"], dados["vetores"]))


def calcular(textos: Sequence[str]) -> float:
    """Calcula e guarda os vetores dos textos; devolve os segundos que demorou."""
    lista = [(i, p) for i, t in enumerate(textos) for p in pedacos(t)]
    inicio = time.perf_counter()
    lote = 64 if dispositivo() == "cuda" else 16
    vetores = modelo().encode([p for _, p in lista], batch_size=lote, show_progress_bar=True, convert_to_numpy=True)
    segundos = time.perf_counter() - inicio
    dono = np.array([i for i, _ in lista])
    memoria = guardados()
    for i, t in enumerate(textos):
        memoria[chave(t)] = vetores[dono == i].mean(axis=0)
    GUARDADOS.parent.mkdir(parents=True, exist_ok=True)
    np.savez(GUARDADOS, chaves=np.array(list(memoria)), vetores=np.vstack(list(memoria.values())))
    return segundos


def vetores(textos: Sequence[str]) -> np.ndarray:
    """Um vetor por texto, pela ordem dada. Usa os guardados e calcula só os que faltam."""
    em_falta = [t for t in dict.fromkeys(textos) if chave(t) not in guardados()]
    if em_falta:
        calcular(em_falta)
    return np.vstack([guardados()[chave(t)] for t in textos])


MINIMO = ["original", "normalizada sem nomes nem acentos"]  # o mínimo aprovado pelo grupo a 30-11 (sem GPU)


def todas(versoes: Sequence[str] | None = None) -> int:
    """Calcula tudo o que a classificação vai pedir (para correr uma vez, de preferência com GPU).

    Com `versoes`, só essas (no desenvolvimento) e a versão principal decidida (no teste): é o plano para CPU.
    """
    import classificacao as cl

    df = cl.carregar()
    dev, teste = cl.desenvolvimento(df), df[df["split"] == "teste"]
    # todas as versões nos dois conjuntos: calcular um vetor não usa o autor nem decide nada (o teste só é avaliado
    # no fim); assim a cache serve qualquer que seja a versão principal escolhida
    if versoes is None:
        pedidos = [(f"{nome}, {v}", cl.versao_texto(parte, v))
                   for nome, parte in [("desenvolvimento", dev), ("teste", teste)] for v in cl.VERSOES]
    else:
        pedidos = [(f"desenvolvimento, {v}", cl.versao_texto(dev, v)) for v in versoes]
        pedidos.append((f"teste, {versoes[-1]}", cl.versao_texto(teste, versoes[-1])))
    print(f"A calcular em {dispositivo()}.")
    for nome, textos in pedidos:
        em_falta = [t for t in dict.fromkeys(textos) if chave(t) not in guardados()]
        print(f"{nome}: {len(textos)} excertos, {len(em_falta)} por calcular", flush=True)
        if em_falta:
            print(f"   {calcular(em_falta):.0f} s", flush=True)
    print(f"Feito: {len(guardados())} vetores em {GUARDADOS}.")
    return 0


def main() -> int:
    import classificacao as cl

    if sys.argv[1:] == ["todas"]:
        return todas()
    if sys.argv[1:] == ["minimo"]:  # sem GPU: original e principal no desenvolvimento, principal no teste
        return todas(MINIMO)
    df = cl.desenvolvimento(cl.carregar())
    textos = cl.versao_texto(df, cl.VERSAO_PRINCIPAL).tolist()
    em_falta = [t for t in textos if chave(t) not in guardados()]
    if not em_falta:
        sys.exit("Os vetores do desenvolvimento já estão calculados; apagar data/processed/embeddings/ para medir de novo.")
    lista = [p for t in em_falta for p in pedacos(t)]
    longos = sum(len(modelo().tokenizer(p)["input_ids"]) > 512 for p in lista)
    segundos = calcular(em_falta)

    import sentence_transformers, torch, transformers
    onde = (f"GPU {torch.cuda.get_device_name(0)}" if dispositivo() == "cuda"
            else f"CPU com {torch.get_num_threads()} threads")
    linhas = [
        f"Embeddings (gerado por embeddings.py): {MODELO}, média dos vetores das palavras (768 dimensões).",
        f"torch {torch.__version__} | transformers {transformers.__version__} | "
        f"sentence-transformers {sentence_transformers.__version__} | {onde}",
        f"Texto: {cl.VERSAO_PRINCIPAL}. Excertos de desenvolvimento calculados: {len(em_falta)}; "
        f"pedaços de até {PALAVRAS_POR_PEDACO} palavras: {len(lista)} ({len(lista) / len(em_falta):.2f} por excerto).",
        f"Pedaços com mais de 512 pedaços de palavra (cortados pelo BERT): {longos}.",
        f"Tempo de cálculo: {segundos:.0f} s ({1000 * segundos / len(em_falta):.1f} s por 1000 excertos).",
        "O tempo depende do computador; é o custo principal desta representação (os classificadores são rápidos).",
    ]
    texto = "\n".join(linhas)
    print(texto)
    Path("reports/embeddings.txt").write_text(texto + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
