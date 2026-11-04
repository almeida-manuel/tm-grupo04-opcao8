# Classificação de autoria: folha de estudo

## Em 30 segundos

- **O que faz:** lê um pedaço de ~400 palavras e diz qual dos 5 autores o escreveu.
- **Melhor modelo:** SVM linear com pedaços de 2 a 4 letras, sem nomes próprios. **F1-macro 0,839**, e acerta o autor das **15 obras** inteiras por votação.
- **Como avaliámos:** cada obra é prevista por um modelo que nunca a viu. Com a divisão aleatória das aulas dava 0,99, mas era batota (o modelo reconhecia o livro).
- **O teste final está pronto, mas não foi corrido.** Corre uma vez, com o grupo.

Todos os números são de desenvolvimento (2829 excertos, 15 obras). As 5 obras de teste não foram usadas.

## A história em 6 passos

| Passo | O que fizemos | Resultado (F1-macro) |
|---|---|---|
| 1 | Baseline e regressão logística, como no Colab | Baseline 0,12 · com pesos por autor 0,59 · divisão aleatória 0,99 (enganador) |
| 2 | Os 3 classificadores do T6b com palavras | Naive Bayes 0,755 (o melhor) |
| 3 | Representações melhores: bigramas e pedaços de letras, com `sublinear_tf` | Naive Bayes com bigramas **0,809** · SVM com letras 0,763 |
| 4 | Robustez: ortografia normalizada e sem nomes | Ortografia: quase igual · Sem nomes: SVM com letras **0,839** |
| 5 | Custo | NB 7 s a treinar · SVM 63 s; os dois baratos |
| 6 | Explicabilidade: o que pesa em cada autor | Pontuação e grafia antiga no SVM; palavras de cada obra no NB |

Ficheiros: [`classificacao.py`](../classificacao.py) e, em `reports/`, `classificacao_passo1.txt` a `classificacao_passo6.txt` (o passo 3 em dois: `_palavras_bigramas` e `_caracteres`). Todos gerados de uma vez com a mesma versão do código, a 04-11. As folhas dos passos 1 e 2 têm mais pormenor.

---

## Passo 1 · Baseline e primeira avaliação honesta

- **Baseline:** dizer sempre «Eça» dá 44 % de exatidão e F1-macro de 0,12. A exatidão engana (T6b, «sempre não spam»).
- **Divisão por obra** (`LeaveOneGroupOut`): o modelo treina com 14 obras e prevê a 15.ª, 15 vezes. A divisão aleatória dá 0,99 porque há pedaços do mesmo livro no treino e no teste. É a «fuga de dados» do *Text Mining II*.
- **Pesos por autor** (`class_weight="balanced"`): o Eça tem 44 % dos excertos. Sem pesos o modelo diz quase sempre «Eça» (0,26); com pesos, 0,59.

## Passo 2 · Os três classificadores do T6b

Mesma representação (TF-IDF de palavras), um hiperparâmetro escolhido em 4 valores para cada um:

| Regressão logística | SVM linear | Naive Bayes |
|---|---|---|
| 0,612 | 0,636 | **0,755** |

O alpha do Naive Bayes é a **suavização de Laplace** das aulas. Com o valor por omissão (alpha = 1) o NB diz sempre «Eça»: com TF-IDF os valores são pequenos e o «+1» em 63 000 palavras apaga o texto real. Com alpha = 0,01 funciona.

## Passo 3 · Representações melhores

Duas mudanças, as duas da matéria:
- **Bigramas de palavras** (`ngram_range=(1, 2), min_df=2`), como no baseline do Colab 2: «o_conego», «padre_prior»…
- **Pedaços de 2 a 4 letras** (`analyzer="char_wb"`): apanham terminações, grafia e pontuação («d'um», «...», «oiro»).
- Nas duas, **`sublinear_tf=True`**: conta 1 + log(tf) em vez de tf, para uma palavra repetida 10 vezes não valer 10 vezes mais. É o mesmo «log» da fórmula do TF-IDF.

| | Regressão logística | SVM linear | Naive Bayes |
|---|---|---|---|
| Palavras (passo 2) | 0,612 | 0,636 | 0,755 |
| Palavras e bigramas | 0,687 | 0,697 | **0,809** |
| Pedaços de letras | 0,733 | **0,763** | 0,695 |

O Naive Bayes gosta de palavras; o SVM e a regressão logística gostam de letras. Uma hipótese para o NB piorar com letras: os pedaços sobrepõem-se e o NB supõe que os atributos são independentes.

**No código:** `prever_por_obra_varios` faz a validação por obra «à mão». Em cada volta ajusta o TF-IDF uma vez e treina os 12 classificadores com ele. Dá os mesmos números do `cross_val_predict` e é muito mais rápido.

## Passo 4 · Robustez

| Modelo | Original | Ortografia normalizada | Sem nomes |
|---|---|---|---|
| Naive Bayes (palavras e bigramas) | 0,809 · 14/15 obras | 0,801 · 14/15 | 0,797 · 14/15 |
| **SVM linear (letras)** | 0,763 · 14/15 | 0,765 · 14/15 | **0,839 · 15/15** |

«14/15 obras»: cada obra inteira vai para o autor mais previsto nos seus excertos (votação).

- **Ortografia normalizada** (`text_norm`): muda menos de 0,01. O modelo não está a reconhecer a grafia de cada edição.
  > **Em discussão no grupo (04-11):** esta conclusão não está provada. A normalização tira os apóstrofos e as consoantes dobradas, mas deixa outras pistas da edição (`-ct-` em «sancto», `í` em «ía», mais frequentes no Herculano) e transforma «d'um» em «dum» sem apagar a diferença. O passo 6 mostra o SVM a usar grafia antiga.
- **Sem nomes:** o SVM com letras sobe muito; o NB fica quase igual. Os nomes das personagens de outras obras não ajudam numa obra nova, só fazem ruído.

**Como se tiram os nomes** (`lista_nomes` e `tirar_nomes`, com expressões regulares como no T4 e no Colab):
1. Junta as palavras que aparecem com maiúscula **a meio da frase** pelo menos 2 vezes e **quase nunca em minúscula**. São 1545: Jorge, Deus, Luiza, Bertha, Lisboa…
2. Troca por `NOME` todas as vezes que aparecem, também no início da frase e depois de «D.».
3. Ficam de fora palavras comuns que às vezes levam maiúscula («Senhor», «Casa»), porque também aparecem muito em minúscula.

A primeira versão (só maiúsculas a meio da frase) deixava escapar nomes; foi o passo 6 que o mostrou. Se o colega da extração fizer uma lista com o spaCy, pode substituir esta.

## Passo 5 · Custo

| Modelo | Treino | Previsão (1000 excertos) | Memória no treino | Tamanho | Atributos |
|---|---|---|---|---|---|
| Naive Bayes (palavras e bigramas) | 7,1 s | 0,55 s | 161 MB | 16 MB | 155 602 |
| SVM linear (letras) | 63 s | 7,6 s | 171 MB | 2 MB | 34 977 |

Medido no computador do Manuel a 04-11 (`reports/classificacao_passo5.txt`). No do David, os tempos foram NB 11 s e SVM 34 s a treinar, e 0,7 s e 2,7 s a prever: os tempos dependem do computador, mas o SVM é sempre várias vezes mais lento (3 a 9 vezes a treinar). A memória, o tamanho e os atributos não mudam. Para 20 livros, os dois são baratos. Medido com `time.perf_counter`, `tracemalloc` e `pickle`. Os 6 passos completos demoraram 30 minutos.

## Passo 6 · O que pesa em cada autor (explicabilidade, *Text Mining II*)

Os atributos com mais peso, depois de treinar com todos os excertos sem nomes:

| Autor | SVM com letras (estilo) | Naive Bayes com palavras (assunto) |
|---|---|---|
| Eça | `...`, `!`, `d'um`, `:` | conego, titi, snr, parocho |
| Camilo | `sah` (sahir), `18` (datas), `pai` | corregedor, vigario, ex.ª, ferrador |
| Júlio Dinis | `'est`, `'ell`, `d'es` (apóstrofos) | herbanario, morgadinha, baroneza |
| Fialho | `oiro`, `bocc`, `marq` | esculptor, marçano, atelier |
| Herculano | `dell`, `daqu`, `sanct`, `-lo` | godos, lagrymas, juncto, infiéis |

- O **SVM** apanha **estilo**: pontuação (reticências e exclamações no Eça), contrações com apóstrofo (Júlio Dinis) e grafia antiga (Herculano).
- O **NB** apanha sobretudo o **assunto** de cada obra (cónegos, corregedores, godos). Isso explica porque perde para o SVM quando se tiram os nomes.
- Foi por aqui que vimos que a primeira regra para tirar nomes falhava: no NB apareciam «alexandre», «simão» e «bertha».

## O modelo final e o teste

**Modelo:** SVM linear, pedaços de 2 a 4 letras com `sublinear_tf`, C = 1, sem nomes, treinado com os 2829 excertos. Está fixado no código (`MODELO_FINAL`, `VERSAO_FINAL`) antes de se ver o teste.

**O grupo tem de o aprovar.** Depois, uma vez, com todos:

```
python classificacao.py teste
```

O que sai em `reports/classificacao_teste.txt`:
- o F1-macro e a exatidão do modelo e do baseline;
- o intervalo de 95 % por **bootstrap** (1000 reamostragens dos excertos);
- o F1 por autor e a matriz de confusão;
- em cada obra, a exatidão e o autor escolhido por votação.

Sai também `reports/previsoes_teste.csv`, a base da análise de falhas.

**Cuidados para o artigo:**
1. O teste deve dar menos do que 0,839, porque escolhemos o modelo entre muitas comparações.
2. O bootstrap é otimista: excertos da mesma obra parecem-se, e há só uma obra de teste por autor.
3. Depois de ver o teste, não se muda o modelo.

O código do teste foi experimentado só numa divisão falsa (5 obras de desenvolvimento a fazer de teste).

## Perguntas prováveis da professora

**Porque não usaram a divisão aleatória das aulas?** Dá 0,99 porque o modelo reconhece o livro, não o autor. Por obra é o número honesto.

**Porque o F1-macro e não a exatidão?** Dizer sempre «Eça» já dá 44 %. O F1-macro dá o mesmo peso aos 5 autores.

**Porque é que o NB com os valores por omissão falha?** A suavização de Laplace (+1) apaga os valores pequenos do TF-IDF. Com alpha = 0,01 funciona.

**O que faz o `sublinear_tf`?** Usa 1 + log(tf): uma palavra repetida muitas vezes num excerto não domina.

**Tirar os nomes melhorou. Não é estranho?** Não. Numa obra nova as personagens são outras, por isso os nomes do treino só fazem ruído.

**Como sabem que o modelo apanha estilo?** Pelos pesos do passo 6: no SVM pesam pontuação, apóstrofos e grafia antiga, e não nomes nem assuntos. E normalizar a ortografia quase não muda nada. *(Resposta em discussão no grupo: apóstrofos e grafia antiga podem ser da edição e não do autor; ver o passo 4.)*

**Como escolheram o modelo final?** O melhor F1-macro no desenvolvimento, fixado antes de abrir o teste e aprovado pelo grupo.

**O intervalo de confiança é fiável?** É otimista, pelas razões acima. Dizemos isso no artigo.

## O que é das aulas e o que é extra

**Das aulas:** TF-IDF e n-gramas (T4, T6b, Colab §5, Colab 2), `make_pipeline` e regressão logística (Colab §8), NB, SVM e regressão logística (T6b), suavização de Laplace (T4), matriz de confusão, precisão, recall e F1 (T4, T6b), expressões regulares (T4, Colab §2), fuga de dados, F1 macro e por classe, pesos por termo e tabela de erros (*Text Mining II*).

**Extra, e porquê:** validação por obra (o enunciado pede validação cruzada), `DummyClassifier` e F1-macro (pedidos no enunciado), `class_weight`/`fit_prior=False` (corpus desequilibrado), grelha de 4 valores (o NB por omissão não funciona), `char_wb` e `sublinear_tf` (um parâmetro do `TfidfVectorizer` cada), `tracemalloc` e `pickle` (custo pedido), bootstrap (incerteza pedida).

## Como correr e fazer o commit

```
python classificacao.py
```

- Corre os passos 1 a 6. Aqui demorou cerca de 30 minutos; no teu computador pode chegar a 45. Vai mostrando o progresso. Não o pares.
- Os passos 1 e 2 dão os mesmos números de antes. Confirma os outros com esta folha (os tempos do passo 5 mudam, o resto não).
- `python classificacao.py 4 6` corre só os passos que escolheres.

Depois:

```
git pull
git add classificacao.py reports/classificacao_passo*.txt
git commit -m "Classificação: representações melhores, robustez, custo, explicabilidade e teste final preparado"
git push
```

**Não corras `python classificacao.py teste`.**

Uso de IA nesta tarefa: registado no registo de IA do grupo (03-11 e 04-11).
