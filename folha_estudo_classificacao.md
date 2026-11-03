# Classificação de autoria: folha de estudo completa

Esta folha junta tudo o que foi feito na parte da classificação, do passo 1 ao 5, e explica o teste final, que está preparado mas **ainda não foi corrido**. As folhas dos passos 1 e 2 têm mais pormenor sobre esses dois passos.

Ficheiros: [`classificacao.py`](classificacao.py) e os resultados de cada passo (`resultados_passo1.txt` a `resultados_passo5.txt`).
Dados: `corpus-v1`, 2829 excertos de desenvolvimento de 15 obras. **As 5 obras de teste não foram usadas em nada.**

## 1. A história em 6 frases (para a apresentação)

1. Com uma divisão aleatória, como nas aulas, o modelo acerta 99 %, mas está a reconhecer o livro (personagens, lugares) e não o autor. Por isso avaliamos sempre com a obra inteira de fora (passo 1).
2. O Eça tem 44 % dos excertos. Sem compensar isso, o modelo diz quase sempre «Eça», por isso usamos pesos por autor e o F1-macro (passo 1).
3. Com TF-IDF de palavras, o Naive Bayes (alpha = 0,01) é o melhor dos três classificadores do T6b: F1-macro de 0,755 (passo 2).
4. Com n-gramas de caracteres, a regressão logística e o SVM melhoram cerca de 0,09 e o SVM chega a 0,736, mas o Naive Bayes piora (passo 3).
5. Normalizar a ortografia quase não muda nada, e tirar os nomes próprios **melhora** os modelos: o SVM de caracteres sobe para 0,800. Os modelos não dependem dos nomes nem da grafia da edição (passo 4).
6. O SVM de caracteres é cerca de 12 vezes mais lento a treinar do que o Naive Bayes, mas continua a ser uma questão de segundos (passo 5).

## 2. Resultados de todos os passos (desenvolvimento, validação por obra)

| Passo | Modelo | F1-macro |
|---|---|---|
| 1 | Baseline (diz sempre «Eça») | 0,122 |
| 1 | TF-IDF palavras + regressão logística, sem pesos | 0,261 |
| 1 | O mesmo, com pesos | 0,592 |
| 1 | O mesmo, com divisão aleatória (enganador) | 0,988 |
| 2 | Palavras + regressão logística (C = 10) | 0,612 |
| 2 | Palavras + SVM linear (C = 1) | 0,636 |
| 2 | **Palavras + Naive Bayes (alpha = 0,01)** | **0,755** |
| 3 | Caracteres + regressão logística (C = 100) | 0,702 |
| 3 | **Caracteres + SVM linear (C = 100)** | **0,736** |
| 3 | Caracteres + Naive Bayes (alpha = 0,01) | 0,655 |
| 4 | Naive Bayes palavras, sem nomes próprios | 0,768 |
| 4 | **SVM caracteres, sem nomes próprios** | **0,800** |

## 3. Passo 3: n-gramas de caracteres

**O que muda:** em vez de palavras inteiras, o TF-IDF conta pedaços de 2 a 4 letras dentro de cada palavra: `TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=5)`. Por exemplo, «disse,» dá « d», «di», «dis», «iss», «sse», «se,»…
- Apanha terminações («-mente», «-ava», «-ção»), formas verbais preferidas e a pontuação colada às palavras, sem precisar que a palavra exata apareça no treino.
- É a representação mais usada em estilometria, e é a que a divisão de tarefas pede ao colega das representações («TF-IDF de palavras e n-gramas de caracteres»).
- `min_df=5` deixa de fora os n-gramas que aparecem em menos de 5 excertos. Ficam cerca de 35 000 atributos.

| Classificador | Palavras (passo 2) | Caracteres (passo 3) |
|---|---|---|
| Regressão logística | 0,612 | 0,702 |
| SVM linear | 0,636 | 0,736 |
| Naive Bayes | 0,755 | 0,655 |

O que os resultados dizem:
- Os caracteres ajudam a regressão logística e o SVM (+0,09 e +0,10) e prejudicam o Naive Bayes (−0,10). Uma hipótese: os n-gramas de caracteres sobrepõem-se (cada letra entra em vários), e isso choca com a suposição «ingénua» do NB de que os atributos são independentes. É só uma hipótese.
- Com caracteres, o C melhor é 100, mas entre 10 e 100 a diferença é mínima (0,734 contra 0,736 no SVM). O resultado não depende de afinar muito o C.
- No SVM de caracteres, o Eça (F1 0,92) e o Fialho (0,81) ficam muito bem. O Camilo continua o mais difícil (0,50): 168 excertos do Júlio Dinis são atribuídos ao Camilo.
- *A Brazileira de Prazins* (25 %) e *Lendas e Narrativas II* (42 %) continuam a ser as obras mais difíceis, agora com as duas representações.

**Mudança no código:** a função `prever_por_obra_varios` faz a validação por obra à mão. Em cada volta ajusta o TF-IDF uma só vez, só com as obras de treino, e treina os 12 classificadores da grelha com ele. Dá os mesmos resultados que o `cross_val_predict` (o passo 2 deu exatamente os mesmos números) e é muito mais rápido. Também mostra o que a validação cruzada faz por dentro: `for treino, teste in LeaveOneGroupOut().split(...)`.

## 4. Passo 4: robustez

Pega no melhor modelo de cada representação (Naive Bayes com palavras e SVM com caracteres) e repete a validação por obra com o texto alterado de duas formas:

| Modelo | Original (`text`) | Ortografia normalizada (`text_norm`) | Sem nomes próprios |
|---|---|---|---|
| Naive Bayes (palavras) | 0,755 | 0,748 | 0,768 |
| SVM linear (caracteres) | 0,736 | 0,744 | **0,800** |

**Ortografia normalizada.** O `text_norm` do Manuel aproxima a grafia antiga da atual («phrase» → «frase», «elle» → «ele»). As diferenças são menores do que 0,01. Logo, o modelo não está a reconhecer a grafia de cada edição, que era um dos riscos da nossa pergunta de investigação.

**Sem nomes próprios.** A função `tirar_nomes` troca por `NOME` todas as palavras com maiúscula que não começam frase (`NOME_PROPRIO`, uma expressão regular, como no T4 e no Colab §2). Foram trocadas 49 998 palavras, 4,2 % do total. As mais trocadas são «D.», «Deus», «Jorge», «S.», «Luiza», «Bertha», «Henrique» e «Lisboa».
- Os dois modelos **melhoram** sem nomes, e o SVM de caracteres sobe 0,064.
- A explicação mais simples: os nomes das personagens do treino nunca aparecem numa obra nova, por isso são ruído que atrapalha. Os modelos não estavam a «fazer batota» com os nomes.
- **Limitação:** a regra é simples. Também troca palavras que não são nomes («Deus», «Senhor») e deixa passar nomes no início da frase. Se o colega da extração de nomes fizer uma versão com o spaCy (T4/T5), a experiência deve ser repetida com ela, e os números podem mudar.

## 5. Passo 5: custo computacional

Cada finalista é treinado com os 2829 excertos de desenvolvimento e prevê os mesmos excertos. Os tempos dependem do computador, por isso o que interessa é a comparação entre os dois.

| Modelo | Treino | Previsão (por 1000 excertos) | Pico de memória no treino | Tamanho do modelo | Atributos |
|---|---|---|---|---|---|
| Naive Bayes (palavras) | 2,9 s | 0,26 s | 30 MB | 6,5 MB | 63 105 |
| SVM linear (caracteres) | 34,6 s | 2,6 s | 171 MB | 2,0 MB | 34 977 |

- O SVM de caracteres é cerca de 12 vezes mais lento a treinar e 10 vezes mais lento a prever, e usa quase 6 vezes mais memória. Gerar os n-gramas de caracteres é o que custa.
- Mesmo assim, são segundos. Para 20 livros nada disto é um problema, mas para milhões de documentos o NB seria muito mais barato.
- O ficheiro do NB é maior porque guarda uma probabilidade por palavra para cada autor (63 000 palavras × 5 autores).
- Como se mede: `time.perf_counter()` para os tempos, `tracemalloc` para o pico de memória e `pickle.dumps` para o tamanho do modelo guardado.

## 6. O teste final (preparado, **não corrido**)

**Modelo proposto:** SVM linear com n-gramas de caracteres (C = 100), sem nomes próprios, treinado com os 2829 excertos de desenvolvimento. Foi o melhor no desenvolvimento (0,800). Está fixado no topo do script (`MODELO_FINAL`, `VERSAO_FINAL`) **antes** de se olhar para o teste.

**Antes de correr, o grupo tem de aprovar este modelo.** Depois corre-se uma única vez, com todos:

```
python classificacao.py teste
```

O que sai em `reports/classificacao_teste.txt`:
- exatidão e F1-macro do modelo final e do baseline;
- **intervalo de 95 % do F1-macro por bootstrap**: reamostra os excertos de teste com reposição 1000 vezes, calcula o F1-macro em cada uma e fica com os percentis 2,5 e 97,5;
- F1 por autor, matriz de confusão e exatidão em cada uma das 5 obras de teste.

Sai também `reports/previsoes_teste.csv`, com cada excerto, o autor verdadeiro e o previsto. É daí que saem os ≥ 30 casos para a análise de falhas.

**Cuidados a escrever no artigo:**
1. O número do teste será provavelmente mais baixo do que 0,800, porque o modelo foi escolhido entre muitas comparações no desenvolvimento.
2. O intervalo do bootstrap é otimista: os excertos da mesma obra não são independentes, e há só uma obra de teste por autor. Uma obra «estranha» pode mudar muito o resultado.
3. Depois de ver o teste, não se muda o modelo. Se correr mal, explica-se porquê; não se escolhe outro.

O código foi verificado numa divisão **falsa** (5 obras de desenvolvimento a fazer de teste, sem tocar nas obras de teste reais) e funciona.

## 7. O que é das aulas e o que é extra

| Das aulas | Onde |
|---|---|
| TF-IDF, n-gramas | T4, T6b, Colab §5 e §6 |
| `make_pipeline`, regressão logística | Colab §8 |
| Naive Bayes, SVM, regressão logística | T6b |
| Suavização de Laplace (alpha do NB) | T4, Colab §6 |
| Matriz de confusão, precisão, recall, F1; exatidão engana com classes desequilibradas | T4, T6b |
| Expressões regulares (tirar nomes) | T4, Colab §2 |
| `train_test_split`, `accuracy_score` | Colab, desafio 7 |
| Variação linguística e normalização | T4, Colab §3 |

| Extra | Porque é preciso |
|---|---|
| Validação cruzada por obra (`LeaveOneGroupOut`) | O enunciado pede validação cruzada, e só por obra os números são honestos. |
| F1-macro, `DummyClassifier`, `class_weight`, `fit_prior=False` | O enunciado pede F1-macro e baseline, e o corpus é desequilibrado. |
| Escolha de um hiperparâmetro em 4 valores | O NB por omissão não funciona; a mesma oportunidade para os três. |
| n-gramas de caracteres (`analyzer="char_wb"`) | Previsto na divisão de tarefas; é só um parâmetro do `TfidfVectorizer`. |
| `tracemalloc`, `perf_counter`, `pickle` | O enunciado pede o custo computacional. |
| Bootstrap | O enunciado pede incerteza nos resultados de teste. |

## 8. Perguntas prováveis da professora

**Porque é que os n-gramas de caracteres funcionam melhor do que as palavras no SVM?**
Apanham pedaços de palavras (terminações, formas verbais, pontuação) que se repetem mesmo em obras com assuntos diferentes. As palavras inteiras dependem mais do assunto de cada livro.

**E porque é que o Naive Bayes piora com caracteres?**
A nossa hipótese é que os n-gramas de caracteres se sobrepõem muito, e o NB supõe que os atributos são independentes. Não o provámos.

**Tirar os nomes melhorou o modelo. Isso não é estranho?**
Não. Numa obra nova, as personagens são outras, por isso os nomes do treino não ajudam a reconhecer o autor e só acrescentam ruído. Isto mostra que o modelo não depende dos nomes.

**A regra para tirar nomes não apanha coisas que não são nomes?**
Apanha (por exemplo «Deus» e «Senhor») e falha nomes no início das frases. É uma primeira versão. Com a extração do spaCy do colega, a experiência repete-se.

**A normalização da ortografia mudou alguma coisa?**
Menos de 0,01 de F1-macro. Os modelos não estão a usar a grafia da edição para reconhecer o autor.

**Como escolheram o modelo final?**
O melhor F1-macro no desenvolvimento, fixado no código antes de abrir o teste e aprovado pelo grupo. O teste corre uma vez.

**O intervalo de confiança é fiável?**
É otimista, porque os excertos da mesma obra estão correlacionados e há só uma obra de teste por autor. Dizemos isso no artigo.

**Qual é o custo?**
O NB de palavras treina em 3 segundos; o SVM de caracteres em 35, com 6 vezes mais memória. Para este corpus as duas opções são baratas.

## 9. Como correr e fazer o commit

Os passos 1 e 2 já foram confirmados no teu computador. Para os novos:

```
python classificacao.py 3 4 5
```

- Aqui os passos 3 e 4 demoraram cerca de 20 minutos ao todo; no teu computador pode passar dos 30. Vai mostrando o progresso. Não o pares a meio.
- `python classificacao.py`, sem números, corre tudo de 1 a 5.
- Confirma que os números batem com esta folha (os tempos do passo 5 vão ser diferentes, o resto não).

Depois:

```
git pull
git add classificacao.py reports/classificacao_passo1.txt reports/classificacao_passo2.txt reports/classificacao_passo3.txt reports/classificacao_passo4.txt reports/classificacao_passo5.txt
git commit -m "Classificação: n-gramas de caracteres, robustez, custo e teste final preparado"
git push
```

**Não corras `python classificacao.py teste`.** Isso fica para o grupo, uma vez, até 30/11.

Linha para o registo de IA do Manuel: «03/11, classificação passos 3 a 5 e teste final preparado, Claude: código e folha de estudo; o grupo correu-o e confirmou os números».

## 10. O que fica para o grupo

1. **Aprovar o modelo final** (SVM de caracteres, sem nomes) antes de correr o teste.
2. **Combinar com o colega da extração de nomes** e repetir o passo 4 com a extração do spaCy, se ficar pronta antes do teste. Se o modelo final mudar por causa disso, tem de ser antes do teste.
3. **Correr o teste final juntos**, uma vez, e usar `previsoes_teste.csv` na análise de falhas.
