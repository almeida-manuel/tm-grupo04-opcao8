# Classificação de autoria: folha de estudo

> **Corpus inicial (20 obras, 5 autores), resultados de 18 e 19-11.** Os relatórios estão em
> `reports/corpus_inicial/`. O corpus atual tem 121 obras de 19 autores; esta folha será atualizada quando a
> classificação correr nele (versão principal sem acentos, validação a 5 grupos por obra).

## Em 30 segundos

- **O que faz:** lê um pedaço de ~400 palavras e diz qual dos 5 autores o escreveu.
- **Texto usado:** ortografia normalizada e nomes próprios trocados por `ZZZ` (decisão do grupo, 18-11). O modelo tem de reconhecer o autor, não a grafia da edição nem as personagens.
- **Melhor modelo:** SVM linear com pedaços de 2 a 4 letras. **F1-macro 0,827** [0,756; 0,893].
- **Representação alternativa:** embeddings do BERTimbau, **0,823** [0,744; 0,894]. Praticamente empatados, mas o BERT é centenas de vezes mais caro.
- **Resiste às pistas (passo 4):** tirar os nomes sobe as letras de 0,763 para 0,841; tirar a grafia da edição custa 0,014; tirar os acentos não muda quase nada.
- **Como avaliámos:** cada obra é prevista por um modelo que nunca a viu. Com a divisão aleatória das aulas dava 0,99, mas era batota (o modelo reconhecia o livro).
- **O teste final está preparado, bloqueado no código e não foi corrido.** Corre uma vez, com o grupo, depois de aprovado.

Todos os números são de desenvolvimento (2829 excertos, 15 obras). As 5 obras de teste não foram usadas. Entre parênteses retos, o intervalo de 95 % (ver «Incerteza»).

## A história em 7 passos

| Passo | O que fizemos | Resultado (F1-macro) |
|---|---|---|
| 1 | Baseline e regressão logística no texto original, como no Colab | Baseline 0,12 · com pesos por autor 0,59 · divisão aleatória 0,99 (enganador) |
| 2 | Os 3 classificadores do T6b com palavras | Naive Bayes 0,767 |
| 3 | Mais representações: bigramas, pedaços de letras e só palavras funcionais | **SVM com letras 0,827** · NB com bigramas 0,794 · palavras funcionais 0,551 |
| 4 | Ablação: as 5 versões do texto | Letras: original 0,763 · **sem nomes 0,841** · principal 0,827 · sem acentos 0,824 |
| 5 | Custo | Letras: 7 s a treinar · BERT: 774 s por 1000 excertos só para os vetores |
| 6 | Explicabilidade: o que pesa em cada autor | Pontuação e grafia nas letras; «houvera», «vos», «você» nas palavras funcionais |
| 7 | Embeddings do BERTimbau | SVM 0,823 |

Ficheiros: [`classificacao.py`](../classificacao.py), [`embeddings.py`](../embeddings.py) e, em `reports/corpus_inicial/`, `classificacao_passo1.txt` a `classificacao_passo7_embeddings.txt` (o passo 3 em três: `_palavras_bigramas`, `_caracteres` e `_funcionais`). Os passos 2, 3, 5, 6 e 7 foram gerados a 18-11 e o passo 4 a 19-11, todos com o código atual.

---

## As decisões do grupo (18-11) e porquê

1. **Texto principal = normalizado e sem nomes, sempre.** As edições do corpus vão de 1858 a 1922, de editores diferentes. Uma biblioteca recebe textos de qualquer edição, por isso o modelo tem de reconhecer o autor e não a tipografia. O texto original fica na ablação (passo 4).
2. **Marcas da edição medidas, sem mexer no corpus.** A normalização não apaga tudo: no Herculano, o «í» (sería, sabía, ía) é o atributo mais forte do SVM. Regras novas estragariam palavras certas (saía, ruído), por isso o passo 4 tem uma versão **sem acentos**, e o passo 3 uma representação **só com palavras funcionais**.
3. **Contrações ficam como estão** (`\w+`). Com o texto normalizado, «d'elle» já é «dele».
4. **Grelha de C de 0,01 a 1000** (era 0,1 a 100), para o melhor valor não ficar na ponta.
5. **Marcador `ZZZ`** em vez de `NOME`: o TF-IDF passa tudo a minúsculas e «NOME» confundia-se com a palavra «nome».
6. **Teste só depois dos embeddings**, com os modelos a testar fixados antes.

## Passo 1 · Baseline e primeira avaliação honesta

Este passo usa o texto original de propósito: mostra o efeito da forma de avaliar, a partir do pipeline das aulas.

- **Baseline:** dizer sempre «Eça» dá 44 % de exatidão e F1-macro de 0,12. A exatidão engana (T6b, «sempre não spam»).
- **Divisão por obra** (`LeaveOneGroupOut`): o modelo treina com 14 obras e prevê a 15.ª, 15 vezes. A divisão aleatória dá 0,99 porque há pedaços do mesmo livro no treino e no teste. É a «fuga de dados» do *Text Mining II*.
- **Pesos por autor** (`class_weight="balanced"`): o Eça tem 44 % dos excertos. Sem pesos o modelo diz quase sempre «Eça» (0,26); com pesos, 0,59.

## Passos 2 e 3 · Os três classificadores com quatro representações

Para cada representação, cada classificador escolhe o seu hiperparâmetro na validação por obra (C da regressão logística e do SVM de 0,01 a 1000; alpha do Naive Bayes de 1 a 0,001).

| | Regressão logística | SVM linear | Naive Bayes |
|---|---|---|---|
| Palavras (passo 2) | 0,726 | 0,760 | **0,767** |
| Palavras e bigramas | 0,732 | 0,746 | **0,794** |
| Pedaços de 2 a 4 letras | 0,812 | **0,827** | 0,731 |
| Só palavras funcionais | 0,548 | **0,551** | 0,409 |

- **Bigramas** (`ngram_range=(1, 2), min_df=2`), como no baseline do Colab 2: «o_conego», «padre_prior»…
- **Pedaços de letras** (`analyzer="char_wb"`): apanham terminações, grafia e pontuação («...», «oiro», «-lo»).
- **Palavras funcionais:** só as 207 palavras da lista de stopwords do NLTK (artigos, preposições, pronomes, conjunções), a mesma do pré-processamento. É a estilometria clássica: quase não dependem do assunto nem dos nomes. Dão 0,551, quatro vezes o baseline: há estilo nelas, mas não chega.
- **`sublinear_tf=True`** nos bigramas, nas letras e nas funcionais: conta 1 + log(tf), para uma palavra repetida 10 vezes não valer 10 vezes mais.
- O alpha do Naive Bayes é a **suavização de Laplace** das aulas. Com alpha = 1, o NB diz sempre «Eça»: com TF-IDF os valores são pequenos e o «+1» apaga o texto real.
- O NB gosta de palavras; o SVM e a regressão logística gostam de letras. Hipótese: os pedaços de letras sobrepõem-se e o NB supõe que os atributos são independentes.

**No código:** `prever_por_obra_varios` faz a validação por obra «à mão». Em cada volta ajusta o TF-IDF uma vez e treina todos os classificadores com ele. Dá os mesmos números do `cross_val_predict` e é muito mais rápido.

## Incerteza (intervalos de 95 %)

- **No desenvolvimento, reamostram-se obras, não excertos** (`intervalo_por_obra`). Os excertos da mesma obra parecem-se, por isso o que varia de facto é que obras calharam no corpus. Em cada uma de 1000 repetições sorteiam-se, com reposição, as obras de cada autor (os 5 autores estão sempre presentes) e calcula-se o F1-macro.
- Os intervalos são largos (cerca de ±0,07): com 2 ou 3 obras por autor, uma obra difícil (*A Brazileira de Prazins*, *Lendas e Narrativas II*) pesa muito. A diferença entre letras (0,827) e embeddings (0,823) está muito dentro do intervalo: **empatados**.
- **No teste**, há uma obra por autor, por isso reamostram-se os excertos (`intervalos_bootstrap`), para a exatidão, o F1-macro e o F1 de cada autor. É otimista e dizemos isso no artigo.

## Passo 4 · Ablação: o modelo resiste sem nomes, sem a grafia e sem acentos?

Os finalistas (NB com bigramas, SVM com letras, SVM com embeddings) com 5 versões do mesmo texto:

| Versão | O que muda |
|---|---|
| original | o texto da edição |
| normalizada | ortografia atualizada (elle → ele) |
| sem nomes | personagens e lugares trocados por `ZZZ` |
| normalizada sem nomes | as duas (a versão principal) |
| normalizada sem nomes nem acentos | também sem acentos, til e cedilha (sería → seria) |

Se o resultado se aguentar sem nomes, sem a grafia e sem os acentos, o modelo apanha estilo e não atalhos. É a segunda metade da pergunta de investigação. As palavras funcionais ficam de fora: a lista está na grafia atual e com acentos.

**Resultados** (F1-macro · obras inteiras certas por votação; os intervalos estão no relatório e andam por ±0,07):

| Versão | NB (bigramas) | SVM (letras) | SVM (embeddings) |
|---|---|---|---|
| original | **0,809** · 14/15 | 0,763 · 14/15 | 0,810 · 15/15 |
| normalizada | 0,801 · 14/15 | 0,765 · 14/15 | 0,799 · 15/15 |
| sem nomes | 0,799 · 14/15 | **0,841** · 15/15 | **0,832** · 15/15 |
| normalizada sem nomes (**principal**) | 0,794 · 14/15 | 0,827 · 15/15 | 0,823 · 15/15 |
| normalizada sem nomes nem acentos | 0,795 · 14/15 | 0,824 · 15/15 | 0,826 · 15/15 |

O que se lê:
- **Os nomes atrapalham as letras e o BERT.** Tirá-los sobe as letras de 0,763 para 0,841 (e de 14 para 15 obras certas) e o BERT de 0,810 para 0,832. Hipótese: numa obra nova as personagens são outras, por isso os nomes aprendidos não servem e os novos são ruído.
- **O NB quase não muda** (0,794 a 0,809, sempre 14/15). Apanha sobretudo o assunto (passo 6), e com nomes dá só mais 0,01.
- **A grafia da edição vale pouco.** Depois de tirar os nomes, normalizar custa 0,014 nas letras e 0,009 no BERT. É o valor do atalho que decidimos não usar.
- **Os acentos não seguram o resultado.** Sem acentos, til e cedilha, as letras dão 0,824 (contra 0,827) e o BERT 0,826 (contra 0,823). A suspeita do «í» do Herculano (passo 6) não se confirma no F1-macro.
- **Cuidado:** as diferenças são pequenas ao lado dos intervalos. Só a dos nomes nas letras (+0,078) é do mesmo tamanho; o resto é «quase igual».
- **A versão principal não é a que dá mais** (sem nomes, sem normalizar, dá 0,841), mas a decisão 1 mantém-se: os 0,014 a mais vêm da grafia da edição. Na versão principal, o melhor continua a ser o SVM com letras, por isso os `MODELOS_TESTE` não mudam.

**Resposta à 2.ª metade da pergunta (no desenvolvimento):** a atribuição resiste à remoção dos nomes (até melhora) e da ortografia da edição (perde cerca de 0,01).

Demorou 2 h 20 min a 19-11 (`python classificacao.py 4`), quase tudo a calcular os vetores do BERT das outras 4 versões. Ficaram guardados, por isso voltar a correr é muito mais rápido.

**Como se tiram os nomes** (`lista_nomes` e `tirar_nomes`, com expressões regulares como no T4 e no Colab):
1. Junta as palavras que aparecem com maiúscula **a meio da frase** pelo menos 2 vezes e **quase nunca em minúscula**: Jorge, Deus, Luiza, Bertha, Lisboa…
2. Troca por `ZZZ` todas as vezes que aparecem, também no início da frase e depois de «D.».
3. Ficam de fora palavras comuns que às vezes levam maiúscula («Senhor», «Casa»).

**Limitação:** escapam os nomes que também são palavras comuns, porque aparecem muito em minúscula: «S. Joaneira», «D. Victoria», «padre Rocha», «cónego Dias», «amigo Flores» (viu-se no passo 6). A extração de entidades do Carlos pode medir quantos escapam.

## Passo 5 · Custo

| Modelo | Treino | Previsão (1000 excertos) | Memória no treino | Tamanho | Atributos |
|---|---|---|---|---|---|
| Naive Bayes (bigramas) | 2,1 s | 0,55 s | 156 MB | 15,7 MB | 149 741 |
| **SVM (letras)** | 7,2 s | 2,0 s | 164 MB | 1,9 MB | 32 296 |
| SVM (palavras funcionais) | 0,6 s | 0,18 s | 3 MB | < 0,1 MB | 207 |
| SVM (embeddings) | 1,5 s | 0,01 s | 28 MB | 0,1 MB | 768 |

- A linha dos embeddings só conta o classificador. **Calcular os vetores com o BERTimbau custa 774 s por 1000 excertos** e o modelo ocupa 436 MB. Os vetores das letras fazem-se em 2 s.
- **Conclusão para a biblioteca:** as letras dão o mesmo resultado que o BERT, centenas de vezes mais baratas e sem GPU.
- Medido no computador do Manuel a 18-11, sem outros programas a correr. O tempo mede-se com o `tracemalloc` desligado: ligado, tornava o treino cerca de 3 vezes mais lento (era o que inflacionava os tempos da versão de 04-11). A memória mede-se num segundo treino.

## Passo 6 · O que pesa em cada autor (explicabilidade, *Text Mining II*)

Os atributos com mais peso, depois de treinar com os 2829 excertos (texto principal):

| Autor | SVM com letras | SVM com palavras funcionais | NB com bigramas (assunto) |
|---|---|---|---|
| Eça | `...`, `!`, `:`, `dum` | com, mas, muito, depois, eu | conego, titi, joaneira |
| Camilo | `18`, `_1` (datas), `sah` | de, que, quando, você | corregedor, vigario, vila_cova |
| Júlio Dinis | `act`, `morg`, `_vae` | que, mais, não, isso | herbanario, casa_mourisca |
| Fialho | `oiro`, `marq`, `pequ` | de, sem, mesmo, numa | esculptor, marçano, atelier |
| Herculano | `í`, `ía`, `anct`, `dous` | fora, vos, houvera, houveram | padre_prior, godos |

- O **SVM com letras** apanha estilo (pontuação no Eça, datas no Camilo, «oiro» no Fialho), mas no Herculano o atributo mais forte é o **«í»**, que pode ser da edição. Por isso o passo 4 tem a versão sem acentos, e nela o F1-macro quase não muda (0,824 contra 0,827).
- As **palavras funcionais** dão o estilo mais «puro»: o mais-que-perfeito «houvera» e o «vos» no Herculano, o «você» no Camilo.
- O **NB com bigramas** apanha sobretudo o **assunto** de cada obra (cónegos, corregedores, godos), que não ajuda numa obra nova.

## Passo 7 · Embeddings do BERTimbau (a representação alternativa)

- **O que é:** cada excerto passa a um vetor de 768 números, a média dos vetores das palavras na última camada do BERTimbau (Souza et al., 2020, na bibliografia do enunciado), sem afinação nenhuma. Depois, regressão logística e SVM, com a mesma validação por obra.
- **Porquê um BERT simples e não um modelo de frases:** os modelos de frases são treinados para dar o mesmo vetor a paráfrases, ou seja, para ignorar a forma, que é o estilo.
- **Pedaços:** o BERT só lê 512 pedaços de palavra. Cada excerto é partido em pedaços iguais de no máximo 200 palavras e faz-se a média. Nenhum dos 8192 pedaços passa dos 512 (numa amostra, o maior tinha 346).
- **Normalização dos atributos** (`StandardScaler`): cada dimensão fica com média 0 e desvio 1, com a escala aprendida só nas obras de treino de cada volta.
- **Grelha própria de C** (0,0001 a 10): os vetores normalizados são muito maiores do que os do TF-IDF, por isso o C certo é muito menor. Com a grelha do TF-IDF, o SVM ficava na ponta (C = 0,01); com esta, o melhor é C = 0,001, no meio.
- **Resultado:** SVM 0,823 [0,744; 0,894]; regressão logística 0,793. O BERT acerta mais no **Camilo** (F1 0,763 contra 0,648 das letras) e menos no **Herculano** (0,659 contra 0,819).
- Os vetores ficam guardados em `data/processed/embeddings/` (fora do repositório). A 1.ª vez demorou 43 minutos para os 2829 excertos.

## O teste final (preparado, bloqueado e não corrido)

**Modelos fixados antes de abrir o teste** (`MODELOS_TESTE`):
1. **Principal:** SVM linear com letras, C = 1. É o melhor F1-macro no desenvolvimento na versão principal (a regra que o grupo fixou).
2. Comparação: SVM com embeddings, C = 0,001.
3. Comparação: SVM com palavras funcionais, C = 1.

Todos treinados com os 2829 excertos de desenvolvimento, no texto principal. **O grupo tem de aprovar a lista**; depois alguém põe `TESTE_APROVADO = True` no `classificacao.py` e corre, uma vez, com todos:

```
python classificacao.py teste
```

Sem isso, o comando recusa-se a correr. O que sai em `reports/classificacao_teste.txt`, para cada modelo:
- exatidão, F1-macro e F1 de cada autor, cada um com o intervalo de 95 %;
- o baseline, o relatório por autor e a matriz de confusão;
- em cada obra, a exatidão e o autor escolhido por votação.

Sai também `reports/previsoes_teste.csv` (o autor previsto por cada modelo, excerto a excerto), a base da análise das 30 falhas.

**Cuidados para o artigo:**
1. O teste deve dar menos do que 0,827, porque escolhemos o modelo entre muitas comparações.
2. Os intervalos do teste são otimistas: excertos da mesma obra parecem-se, e há uma só obra de teste por autor.
3. Depois de ver o teste, não se muda o modelo.

## Perguntas prováveis da professora

**Porque não usaram a divisão aleatória das aulas?** Dá 0,99 porque o modelo reconhece o livro, não o autor. Por obra é o número honesto.

**Porque o F1-macro e não a exatidão?** Dizer sempre «Eça» já dá 44 %. O F1-macro dá o mesmo peso aos 5 autores.

**Porque usam o texto normalizado, se sem normalizar dava mais (0,841 contra 0,827)?** Porque a pergunta é se o modelo reconhece o autor. Os 0,014 a mais vêm da grafia da edição (elle, sería), que é um atalho: uma biblioteca recebe textos de qualquer edição. As outras versões ficam na ablação para se ver quanto valem.

**Porque é que tirar os nomes melhora?** Numa obra nova as personagens são outras: os nomes aprendidos não servem e os novos são ruído. Nas letras, o F1 sobe de 0,763 para 0,841.

**Como sabem que o modelo apanha estilo?** Pelo passo 6 (pontuação, datas, «oiro»; palavras funcionais com sinal real) e pelo passo 4: sem nomes o F1 sobe, sem a grafia da edição perde 0,014 e sem acentos fica quase igual. Se o modelo dependesse dos atalhos, cairia.

**O BERT é melhor do que o TF-IDF?** Não: 0,823 contra 0,827, empatados dentro da incerteza. Erra em autores diferentes (melhor no Camilo, pior no Herculano) e é centenas de vezes mais caro.

**Porque é que o C dos embeddings é tão pequeno?** Os vetores normalizados têm comprimento perto de 28 (raiz de 768) e os do TF-IDF têm 1. Com vetores maiores, a mesma regularização precisa de um C menor.

**Porque é que o NB com os valores por omissão falha?** A suavização de Laplace (+1) apaga os valores pequenos do TF-IDF. Com alpha = 0,01 funciona.

**O intervalo de confiança é fiável?** No desenvolvimento reamostramos obras, o que é honesto mas largo. No teste só podemos reamostrar excertos, o que é otimista. Dizemos isso no artigo.

**Como escolheram o modelo final?** Com uma regra fixada antes: o melhor F1-macro no desenvolvimento, na versão principal. Fixado no código antes de abrir o teste e aprovado pelo grupo.

## O que é das aulas e o que é extra

**Das aulas:** TF-IDF e n-gramas (T4, T6b, Colab §5, Colab 2), `make_pipeline` e regressão logística (Colab §8), NB, SVM e regressão logística (T6b), suavização de Laplace (T4), stopwords (T4), BERT e embeddings (T4, T5, T6b II), matriz de confusão, precisão, recall e F1 (T4, T6b), expressões regulares (T4, Colab §2), fuga de dados, F1 macro e por classe, pesos por termo e tabela de erros (*Text Mining II*).

**Extra, e porquê:** validação por obra (o enunciado pede validação cruzada), `DummyClassifier` e F1-macro (pedidos no enunciado), `class_weight`/`fit_prior=False` (corpus desequilibrado), grelha de hiperparâmetros (o NB por omissão não funciona), `char_wb` e `sublinear_tf` (um parâmetro do `TfidfVectorizer` cada), `StandardScaler` (as dimensões dos embeddings têm escalas muito diferentes), `tracemalloc` e `pickle` (custo pedido), bootstrap por obra e por excertos (incerteza pedida).

## Como correr

```
python classificacao.py            # passos 1 a 7
python classificacao.py 2 3 5 6 7  # sem o passo 4, o mais demorado
```

- Na 1.ª vez, os embeddings descarregam o BERTimbau (cerca de 450 MB) e calculam os vetores (cerca de 45 minutos). Depois ficam guardados.
- Tempos aproximados no computador do Manuel: passos 2 e 3 cerca de 30 minutos; passo 4 2 h 20 min na 1.ª vez (depois, com os vetores guardados, muito menos); passos 5 e 6 poucos minutos; passo 7 cerca de 10 minutos (com os vetores já calculados).
- Os números são sempre os mesmos (sementes fixadas). Só os tempos do passo 5 mudam de computador para computador.

**Não corras `python classificacao.py teste`** até o grupo aprovar.

Uso de IA nesta tarefa: registado no registo de IA do grupo (03-11, 04-11, 18-11 e 19-11).
