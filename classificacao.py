"""Atribuição de autoria: classificação.

Passo 1: baseline e TF-IDF + regressão logística, avaliados por obra.
Passo 2: os três classificadores do T6b (regressão logística, SVM linear e Naive Bayes)
com a mesma representação, cada um com o seu hiperparâmetro escolhido na validação por obra.

Usa só os excertos de desenvolvimento. As 5 obras de teste ficam guardadas para o fim.
Correr na pasta do repositório, depois de `python corpus.py all`:

    python classificacao.py

Escreve reports/classificacao_passo1.txt e reports/classificacao_passo2.txt.
"""
from pathlib import Path

import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

SEMENTE = 20261031
N_JOBS = 1  # 1 = uma volta de cada vez; -1 usa todos os núcleos (mais rápido, mas no Windows pode falhar)
EXCERTOS = Path("data/processed/excerpts.jsonl")
RELATORIOS = Path("reports")

# Passo 2: o hiperparâmetro de cada classificador e os valores a experimentar
GRELHA = {
    "Regressão logística": ("C", [0.1, 1, 10, 100]),
    "SVM linear": ("C", [0.1, 1, 10, 100]),
    "Naive Bayes": ("alpha", [1, 0.1, 0.01, 0.001]),
}


# ---------- dados e avaliação (comuns aos dois passos) ----------

def carregar_desenvolvimento(caminho=EXCERTOS):
    """Lê os excertos e fica só com os de desenvolvimento."""
    df = pd.read_json(caminho, lines=True)
    return df[df["split"] == "desenvolvimento"].reset_index(drop=True)


def tfidf_palavras():
    """TF-IDF de palavras, igual em todos os modelos; aceita palavras de 1 letra (a, o, e, é)."""
    return TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")


def prever_por_obra(modelo, textos, autores, obras):
    """Cada volta deixa uma obra inteira de fora e prevê-a; devolve as previsões das 15 voltas juntas."""
    return cross_val_predict(modelo, textos, autores, groups=obras, cv=LeaveOneGroupOut(), n_jobs=N_JOBS)


def resumo(nome, verdadeiros, previstos):
    exatidao = accuracy_score(verdadeiros, previstos)
    f1_macro = f1_score(verdadeiros, previstos, average="macro")
    return f"{nome:<44} exatidão = {exatidao:.3f}   F1-macro = {f1_macro:.3f}"


def matriz_confusao(verdadeiros, previstos, autores):
    return pd.DataFrame(confusion_matrix(verdadeiros, previstos, labels=autores), index=autores, columns=autores)


def guardar(nome_ficheiro, linhas):
    texto = "\n".join(linhas)
    print("\n" + texto + "\n")
    RELATORIOS.mkdir(exist_ok=True)
    (RELATORIOS / nome_ficheiro).write_text(texto + "\n", encoding="utf-8")


# ---------- passo 1 ----------

def modelo_tfidf_lr(pesos=None):
    """O pipeline do Colab (§8): TF-IDF seguido de regressão logística.

    pesos="balanced" dá a cada autor o mesmo peso total no treino, por mais excertos que tenha.
    """
    return make_pipeline(tfidf_palavras(), LogisticRegression(max_iter=1000, class_weight=pesos))


def passo1(df):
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


# ---------- passo 2 ----------

def classificador(nome, valor):
    """Os três classificadores do T6b, nenhum a favorecer o autor com mais excertos."""
    if nome == "Regressão logística":
        return LogisticRegression(C=valor, max_iter=1000, class_weight="balanced")
    if nome == "SVM linear":
        return LinearSVC(C=valor, class_weight="balanced")
    return MultinomialNB(alpha=valor, fit_prior=False)  # fit_prior=False: os 5 autores à partida iguais


def metricas(verdadeiros, previstos, autores):
    """Exatidão, F1-macro e F1 de cada autor, numa linha da tabela."""
    linha = {"exatidão": accuracy_score(verdadeiros, previstos),
             "F1-macro": f1_score(verdadeiros, previstos, average="macro")}
    linha.update(zip(autores, f1_score(verdadeiros, previstos, average=None, labels=autores)))
    return linha


def passo2(df):
    X, y, obras = df["text"], df["author_key"], df["work_id"]
    autores = sorted(y.unique())
    linhas = ["Escolha do hiperparâmetro de cada classificador (F1-macro na validação por obra):"]

    print("passo 2 · baseline...", flush=True)
    previsoes = {"Baseline": prever_por_obra(DummyClassifier(strategy="most_frequent"), X, y, obras)}

    for nome, (parametro, valores) in GRELHA.items():
        print(f"passo 2 · {nome}...", flush=True)
        f1_por_valor, prev_por_valor = {}, {}
        for valor in valores:
            print(f"    {parametro}={valor}", flush=True)
            modelo = make_pipeline(tfidf_palavras(), classificador(nome, valor))
            prev_por_valor[valor] = prever_por_obra(modelo, X, y, obras)
            f1_por_valor[valor] = f1_score(y, prev_por_valor[valor], average="macro")
        melhor = max(f1_por_valor, key=f1_por_valor.get)
        tentativas = "   ".join(f"{parametro}={v}: {f:.3f}" for v, f in f1_por_valor.items())
        linhas.append(f"  {nome:<20} {tentativas}   -> escolhido {parametro}={melhor}")
        previsoes[f"{nome} ({parametro}={melhor})"] = prev_por_valor[melhor]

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
    guardar("classificacao_passo2.txt", linhas)


def main():
    df = carregar_desenvolvimento()
    passo1(df)
    passo2(df)


if __name__ == "__main__":
    main()
