"""Atribuição de autoria: classificação.

Passo 1: baseline e TF-IDF + regressão logística, avaliados por obra.
Passo 2: os três classificadores do T6b (regressão logística, SVM linear e Naive Bayes) com TF-IDF
         de palavras, cada um com o seu hiperparâmetro escolhido na validação por obra.
Passo 3: a mesma comparação com duas representações melhores: palavras e pares de palavras (bigramas)
         e n-gramas de caracteres, ambas com frequência logarítmica (sublinear_tf).
Passo 4: robustez do melhor modelo de cada representação: ortografia normalizada e sem nomes próprios;
         inclui quantas obras inteiras ficam certas por votação dos excertos.
Passo 5: custo computacional (tempo de treino e de previsão, memória e tamanho do modelo).
Passo 6: explicabilidade: os atributos que mais pesam em cada autor.

Os passos 1 a 5 usam só os excertos de desenvolvimento. As 5 obras de teste ficam guardadas para o
fim e só são usadas com `python classificacao.py teste`, uma única vez, com o grupo.

Correr na pasta do repositório, depois de `python corpus.py all`:

    python classificacao.py          # passos 1 a 6 (demora: o passo 3 e o 4 são os mais lentos)
    python classificacao.py 4 5      # só os passos indicados
    python classificacao.py teste    # avaliação final nas obras de teste -> reports/classificacao_teste.txt

Cada passo escreve reports/classificacao_passo<n>.txt.
"""
import pickle, re, sys, time, tracemalloc
from collections import Counter
from collections.abc import Iterable, Callable, Mapping, Sequence
from pathlib import Path

import numpy as np, pandas as pd, sklearn
from sklearn.base import clone, BaseEstimator
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.svm import LinearSVC

SEMENTE = 20261031
N_JOBS = 1  # 1 = uma volta de cada vez; -1 usa todos os núcleos (mais rápido, mas no Windows pode falhar)
EXCERTOS = Path("data/processed/excerpts.jsonl")
RELATORIOS = Path("reports")

# Passos 2 e 3: o hiperparâmetro de cada classificador e os valores a experimentar
GRELHA = {
    "Regressão logística": ("C", [0.1, 1, 10, 100]),
    "SVM linear": ("C", [0.1, 1, 10, 100]),
    "Naive Bayes": ("alpha", [1, 0.1, 0.01, 0.001]),
}

# Passos 4 e 5: o melhor modelo de cada representação nos passos 2 e 3 (representação, classificador, valor).
# Se o corpus mudar, correr de novo os passos 2 e 3 e atualizar esta lista.
FINALISTAS = [("palavras e bigramas", "Naive Bayes", 0.01), ("caracteres", "SVM linear", 1)]

# Avaliação final: o melhor modelo no desenvolvimento (passos 2 a 4), fixado ANTES de ver o teste.
# Tem de ser aprovado pelo grupo antes de correr `python classificacao.py teste`.
MODELO_FINAL = ("caracteres", "SVM linear", 1)
VERSAO_FINAL = "sem nomes"

# Para tirar os nomes próprios (passo 4): palavras com maiúscula a meio da frase, e palavras em minúscula
MAIUSCULA_A_MEIO = re.compile(r"(?<=[^.!?:\-\"\s]\s)[A-ZÀ-Ý]\w*")
MAIUSCULA = re.compile(r"\b[A-ZÀ-Ý]\w*")
MINUSCULA = re.compile(r"\b[a-zà-ý]\w*")


# ---------- dados, representações e avaliação (comuns a todos os passos) ----------

def carregar(caminho: Path = EXCERTOS) -> pd.DataFrame:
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


REPRESENTACOES = {"palavras": tfidf_palavras, "palavras e bigramas": tfidf_palavras_bigramas,
                  "caracteres": tfidf_caracteres}


def classificador(nome: str, valor: float) -> BaseEstimator:
    """Os três classificadores do T6b, nenhum a favorecer o autor com mais excertos."""
    if nome == "Regressão logística":
        return LogisticRegression(C=valor, max_iter=1000, class_weight="balanced")
    if nome == "SVM linear":
        return LinearSVC(C=valor, class_weight="balanced")
    return MultinomialNB(alpha=valor, fit_prior=False)  # fit_prior=False: os 5 autores à partida iguais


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
    """Troca por NOME todas as ocorrências dos nomes, também no início das frases e depois de «D.»."""
    return MAIUSCULA.sub(lambda m: "NOME" if m.group() in nomes else m.group(), texto)


VERSOES = {"original": "text", "normalizada": "text_norm", "sem nomes": "text"}


def versao_texto(df: pd.DataFrame, versao: str) -> pd.Series:
    """O texto dos excertos na versão pedida: original, ortografia normalizada ou sem nomes próprios."""
    textos = df[VERSOES[versao]]
    if versao == "sem nomes":
        nomes = lista_nomes(textos)
        return textos.map(lambda t: tirar_nomes(t, nomes))
    return textos


def prever_por_obra(modelo: BaseEstimator, textos: pd.Series, autores: pd.Series, obras: pd.Series) -> np.ndarray:
    """Cada volta deixa uma obra inteira de fora e prevê-a; devolve as previsões das 15 voltas juntas."""
    return cross_val_predict(modelo, textos, autores, groups=obras, cv=LeaveOneGroupOut(), n_jobs=N_JOBS)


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
    for treino, teste in LeaveOneGroupOut().split(textos, autores, groups=obras):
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


def guardar(nome_ficheiro: str, linhas: Sequence[str]) -> None:
    texto = "\n".join(linhas)
    print("\n" + texto + "\n")
    RELATORIOS.mkdir(exist_ok=True)
    (RELATORIOS / nome_ficheiro).write_text(texto + "\n", encoding="utf-8")


# ---------- passo 1: baseline e primeiro classificador ----------

def modelo_tfidf_lr(pesos: str | Mapping[str, float] | None = None) -> Pipeline:
    """O pipeline do Colab (§8): TF-IDF seguido de regressão logística.

    pesos="balanced" dá a cada autor o mesmo peso total no treino, por mais excertos que tenha.
    """
    return make_pipeline(tfidf_palavras(), LogisticRegression(max_iter=1000, class_weight=pesos))


def passo1(df: pd.DataFrame) -> None:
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

def comparar(df: pd.DataFrame, representacao: str, passo: int | str, ficheiro: str) -> None:
    """Escolhe o hiperparâmetro de cada classificador e compara-os, todos com a mesma representação."""
    X, y, obras = df["text"], df["author_key"], df["work_id"]
    autores = sorted(y.unique())

    print(f"passo {passo} · baseline...", flush=True)
    previsoes = {"Baseline": prever_por_obra(DummyClassifier(strategy="most_frequent"), X, y, obras)}

    print(f"passo {passo} · os 3 classificadores com TF-IDF de {representacao} (15 voltas)...", flush=True)
    candidatos = {(nome, valor): classificador(nome, valor)
                  for nome, (_, valores) in GRELHA.items() for valor in valores}
    prev_candidatos = prever_por_obra_varios(REPRESENTACOES[representacao], candidatos, X, y, obras)
    f1_candidatos = {chave: f1_score(y, prev, average="macro") for chave, prev in prev_candidatos.items()}

    linhas = [f"TF-IDF de {representacao}. Escolha do hiperparâmetro (F1-macro na validação por obra):"]
    for nome, (parametro, valores) in GRELHA.items():
        melhor = max(valores, key=lambda v: f1_candidatos[(nome, v)])
        tentativas = "   ".join(f"{parametro}={v}: {f1_candidatos[(nome, v)]:.3f}" for v in valores)
        linhas.append(f"  {nome:<20} {tentativas}   -> escolhido {parametro}={melhor}")
        previsoes[f"{nome} ({parametro}={melhor})"] = prev_candidatos[(nome, melhor)]

    tabela = pd.DataFrame({nome: metricas(y, prev, autores) for nome, prev in previsoes.items()}).T
    classificadores = [nome for nome in previsoes if nome != "Baseline"]
    vencedor = max(classificadores, key=lambda nome: tabela.loc[nome, "F1-macro"])
    por_obra = (pd.DataFrame({nome: previsoes[nome] == y for nome in classificadores})
                .groupby([df["author_key"], df["work_title"]]).mean())

    linhas += [
        "",
        "Comparação (validação por obra; F1 de cada autor nas últimas 5 colunas):",
        tabela.round(3).to_string(),
        "",
        f"Matriz de confusão do melhor, {vencedor} (linhas = verdadeiro, colunas = previsto):",
        matriz_confusao(y, previsoes[vencedor], autores).to_string(),
        "",
        "Exatidão em cada obra deixada de fora:",
        por_obra.round(3).to_string(),
    ]
    guardar(ficheiro, linhas)


# ---------- passo 4: robustez ----------

def passo4(df: pd.DataFrame, finalistas: Sequence[tuple[str, str, float]] = FINALISTAS) -> None:
    """Repete a validação por obra dos finalistas com o texto alterado de duas formas."""
    y, obras = df["author_key"], df["work_id"]
    nomes = lista_nomes(df["text"])
    trocas = versao_texto(df, "sem nomes").str.count(r"\bNOME\b").sum()
    linhas = [f"Sem nomes próprios: {len(nomes)} nomes encontrados; {trocas} palavras trocadas por NOME "
              f"({trocas / df['n_words'].sum():.1%} das palavras).",
              "Os 30 mais frequentes: " + ", ".join(p for p, _ in Counter(
                  p for t in df["text"] for p in MAIUSCULA.findall(t) if p in nomes).most_common(30)),
              "",
              "F1-macro na validação por obra (exatidão entre parênteses) · obras inteiras certas por votação:"]
    tabela = {}
    for representacao, nome, valor in finalistas:
        rotulo = f"{nome} ({representacao})"
        tabela[rotulo] = {}
        for versao in VERSOES:
            print(f"passo 4 · {rotulo} · {versao}...", flush=True)
            prev = prever_por_obra(modelo(representacao, nome, valor), versao_texto(df, versao), y, obras)
            certas = (votacao_por_obra(df, prev)["certa"]).sum()
            tabela[rotulo][versao] = (f"{f1_score(y, prev, average='macro'):.3f} ({accuracy_score(y, prev):.3f})"
                                      f" · {certas}/{obras.nunique()}")
    linhas.append(pd.DataFrame(tabela).T.to_string())
    guardar("classificacao_passo4.txt", linhas)


# ---------- passo 5: custo computacional ----------

def medir(mod, textos_treino, autores_treino, textos_prever):
    """Tempo de treino, tempo de previsão por 1000 excertos, pico de memória no treino e tamanho do modelo."""
    tracemalloc.start()
    inicio = time.perf_counter()
    mod.fit(textos_treino, autores_treino)
    treino = time.perf_counter() - inicio
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    inicio = time.perf_counter()
    mod.predict(textos_prever)
    previsao = time.perf_counter() - inicio
    return {"treino (s)": round(treino, 2),
            "previsão por 1000 excertos (s)": round(previsao / len(textos_prever) * 1000, 2),
            "pico de memória no treino (MB)": round(pico / 1e6, 1),
            "tamanho do modelo (MB)": round(len(pickle.dumps(mod)) / 1e6, 1),
            "n.º de atributos": len(mod[0].vocabulary_)}


def passo5(df, finalistas=FINALISTAS):
    """Treina cada finalista com os 2829 excertos de desenvolvimento e mede o custo."""
    tabela = {}
    for representacao, nome, valor in finalistas:
        print(f"passo 5 · {nome} ({representacao})...", flush=True)
        tabela[f"{nome} ({representacao})"] = medir(modelo(representacao, nome, valor),
                                                     df["text"], df["author_key"], df["text"])
    linhas = ["Treino com os 2829 excertos de desenvolvimento; previsão dos mesmos excertos.",
              "Os tempos dependem do computador: comparar os modelos entre si, não os valores absolutos.", "",
              pd.DataFrame(tabela).T.to_string()]
    guardar("classificacao_passo5.txt", linhas)


# ---------- passo 6: explicabilidade ----------

def pesos_por_autor(mod):
    """Peso de cada atributo em cada autor (T6b II: «os pesos explicam o modelo em geral»).

    Regressão logística e SVM: os coeficientes. Naive Bayes: quanto mais provável é o atributo nesse autor
    do que em média nos 5 (diferença de log-probabilidades).
    """
    clf = mod[-1]
    pesos = clf.coef_ if hasattr(clf, "coef_") else clf.feature_log_prob_ - clf.feature_log_prob_.mean(axis=0)
    return pd.DataFrame(pesos, index=clf.classes_, columns=mod[0].get_feature_names_out())


def passo6(df, finalistas=FINALISTAS, n=15):
    """Treina cada finalista com todos os excertos de desenvolvimento (sem nomes) e mostra os atributos com mais peso."""
    textos = versao_texto(df, "sem nomes")
    linhas = [f"Os {n} atributos com mais peso em cada autor (treino com os 2829 excertos, sem nomes próprios).",
              "Nos n-gramas de caracteres, «_» marca o espaço no início ou no fim de uma palavra."]
    for representacao, nome, valor in finalistas:
        print(f"passo 6 · {nome} ({representacao})...", flush=True)
        pesos = pesos_por_autor(modelo(representacao, nome, valor).fit(textos, df["author_key"]))
        linhas += ["", f"{nome} ({representacao}):"]
        for autor, linha in pesos.iterrows():
            topo = linha.nlargest(n).index.str.replace(" ", "_")
            linhas.append(f"  {autor:<10} " + " · ".join(topo))
    guardar("classificacao_passo6.txt", linhas)


# ---------- avaliação final: só no fim, uma vez, com o grupo ----------

def intervalo_bootstrap(verdadeiros, previstos, repeticoes=1000):
    """Intervalo de 95 % do F1-macro, reamostrando os excertos de teste com reposição."""
    rng = np.random.default_rng(SEMENTE)
    verdadeiros, previstos = np.asarray(verdadeiros), np.asarray(previstos)
    valores = []
    for _ in range(repeticoes):
        idx = rng.integers(0, len(verdadeiros), len(verdadeiros))
        valores.append(f1_score(verdadeiros[idx], previstos[idx], average="macro"))
    return np.percentile(valores, [2.5, 97.5])


def avaliacao_final(df_todos: pd.DataFrame) -> None:
    dev = desenvolvimento(df_todos)
    teste = df_todos[df_todos["split"] == "teste"].reset_index(drop=True)
    representacao, nome, valor = MODELO_FINAL
    autores = sorted(dev["author_key"].unique())

    mod = modelo(representacao, nome, valor).fit(versao_texto(dev, VERSAO_FINAL), dev["author_key"])
    prev = mod.predict(versao_texto(teste, VERSAO_FINAL))
    base = DummyClassifier(strategy="most_frequent").fit(dev["text"], dev["author_key"])
    prev_base = base.predict(teste["text"])
    baixo, alto = intervalo_bootstrap(teste["author_key"], prev)
    por_obra = votacao_por_obra(teste, prev)

    linhas = [
        f"Modelo final: {nome} ({representacao}, {valor}), texto {VERSAO_FINAL}",
        f"Treino: {len(dev)} excertos de desenvolvimento. Teste: {len(teste)} excertos de "
        f"{teste['work_id'].nunique()} obras nunca vistas.", "",
        resumo("Baseline (autor mais frequente)", teste["author_key"], prev_base),
        resumo("Modelo final", teste["author_key"], prev),
        f"Intervalo de 95 % do F1-macro (bootstrap de 1000 reamostragens dos excertos): [{baixo:.3f}, {alto:.3f}]",
        "Atenção: os excertos da mesma obra não são independentes (há 1 obra por autor), por isso a "
        "incerteza real é maior do que este intervalo.", "",
        classification_report(teste["author_key"], prev, digits=3),
        "Matriz de confusão (linhas = verdadeiro, colunas = previsto):",
        matriz_confusao(teste["author_key"], prev, autores).to_string(), "",
        "Cada obra de teste: exatidão dos excertos e autor escolhido por votação:",
        por_obra.round(3).to_string(),
        f"Obras inteiras certas por votação: {por_obra['certa'].sum()}/{len(por_obra)}",
    ]
    guardar("classificacao_teste.txt", linhas)
    pd.DataFrame({"excerpt_id": teste["excerpt_id"], "autor": teste["author_key"], "previsto": prev}).to_csv(
        RELATORIOS / "previsoes_teste.csv", index=False)


def passo3(df):
    comparar(df, "palavras e bigramas", passo=3, ficheiro="classificacao_passo3_palavras_bigramas.txt")
    comparar(df, "caracteres", passo=3, ficheiro="classificacao_passo3_caracteres.txt")


PASSOS = {
    "1": passo1,
    "2": lambda df: comparar(df, "palavras", passo=2, ficheiro="classificacao_passo2.txt"),
    "3": passo3,
    "4": passo4,
    "5": passo5,
    "6": passo6,
}


def main():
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
