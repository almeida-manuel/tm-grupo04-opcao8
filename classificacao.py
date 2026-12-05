"""Atribuição de autoria: classificação.

Passo 1: baseline e TF-IDF + regressão logística, avaliados por obra (texto original, como nas aulas).
Passo 2: os três classificadores do T6b (regressão logística, SVM linear e Naive Bayes) com TF-IDF
         de palavras, cada um com o seu hiperparâmetro escolhido na validação por obra.
Passo 3: a mesma comparação com mais três representações: palavras e pares de palavras (bigramas),
         n-gramas de caracteres e só palavras funcionais.
Passo 4: ablação: os finalistas com cada versão do texto (original, normalizada, sem nomes, sem acentos);
         inclui quantas obras inteiras ficam certas por votação dos excertos.
Passo 5: custo computacional (tempo de treino e de previsão, memória e tamanho do modelo).
Passo 6: explicabilidade: os atributos que mais pesam em cada autor.
Passo 7: a representação alternativa: embeddings do BERTimbau (embeddings.py) com regressão logística e SVM.

Os passos 2, 3, 5, 6 e 7 usam a versão principal do texto: ortografia normalizada, sem nomes próprios e sem acentos.
Os resultados do desenvolvimento têm um intervalo de 95 % calculado reamostrando obras (bootstrap por obra).

Os passos 1 a 7 usam só os excertos de desenvolvimento. As obras de teste (uma por autor) ficam guardadas para o
fim e só são usadas com `python classificacao.py teste`, uma única vez, com o grupo.

Correr na pasta do repositório, depois de `python corpus.py all`:

    python classificacao.py          # passos 1 a 7 (demora: o 3, o 4 e, na 1.ª vez, o 7 são os mais lentos)
    python classificacao.py 4 5      # só os passos indicados
    python classificacao.py teste    # avaliação final nas obras de teste -> reports/classificacao_teste.txt

Cada passo escreve reports/classificacao_passo<n>.txt.
"""
import pickle, re, sys, time, tracemalloc
from collections import Counter
from collections.abc import Iterable, Callable, Mapping, Sequence
from functools import lru_cache
from pathlib import Path

import numpy as np, pandas as pd, sklearn, yaml
from sklearn.base import clone, BaseEstimator, TransformerMixin
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

import embeddings
from preprocessamento import recursos_nltk, sem_acentos

SEMENTE = 20261031
N_JOBS = 1  # 1 = uma volta de cada vez; -1 usa todos os núcleos (mais rápido, mas no Windows pode falhar)
EXCERTOS = Path("data/processed/excerpts.jsonl")
RELATORIOS = Path("reports")
CORPUS = Path("corpus.yaml")
VOLTAS = 5
ID_WIKISOURCE = 10_000_000

# Passos 2 e 3: o hiperparâmetro de cada classificador e os valores a experimentar. O C vai de 0,01 a 1000
# para o melhor valor não ficar na ponta da grelha (com 0,1 a 100, duas regressões logísticas ficavam).
GRELHA = {
    "Regressão logística": ("C", [0.01, 0.1, 1, 10, 100, 1000]),
    "SVM linear": ("C", [0.01, 0.1, 1, 10, 100, 1000]),
    "Naive Bayes": ("alpha", [1, 0.1, 0.01, 0.001]),
}
# Passo 7: os embeddings normalizados têm comprimento perto de 28 (raiz de 768), e os vetores TF-IDF têm
# comprimento 1, por isso o C certo é muito menor. Com a grelha de cima, o SVM ficava na ponta (C=0,01).
# O Naive Bayes multinomial fica de fora: só aceita contagens (valores >= 0), e os embeddings têm valores negativos.
GRELHA_EMBEDDINGS = {
    "Regressão logística": ("C", [0.0001, 0.001, 0.01, 0.1, 1, 10]),
    "SVM linear": ("C", [0.0001, 0.001, 0.01, 0.1, 1, 10]),
}

# Versões do texto: (coluna do corpus, sem nomes próprios, sem acentos). O passo 4 compara-as todas.
# A principal, usada nos passos 2, 3, 5 e 6 e no teste, é a normalizada sem nomes: o modelo tem de reconhecer
# o autor, não a grafia da edição nem as personagens de cada obra (decisão do grupo, 18-11).
VERSOES = {
    "original": ("text", False, False),
    "normalizada": ("text_norm", False, False),
    "sem nomes": ("text", True, False),
    "normalizada sem nomes": ("text_norm", True, False),
    "normalizada sem nomes nem acentos": ("text_norm", True, True),
}
VERSAO_PRINCIPAL = "normalizada sem nomes nem acentos"

# Passos 4, 5 e 6: o melhor modelo de cada representação nos passos 3 e 7 (representação, classificador, valor),
# na versão principal (18-11). Se o corpus ou a versão principal mudarem, correr de novo os passos 2, 3 e 7 e
# atualizar esta lista.
FINALISTAS = [("palavras e bigramas", "SVM linear", 0.1), ("caracteres", "SVM linear", 1),
              ("palavras funcionais", "SVM linear", 1), ("embeddings", "SVM linear", 0.01)]
# A lista de palavras funcionais está na grafia atual e sem acentos: só se aplica à versão principal,
# por isso fica fora da ablação do passo 4.
SO_TEXTO_NORMALIZADO = {"palavras funcionais"}

# Avaliação final: os modelos a avaliar no teste, fixados ANTES de o abrir (representação, classificador, valor).
# O primeiro é o principal: o de melhor F1-macro no desenvolvimento, na versão principal. Os outros (a melhor
# representação alternativa e a de palavras funcionais) são reportados para comparação.
# O teste só corre depois de o grupo aprovar esta lista e pôr TESTE_APROVADO = True.
# Lista posta pelo David a 03-12 (commit ded8e8c): caracteres 0,765 no desenvolvimento, embeddings 0,753, palavras
# funcionais 0,342. Aprovada a 05-12-2026 pelo Manuel, pelo Carlos e pelo Domingos, antes de abrir o teste; o David,
# que a propôs, só podia confirmar a 06-12. Depois de correr o teste, esta lista não muda.
MODELOS_TESTE = [("caracteres", "SVM linear", 1), ("embeddings", "SVM linear", 0.01),
                 ("palavras funcionais", "SVM linear", 1)]
TESTE_APROVADO = True

# Para tirar os nomes próprios: palavras com maiúscula a meio da frase, e palavras em minúscula
MAIUSCULA_A_MEIO = re.compile(r"(?<=[^.!?:\-\"\s]\s)[A-ZÀ-Ý]\w*")
MAIUSCULA = re.compile(r"\b[A-ZÀ-Ý]\w*")
MINUSCULA = re.compile(r"\b[a-zà-ý]\w*")
MARCADOR = "ZZZ"  # fica no lugar de cada nome; não é palavra portuguesa («NOME» passava a «nome» nas minúsculas)


# ---------- dados, representações e avaliação (comuns a todos os passos) ----------

def carregar(caminho: Path = EXCERTOS) -> pd.DataFrame:
    """Os excertos de `data/processed/excerpts.jsonl`, que não está no git."""
    if not Path(caminho).exists():
        sys.exit(f"Falta {caminho}: correr `python corpus.py all`, ou copiar para lá o ficheiro "
                 "partilhado no Drive do grupo (ver o LEIA-ME.md da raiz e docs/estado.md).")
    return pd.read_json(caminho, lines=True)


def desenvolvimento(df: pd.DataFrame) -> pd.DataFrame:
    """Fica só com os excertos de desenvolvimento."""
    return df[df["split"] == "desenvolvimento"].reset_index(drop=True)


def tfidf_palavras() -> TfidfVectorizer:
    """TF-IDF de palavras; aceita palavras de 1 letra (a, o, e, é)."""
    return TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")


def tfidf_palavras_bigramas() -> TfidfVectorizer:
    """Palavras e pares de palavras seguidas, como no baseline do Colab 2 (ngram_range=(1, 2), min_df=2).

    sublinear_tf=True usa 1 + log(tf) em vez de tf: uma palavra repetida 10 vezes não vale 10 vezes mais.
    """
    return TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", ngram_range=(1, 2), min_df=2, sublinear_tf=True)


def tfidf_caracteres() -> TfidfVectorizer:
    """TF-IDF de n-gramas de 2 a 4 caracteres dentro de cada palavra (com os espaços à volta).

    min_df=5: só entram n-gramas que aparecem em pelo menos 5 excertos, para o vocabulário não explodir.
    """
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=5, sublinear_tf=True)


@lru_cache(maxsize=None)
def palavras_funcionais() -> tuple[str, ...]:
    """A lista de stopwords do português do NLTK, sem acentos como a versão principal do texto."""
    return tuple(sorted({sem_acentos(p) for p in recursos_nltk()[0]}))


def tfidf_funcionais() -> TfidfVectorizer:
    """TF-IDF só das palavras funcionais (artigos, preposições, pronomes, conjunções): a estilometria clássica.

    Quase não dependem do assunto nem dos nomes. A lista está na grafia atual e sem acentos, por isso só serve
    para a versão principal.
    """
    return TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", vocabulary=palavras_funcionais(), sublinear_tf=True)


class Embeddings(BaseEstimator, TransformerMixin):
    """Cada excerto passa ao seu vetor do BERTimbau (embeddings.py).

    O BERTimbau é pré-treinado e não aprende nada com os nossos excertos, por isso fit não faz nada e a
    validação por obra continua honesta. Os vetores calculados ficam guardados em data/processed/embeddings/.
    """
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return embeddings.vetores(list(X))


def vetores_embeddings() -> Pipeline:
    """Embeddings com cada dimensão passada a média 0 e desvio 1 (StandardScaler), com a escala aprendida só
    nas obras de treino de cada volta. Sem isto, as poucas dimensões com valores grandes dominariam os pesos."""
    return make_pipeline(Embeddings(), StandardScaler())


REPRESENTACOES = {"palavras": tfidf_palavras, "palavras e bigramas": tfidf_palavras_bigramas,
                  "caracteres": tfidf_caracteres, "palavras funcionais": tfidf_funcionais,
                  "embeddings": vetores_embeddings}


def classificador(nome: str, valor: float) -> BaseEstimator:
    """Os três classificadores do T6b, nenhum a favorecer o autor com mais excertos."""
    if nome == "Regressão logística":
        return LogisticRegression(C=valor, max_iter=5000, class_weight="balanced")
    if nome == "SVM linear":
        return LinearSVC(C=valor, max_iter=5000, class_weight="balanced", random_state=SEMENTE)
    return MultinomialNB(alpha=valor, fit_prior=False)  # fit_prior=False: todos os autores à partida iguais


def modelo(representacao: str, nome: str, valor: float) -> Pipeline:
    return make_pipeline(REPRESENTACOES[representacao](), classificador(nome, valor))


def lista_nomes(textos: Iterable[str]) -> set[str]:
    """Nomes próprios dos textos: palavras que aparecem com maiúscula a meio da frase (pelo menos 2 vezes)
    e quase nunca em minúscula (menos de 1 vez em 10).

    Assim entram «Jorge», «Bertha» ou «Lisboa», e ficam de fora palavras comuns que às vezes levam
    maiúscula, como «Senhor» ou «Casa». Não usa os autores, só o texto.
    """
    maiusculas = Counter(p for t in textos for p in MAIUSCULA_A_MEIO.findall(t))
    minusculas = Counter(p for t in textos for p in MINUSCULA.findall(t))
    return {p for p, n in maiusculas.items() if n >= 2 and len(p) > 1 and minusculas[p.lower()] < n / 10}


def tirar_nomes(texto: str, nomes: set[str]) -> str:
    """Troca pelo MARCADOR todas as ocorrências dos nomes, também no início das frases e depois de «D.»."""
    return MAIUSCULA.sub(lambda m: MARCADOR if m.group() in nomes else m.group(), texto)


def versao_texto(df: pd.DataFrame, versao: str) -> pd.Series:
    """O texto dos excertos na versão pedida (ver VERSOES).

    Sem acentos tira também o til e a cedilha (é -> e, ã -> a, ç -> c), como no pré-processamento: é o teste
    mais exigente às marcas da edição que a normalização não apaga (ex.: «sería», «sabía» no Herculano).
    """
    coluna, sem_nomes, tirar_acentos = VERSOES[versao]
    textos = df[coluna]
    if sem_nomes:
        nomes = lista_nomes(textos)
        textos = textos.map(lambda t: tirar_nomes(t, nomes))
    if tirar_acentos:
        textos = textos.map(sem_acentos)
    return textos


def voltas(autores: pd.Series, obras: pd.Series) -> list[tuple[np.ndarray, np.ndarray]]:
    """As 5 voltas da validação: cada obra fica inteira de um só lado e cada volta tem todos os autores no treino.

    StratifiedGroupKFold reparte as obras pelas voltas com proporções de autores parecidas. Um autor com só
    2 obras de desenvolvimento não pode ter as duas na mesma volta, senão não haveria nada dele para treinar.
    """
    divisao = StratifiedGroupKFold(n_splits=VOLTAS, shuffle=True, random_state=SEMENTE)
    lista = list(divisao.split(np.zeros(len(autores)), autores, groups=obras))
    todos = set(autores)
    for treino, _ in lista:
        faltam = todos - set(autores.iloc[treino])
        if faltam:
            raise ValueError(f"Há uma volta sem obras de treino de {sorted(faltam)}: mudar a SEMENTE ou VOLTAS.")
    return lista


def prever_por_obra(modelo: BaseEstimator, textos: pd.Series, autores: pd.Series, obras: pd.Series) -> np.ndarray:
    """Cada volta deixa um grupo de obras inteiras de fora e prevê-as; devolve as previsões das 5 voltas juntas."""
    return cross_val_predict(modelo, textos, autores, groups=obras, cv=voltas(autores, obras), n_jobs=N_JOBS)


def prever_por_obra_varios(
         representacao: Callable[[], TfidfVectorizer],
         classificadores: Mapping[str, BaseEstimator],
         textos: pd.Series,
         autores: pd.Series,
         obras: pd.Series
         ) -> dict[str, np.ndarray]:
    """O mesmo que prever_por_obra, para vários classificadores com a mesma representação.

    Em cada volta o TF-IDF é ajustado uma só vez (só com as obras de treino) e usado por todos
    os classificadores. Dá os mesmos resultados e é muito mais rápido.
    """
    previsoes = {chave: np.empty(len(textos), dtype=object) for chave in classificadores}
    for treino, teste in voltas(autores, obras):
        tfidf = representacao()
        X_treino = tfidf.fit_transform(textos.iloc[treino])
        X_teste = tfidf.transform(textos.iloc[teste])
        for chave, clf in classificadores.items():
            previsoes[chave][teste] = clone(clf).fit(X_treino, autores.iloc[treino]).predict(X_teste)
    return previsoes


def resumo(
         nome: str,
         verdadeiros: Sequence[str] | np.ndarray,
         previstos: Sequence[str] |np.ndarray
         ) -> str:
    exatidao = accuracy_score(verdadeiros, previstos)
    f1_macro = f1_score(verdadeiros, previstos, average="macro")
    return f"{nome:<44} exatidão = {exatidao:.3f}   F1-macro = {f1_macro:.3f}"


def metricas(
    verdadeiros: Sequence[str] | np.ndarray,
    previstos: Sequence[str] | np.ndarray,
    autores: Sequence[str],
    ) -> dict[str, float]:
    """Exatidão, F1-macro e F1 de cada autor, numa linha de tabela."""
    linha = {"exatidão": accuracy_score(verdadeiros, previstos),
             "F1-macro": f1_score(verdadeiros, previstos, average="macro")}
    linha.update(zip(autores, f1_score(verdadeiros, previstos, average=None, labels=autores)))
    return linha


def intervalo_por_obra(df: pd.DataFrame, previstos: np.ndarray, repeticoes: int = 1000) -> np.ndarray:
    """Intervalo de 95 % do F1-macro na validação por obra, reamostrando obras em vez de excertos.

    Os excertos da mesma obra são parecidos entre si, por isso o que varia de facto é que obras calharam no
    corpus. Em cada repetição sorteiam-se, com reposição, as obras de cada autor (assim todos os autores estão
    sempre presentes) e calcula-se o F1-macro com todos os excertos das obras sorteadas.
    """
    rng = np.random.default_rng(SEMENTE)
    obras = df["work_id"].to_numpy()
    posicoes = {obra: np.flatnonzero(obras == obra) for obra in np.unique(obras)}
    obras_por_autor = [np.unique(g) for _, g in df.groupby("author_key")["work_id"]]
    verdadeiros, previstos = df["author_key"].to_numpy(), np.asarray(previstos)
    valores = []
    for _ in range(repeticoes):
        idx = np.concatenate([posicoes[o] for lista in obras_por_autor for o in rng.choice(lista, len(lista))])
        valores.append(f1_score(verdadeiros[idx], previstos[idx], average="macro"))
    return np.percentile(valores, [2.5, 97.5])


def f1_com_intervalo(df: pd.DataFrame, previstos: np.ndarray) -> str:
    """O F1-macro e o seu intervalo de 95 % (bootstrap por obra), em texto: «0.839 [0.781, 0.884]»."""
    baixo, alto = intervalo_por_obra(df, previstos)
    return f"{f1_score(df['author_key'], previstos, average='macro'):.3f} [{baixo:.3f}, {alto:.3f}]"


def votacao_por_obra(df: pd.DataFrame, previstos: np.ndarray) -> pd.DataFrame:
    """Para cada obra: exatidão dos excertos e o autor previsto na maioria deles (votação)."""
    d = df.assign(previsto=previstos, certo=previstos == df["author_key"])
    tabela = d.groupby(["author_key", "work_title"]).agg(
        exatidao=("certo", "mean"), votado=("previsto", lambda p: p.value_counts().idxmax()))
    tabela["certa"] = tabela["votado"] == tabela.index.get_level_values("author_key")
    return tabela


def matriz_confusao(
    verdadeiros: Sequence[str] | np.ndarray,
    previstos: Sequence[str] | np.ndarray,
    autores: Sequence[str],
    ) -> pd.DataFrame:
    return pd.DataFrame(confusion_matrix(verdadeiros, previstos, labels=autores), index=autores, columns=autores)


@lru_cache(maxsize=None)
def paises() -> dict[str, str]:
    """O país de cada autor (PT ou BR), lido do corpus.yaml."""
    corpus = yaml.safe_load(CORPUS.read_text(encoding="utf-8"))
    return {a["key"]: a["country"] for a in corpus["authors"]}


def por_pais(df: pd.DataFrame, previstos: np.ndarray) -> list[str]:
    """Separa o efeito do país do efeito do autor.

    País certo: excertos cujo autor previsto é do mesmo país do verdadeiro. F1-macro dentro de cada país: só os
    excertos e os autores desse país; um excerto dado a um autor do outro país conta como erro.
    """
    pais = df["author_key"].map(paises())
    previstos = pd.Series(np.asarray(previstos), index=df.index)
    linhas = [f"País certo (PT ou BR): {(previstos.map(paises()) == pais).mean():.3f} dos excertos"]
    for p in sorted(pais.unique()):
        dentro = pais == p
        autores_p = sorted(df.loc[dentro, "author_key"].unique())
        f1 = f1_score(df.loc[dentro, "author_key"], previstos[dentro], labels=autores_p, average="macro")
        linhas.append(f"F1-macro só com os {len(autores_p)} autores {p}: {f1:.3f}")
    return linhas


def por_fonte(df: pd.DataFrame, previstos: np.ndarray) -> list[str]:
    """Medida da dependência da fonte, fixada antes de correr (decisão de 30-11).

    Só os autores com obras de desenvolvimento das duas fontes. Para cada um, exatidão dos excertos nas obras
    da fonte com mais excertos (maioritária) e nas da outra (minoritária). Se o modelo reconhecesse a fonte e
    não o autor, a exatidão na fonte minoritária seria muito mais baixa.
    """
    d = df.assign(fonte=np.where(df["work_id"] >= ID_WIKISOURCE, "Wikisource", "Gutenberg"),
                  certo=np.asarray(previstos) == df["author_key"])
    linhas, maioritaria, minoritaria = [], [], []
    for autor, g in d.groupby("author_key"):
        if g["fonte"].nunique() < 2:
            continue
        contagem = g["fonte"].value_counts()
        maior, menor = contagem.index[0], contagem.index[1]
        exat_maior, exat_menor = g.loc[g["fonte"] == maior, "certo"].mean(), g.loc[g["fonte"] == menor, "certo"].mean()
        maioritaria.append(exat_maior)
        minoritaria.append(exat_menor)
        linhas.append(f"  {autor:<12} {maior:<10} {exat_maior:.3f} ({contagem[maior]})   "
                      f"{menor:<10} {exat_menor:.3f} ({contagem[menor]})")
    if not linhas:
        return ["Nenhum autor tem obras das duas fontes."]
    return ["Dependência da fonte: exatidão na fonte maioritária e na minoritária de cada autor (n.º de excertos):",
            *linhas,
            f"  Média dos {len(linhas)} autores: maioritária {np.mean(maioritaria):.3f}, "
            f"minoritária {np.mean(minoritaria):.3f}"]


def guardar(nome_ficheiro: str, linhas: Sequence[str]) -> None:
    texto = "\n".join(linhas)
    print("\n" + texto + "\n")
    RELATORIOS.mkdir(exist_ok=True)
    (RELATORIOS / nome_ficheiro).write_text(texto + "\n", encoding="utf-8", newline="\n")


# ---------- passo 1: baseline e primeiro classificador ----------

def modelo_tfidf_lr(pesos: str | Mapping[str, float] | None = None) -> Pipeline:
    """O pipeline do Colab (§8): TF-IDF seguido de regressão logística.

    pesos="balanced" dá a cada autor o mesmo peso total no treino, por mais excertos que tenha.
    """
    return make_pipeline(tfidf_palavras(), LogisticRegression(max_iter=1000, class_weight=pesos))


def passo1(df: pd.DataFrame) -> None:
    # Texto original de propósito: este passo mostra o efeito da forma de avaliar (aleatória ou por obra)
    # e dos pesos por autor, a partir do pipeline das aulas.
    X, y, obras = df["text"], df["author_key"], df["work_id"]
    autores = sorted(y.unique())
    linhas = [f"scikit-learn {sklearn.__version__} | pandas {pd.__version__}",
              f"Excertos de desenvolvimento: {len(df)} de {obras.nunique()} obras", ""]

    # 1) Baseline: prever sempre o autor com mais excertos de treino
    print("passo 1 · 1/4 baseline...", flush=True)
    prev_base = prever_por_obra(DummyClassifier(strategy="most_frequent"), X, y, obras)
    linhas.append(resumo("Baseline (autor mais frequente), por obra", y, prev_base))

    # 2) TF-IDF + regressão logística, avaliado com obras que o modelo nunca viu
    print("passo 1 · 2/4 regressão logística sem pesos (é o mais lento)...", flush=True)
    prev_sem_pesos = prever_por_obra(modelo_tfidf_lr(), X, y, obras)
    linhas.append(resumo("TF-IDF + reg. logística, por obra", y, prev_sem_pesos))

    # 3) O mesmo, compensando o desequilíbrio entre autores (modelo principal deste passo)
    print("passo 1 · 3/4 regressão logística com pesos...", flush=True)
    prev_lr = prever_por_obra(modelo_tfidf_lr(pesos="balanced"), X, y, obras)
    linhas.append(resumo("TF-IDF + reg. logística com pesos, por obra", y, prev_lr))

    # 4) O mesmo modelo com a divisão aleatória do Colab (desafio 7), só para comparar
    print("passo 1 · 4/4 divisão aleatória...", flush=True)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEMENTE)
    prev_aleat = modelo_tfidf_lr(pesos="balanced").fit(X_tr, y_tr).predict(X_te)
    linhas.append(resumo("TF-IDF + reg. logística com pesos, aleatória", y_te, prev_aleat))

    por_obra = df.assign(certo=prev_lr == y).groupby(["author_key", "work_title"])["certo"].mean()
    linhas += [
        "",
        "Por autor (TF-IDF + regressão logística com pesos, por obra):",
        classification_report(y, prev_lr, digits=3),
        "Matriz de confusão (linhas = autor verdadeiro, colunas = autor previsto):",
        matriz_confusao(y, prev_lr, autores).to_string(),
        "",
        "Exatidão em cada obra deixada de fora:",
        por_obra.round(3).to_string(),
    ]
    guardar("classificacao_passo1.txt", linhas)


# ---------- passos 2 e 3: comparar os três classificadores com uma representação ----------

def comparar(df: pd.DataFrame, representacao: str, passo: int | str, ficheiro: str,
             grelha: Mapping[str, tuple[str, list[float]]] = GRELHA) -> None:
    """Escolhe o hiperparâmetro de cada classificador e compara-os, todos com a mesma representação."""
    X, y, obras = versao_texto(df, VERSAO_PRINCIPAL), df["author_key"], df["work_id"]
    autores = sorted(y.unique())
    descricao = representacao if representacao == "embeddings" else f"TF-IDF de {representacao}"

    print(f"passo {passo} · baseline...", flush=True)
    previsoes = {"Baseline": prever_por_obra(DummyClassifier(strategy="most_frequent"), X, y, obras)}

    print(f"passo {passo} · {len(grelha)} classificadores com {descricao} ({VOLTAS} voltas)...", flush=True)
    candidatos = {(nome, valor): classificador(nome, valor)
                  for nome, (_, valores) in grelha.items() for valor in valores}
    prev_candidatos = prever_por_obra_varios(REPRESENTACOES[representacao], candidatos, X, y, obras)
    f1_candidatos = {chave: f1_score(y, prev, average="macro") for chave, prev in prev_candidatos.items()}

    linhas = [f"{descricao[0].upper()}{descricao[1:]}, texto {VERSAO_PRINCIPAL}.",
              "Escolha do hiperparâmetro (F1-macro na validação por obra):"]
    for nome, (parametro, valores) in grelha.items():
        melhor = max(valores, key=lambda v: f1_candidatos[(nome, v)])
        tentativas = "   ".join(f"{parametro}={v}: {f1_candidatos[(nome, v)]:.3f}" for v in valores)
        linhas.append(f"  {nome:<20} {tentativas}   -> escolhido {parametro}={melhor}")
        previsoes[f"{nome} ({parametro}={melhor})"] = prev_candidatos[(nome, melhor)]

    tabela = pd.DataFrame({nome: metricas(y, prev, autores) for nome, prev in previsoes.items()}).T
    classificadores = [nome for nome in previsoes if nome != "Baseline"]
    vencedor = max(classificadores, key=lambda nome: tabela.loc[nome, "F1-macro"])
    intervalos = [intervalo_por_obra(df, prev) for prev in previsoes.values()]
    tabela.insert(2, "IC 95 % F1-macro", [f"[{baixo:.3f}, {alto:.3f}]" for baixo, alto in intervalos])
    por_obra = (pd.DataFrame({nome: previsoes[nome] == y for nome in classificadores})
                .groupby([df["author_key"], df["work_title"]]).mean())

    linhas += [
        "",
        "Comparação (validação por obra; IC = intervalo de 95 % reamostrando obras; F1 de cada autor nas "
        f"últimas {len(autores)} colunas):",
        tabela.round(3).to_string(),
        "",
        f"Matriz de confusão do melhor, {vencedor} (linhas = verdadeiro, colunas = previsto):",
        matriz_confusao(y, previsoes[vencedor], autores).to_string(),
        "",
        f"País e fonte, {vencedor}:",
        *por_pais(df, previsoes[vencedor]),
        *por_fonte(df, previsoes[vencedor]),
        "",
        "Exatidão em cada obra deixada de fora:",
        por_obra.round(3).to_string(),
    ]
    guardar(ficheiro, linhas)


def passo3(df: pd.DataFrame) -> None:
    comparar(df, "palavras e bigramas", passo=3, ficheiro="classificacao_passo3_palavras_bigramas.txt")
    comparar(df, "caracteres", passo=3, ficheiro="classificacao_passo3_caracteres.txt")
    comparar(df, "palavras funcionais", passo=3, ficheiro="classificacao_passo3_funcionais.txt")


# ---------- passo 4: ablação (versões do texto) ----------

def passo4(df: pd.DataFrame, finalistas: Sequence[tuple[str, str, float]] = FINALISTAS) -> None:
    """Repete a validação por obra dos finalistas com cada versão do texto."""
    y, obras = df["author_key"], df["work_id"]
    coluna = VERSOES[VERSAO_PRINCIPAL][0]
    nomes = lista_nomes(df[coluna])
    trocas = versao_texto(df, VERSAO_PRINCIPAL).str.count(rf"\b{MARCADOR}\b").sum()
    linhas = [f"Sem nomes próprios ({coluna}): {len(nomes)} nomes encontrados; {trocas} palavras trocadas por "
              f"{MARCADOR} ({trocas / df['n_words'].sum():.1%} das palavras).",
              "Os 30 mais frequentes: " + ", ".join(p for p, _ in Counter(
                  p for t in df[coluna] for p in MAIUSCULA.findall(t) if p in nomes).most_common(30)),
              "Sem acentos: tira também o til e a cedilha (é -> e, ã -> a, ç -> c).",
              ""]
    f1s, exatidoes = {}, {}
    for representacao, nome, valor in finalistas:
        if representacao in SO_TEXTO_NORMALIZADO:
            continue
        rotulo = f"{nome} ({representacao})"
        f1s[rotulo], exatidoes[rotulo] = {}, {}
        for versao in VERSOES:
            print(f"passo 4 · {rotulo} · {versao}...", flush=True)
            prev = prever_por_obra(modelo(representacao, nome, valor), versao_texto(df, versao), y, obras)
            certas = (votacao_por_obra(df, prev)["certa"]).sum()
            f1s[rotulo][versao] = f"{f1_com_intervalo(df, prev)} · {certas}/{obras.nunique()}"
            exatidoes[rotulo][versao] = round(accuracy_score(y, prev), 3)
    linhas += ["F1-macro na validação por obra [intervalo de 95 %, reamostrando obras] · obras inteiras certas "
               "por votação:", pd.DataFrame(f1s).to_string(), "",
               "Exatidão (excertos certos):", pd.DataFrame(exatidoes).to_string()]
    guardar("classificacao_passo4.txt", linhas)


# ---------- passo 5: custo computacional ----------

def medir(mod: Pipeline, textos_treino: pd.Series, autores_treino: pd.Series, textos_prever: pd.Series) -> dict:
    """Tempo de treino, tempo de previsão por 1000 excertos, pico de memória no treino e tamanho do modelo.

    A memória mede-se num segundo treino: o tracemalloc regista cada alocação e torna o treino cerca de
    3 vezes mais lento, por isso o tempo mede-se com ele desligado.
    """
    inicio = time.perf_counter()
    mod.fit(textos_treino, autores_treino)
    treino = time.perf_counter() - inicio
    inicio = time.perf_counter()
    mod.predict(textos_prever)
    previsao = time.perf_counter() - inicio
    tracemalloc.start()
    clone(mod).fit(textos_treino, autores_treino)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"treino (s)": round(treino, 2),
            "previsão por 1000 excertos (s)": round(previsao / len(textos_prever) * 1000, 2),
            "pico de memória no treino (MB)": round(pico / 1e6, 1),
            "tamanho do modelo (MB)": round(len(pickle.dumps(mod)) / 1e6, 1),
            "n.º de atributos": mod[-1].n_features_in_}


def custo_embeddings(textos: pd.Series, n: int = 100) -> list[str]:
    """Tempo de calcular os vetores do BERTimbau para n excertos, sem usar os guardados, e tamanho do modelo.

    É o custo principal dos embeddings: com os vetores guardados, os classificadores do passo 7 são rápidos.
    """
    pedacos = [p for t in textos.sample(n, random_state=SEMENTE) for p in embeddings.pedacos(t)]
    bert = embeddings.modelo()
    bert.encode(pedacos[:16], batch_size=16)  # aquecimento: a 1.ª chamada é mais lenta
    inicio = time.perf_counter()
    bert.encode(pedacos, batch_size=16)
    segundos = time.perf_counter() - inicio
    tamanho = sum(p.numel() * p.element_size() for p in bert.parameters()) / 1e6
    return [f"Embeddings ({embeddings.MODELO}): calcular os vetores demora {1000 * segundos / n:.0f} s por 1000 "
            f"excertos (medido em {n} excertos, {len(pedacos)} pedaços, sem os vetores guardados).",
            f"O BERTimbau ocupa {tamanho:.0f} MB em memória; não entra no tamanho dos modelos da tabela."]


def passo5(df: pd.DataFrame, finalistas: Sequence[tuple[str, str, float]] = FINALISTAS) -> None:
    """Treina cada finalista com todos os excertos de desenvolvimento e mede o custo."""
    textos = versao_texto(df, VERSAO_PRINCIPAL)
    tabela = {}
    for representacao, nome, valor in finalistas:
        print(f"passo 5 · {nome} ({representacao})...", flush=True)
        tabela[f"{nome} ({representacao})"] = medir(modelo(representacao, nome, valor),
                                                     textos, df["author_key"], textos)
    print("passo 5 · embeddings...", flush=True)
    linhas = [f"Treino com os {len(df)} excertos de desenvolvimento (texto {VERSAO_PRINCIPAL}); previsão dos "
              "mesmos excertos.",
              "Os tempos dependem do computador: comparar os modelos entre si, não os valores absolutos.", "",
              pd.DataFrame(tabela).T.to_string(), "", *custo_embeddings(textos)]
    guardar("classificacao_passo5.txt", linhas)


# ---------- passo 6: explicabilidade ----------

def pesos_por_autor(mod: Pipeline) -> pd.DataFrame:
    """Peso de cada atributo em cada autor (T6b II: «os pesos explicam o modelo em geral»).

    Regressão logística e SVM: os coeficientes. Naive Bayes: quanto mais provável é o atributo nesse autor
    do que em média nos 5 (diferença de log-probabilidades).
    """
    clf = mod[-1]
    pesos = clf.coef_ if hasattr(clf, "coef_") else clf.feature_log_prob_ - clf.feature_log_prob_.mean(axis=0)
    return pd.DataFrame(pesos, index=clf.classes_, columns=mod[0].get_feature_names_out())


def passo6(df: pd.DataFrame, finalistas: Sequence[tuple[str, str, float]] = FINALISTAS, n: int = 15) -> None:
    """Treina cada finalista com todos os excertos de desenvolvimento e mostra os atributos com mais peso."""
    textos = versao_texto(df, VERSAO_PRINCIPAL)
    linhas = [f"Os {n} atributos com mais peso em cada autor (treino com os {len(df)} excertos, texto "
              f"{VERSAO_PRINCIPAL}).",
              "Nos n-gramas de caracteres, «_» marca o espaço no início ou no fim de uma palavra."]
    for representacao, nome, valor in finalistas:
        if representacao == "embeddings":
            continue  # as 768 dimensões de um embedding não têm um significado que se possa ler
        print(f"passo 6 · {nome} ({representacao})...", flush=True)
        pesos = pesos_por_autor(modelo(representacao, nome, valor).fit(textos, df["author_key"]))
        linhas += ["", f"{nome} ({representacao}):"]
        for autor, linha in pesos.iterrows():
            topo = linha.nlargest(n).index.str.replace(" ", "_")
            linhas.append(f"  {autor:<10} " + " · ".join(topo))
    guardar("classificacao_passo6.txt", linhas)


# ---------- passo 7: representação alternativa (embeddings) ----------

def passo7(df: pd.DataFrame) -> None:
    comparar(df, "embeddings", passo=7, ficheiro="classificacao_passo7_embeddings.txt", grelha=GRELHA_EMBEDDINGS)


# ---------- avaliação final: só no fim, uma vez, com o grupo ----------

def intervalos_bootstrap(
    verdadeiros: Sequence[str] | np.ndarray,
    previstos: Sequence[str] | np.ndarray,
    autores: Sequence[str],
    repeticoes: int = 1000,
    ) -> pd.DataFrame:
    """Intervalo de 95 % da exatidão, do F1-macro e do F1 de cada autor, reamostrando os excertos com reposição.

    No teste há uma só obra por autor, por isso não se podem reamostrar obras como no desenvolvimento.
    """
    rng = np.random.default_rng(SEMENTE)
    verdadeiros, previstos = np.asarray(verdadeiros), np.asarray(previstos)
    amostras = []
    for _ in range(repeticoes):
        idx = rng.integers(0, len(verdadeiros), len(verdadeiros))
        amostras.append(metricas(verdadeiros[idx], previstos[idx], autores))
    limites = pd.DataFrame(amostras).quantile([0.025, 0.975]).T
    limites.columns = ["2,5 %", "97,5 %"]
    return limites


def avaliacao_final(df_todos: pd.DataFrame) -> None:
    if not TESTE_APROVADO:
        sys.exit("O teste ainda não foi aprovado pelo grupo: fixar MODELOS_TESTE e pôr TESTE_APROVADO = True.")
    dev = desenvolvimento(df_todos)
    teste = df_todos[df_todos["split"] == "teste"].reset_index(drop=True)
    autores = sorted(dev["author_key"].unique())
    X_dev, X_teste = versao_texto(dev, VERSAO_PRINCIPAL), versao_texto(teste, VERSAO_PRINCIPAL)

    base = DummyClassifier(strategy="most_frequent").fit(X_dev, dev["author_key"])
    linhas = [f"Treino: {len(dev)} excertos de desenvolvimento. Teste: {len(teste)} excertos de "
              f"{teste['work_id'].nunique()} obras nunca vistas. Texto: {VERSAO_PRINCIPAL}.",
              "Os modelos foram fixados antes de abrir o teste; o primeiro é o principal.",
              "Intervalos de 95 %: bootstrap de 1000 reamostragens dos excertos. Os excertos da mesma obra não são",
              "independentes (há 1 obra por autor), por isso a incerteza real é maior do que estes intervalos.", "",
              resumo("Baseline (autor mais frequente)", teste["author_key"], base.predict(X_teste))]
    previsoes = pd.DataFrame({"excerpt_id": teste["excerpt_id"], "obra": teste["work_title"],
                              "autor": teste["author_key"]})
    for i, (representacao, nome, valor) in enumerate(MODELOS_TESTE):
        rotulo = f"{nome} ({representacao}, {valor})"
        print(f"teste · {rotulo}...", flush=True)
        prev = modelo(representacao, nome, valor).fit(X_dev, dev["author_key"]).predict(X_teste)
        valores = pd.Series(metricas(teste["author_key"], prev, autores), name="valor")
        tabela = pd.concat([valores, intervalos_bootstrap(teste["author_key"], prev, autores)], axis=1)
        por_obra = votacao_por_obra(teste, prev)
        linhas += [
            "", f"{'Modelo principal' if i == 0 else 'Modelo de comparação'}: {rotulo}",
            tabela.round(3).to_string(), "",
            classification_report(teste["author_key"], prev, digits=3),
            "Matriz de confusão (linhas = verdadeiro, colunas = previsto):",
            matriz_confusao(teste["author_key"], prev, autores).to_string(), "",
            "Cada obra de teste: exatidão dos excertos e autor escolhido por votação:",
            por_obra.round(3).to_string(),
            f"Obras inteiras certas por votação: {por_obra['certa'].sum()}/{len(por_obra)}",
            "", *por_pais(teste, prev),
        ]
        previsoes["previsto" if i == 0 else f"previsto {rotulo}"] = prev
    guardar("classificacao_teste.txt", linhas)
    previsoes.to_csv(RELATORIOS / "previsoes_teste.csv", index=False, lineterminator="\n")


PASSOS = {
    "1": passo1,
    "2": lambda df: comparar(df, "palavras", passo=2, ficheiro="classificacao_passo2.txt"),
    "3": passo3,
    "4": passo4,
    "5": passo5,
    "6": passo6,
    "7": passo7,
}


def main() -> None:
    df_todos = carregar()
    pedidos = sys.argv[1:] or list(PASSOS)
    if pedidos == ["teste"]:
        avaliacao_final(df_todos)
        return
    df = desenvolvimento(df_todos)
    for passo in pedidos:
        PASSOS[passo](df)


if __name__ == "__main__":
    main()
