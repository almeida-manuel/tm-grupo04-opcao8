# Folha de defesa: apresentação e perguntas

Para o grupo estudar antes da apresentação (semana de 07-12-2026: 15 min + 5 min de perguntas, **todos os
elementos falam**, demonstração num documento novo indicado pelo docente e pelo menos um caso de falha).

Os números são do **desenvolvimento** (validação cruzada por obra, versão principal do texto), tirados dos
relatórios em `reports/`. Os do **teste final** (corrido uma única vez a 05-12-2026, depois de os modelos
terem sido aprovados) vêm de `reports/classificacao_teste.txt` e `reports/falhas_teste.txt`.
Rascunho de 05-12-2026 escrito com o Claude Code a partir do código e dos relatórios; a rever pelo grupo.

Regra de ouro nas perguntas: **responder com o que fizemos e com o número**; se não sabemos, dizer «não
medimos isso» e o que faríamos. Nunca inventar.

---

## 1. A resposta em 30 segundos

> Quisemos saber que características de estilo permitem atribuir um excerto de uma obra **nunca vista** ao
> autor certo, entre 19 autores portugueses e brasileiros do séc. XIX e início do XX, e se isso resiste a
> tirar os nomes das personagens e as marcas da ortografia da edição. Dividimos sempre **por obra**. O melhor
> modelo, um SVM linear com n-gramas de caracteres, tem F1-macro de 0,765 no desenvolvimento e acerta 99 das
> 104 obras por votação; o BERTimbau fica perto (0,753; 102 obras). Tirar os nomes e as marcas da edição
> **não piora: melhora** (0,647 → 0,765). No teste, avaliado uma única vez, o modelo principal tem F1-macro
> **0,853** e acerta **18 das 19 obras**; o BERTimbau tem 0,846 e acerta as 19.

## 2. Números a saber de cor

| O quê | Valor |
|---|---|
| Corpus | 123 obras, 19 autores (9 PT, 10 BR), 17 124 excertos, 1844–1922 |
| Divisão | desenvolvimento 104 obras / 13 928 excertos; teste 19 obras (1 por autor, sorteada) / 3 196 |
| Fontes | 74 obras do Projeto Gutenberg, 49 do Wikisource |
| Excertos | ~400 palavras (mediana 417), seguidos e sem sobreposição |
| Desequilíbrio | Camilo 2 124 excertos (15,2 %) vs Pinheiro Chagas 144 (1,0 %) |
| Zipf | declive −1,02 (5 000 formas mais frequentes); 10 palavras = 24 % dos tokens |
| Baseline (autor mais frequente) | exatidão 0,152, **F1-macro 0,014** |
| Divisão aleatória vs por obra (passo 1) | F1-macro **0,966 vs 0,421** |
| Modelo principal: SVM, caracteres, C=1 | **F1-macro 0,765 [0,736; 0,790]**, exatidão 0,878, **99/104 obras** |
| BERTimbau + SVM, C=0,01 | 0,753 [0,724; 0,781], exatidão 0,849, **102/104 obras** |
| Palavras (+ bigramas), SVM | 0,646 |
| Só palavras funcionais, SVM | 0,342 (24 vezes a baseline) |
| Ablação, caracteres | original 0,647 → normalizada 0,656 → sem nomes 0,727 → normalizada sem nomes 0,739 → **principal 0,765** |
| País certo (PT/BR) | 97,3 % dos excertos |
| Fonte maioritária vs minoritária | 0,804 vs 0,807 (média de 10 autores) |
| Custo, SVM de caracteres (passo 5, portátil i7-1165G7, 16 GB, sem GPU) | treino 47 s com 13 928 excertos; previsão 2,1 s por 1 000; pico 741 MB; modelo 6,7 MB; 39 536 atributos |
| Custo, BERTimbau | vetores: ~57 s por 1 000 excertos na GPU (T4), 883 s (~15 min) por 1 000 na CPU; modelo 436 MB; o SVM por cima: treino 43 s, previsão 0,01 s por 1 000 |
| Teste final, caracteres (principal) | **F1-macro 0,853 [0,838; 0,867]**, exatidão 0,888, **18/19 obras** (falha *A Normalista*, Caminha → Aluísio) |
| Teste final, BERTimbau | 0,846 [0,830; 0,859], exatidão 0,872, **19/19 obras** |
| Teste final, palavras funcionais | 0,422 [0,405; 0,438], 18/19 obras (falha *Cinco Minutos*, Alencar → Macedo) |
| Teste final, baseline | 0,004 (o autor mais frequente do desenvolvimento, Camilo, só tem 3,6 % do teste) |
| Teste, país certo | 97,6 % dos excertos (caracteres); 96,3 % (BERTimbau) |
| Extração, regra do `ZZZ` (100 excertos anotados) | **F1 0,834 [0,805; 0,861]**, precisão 0,928, revocação 0,757 (escapa um quarto dos nomes) |
| Extração, spaCy (PER + LOC) | **F1 0,769 [0,737; 0,799]**, precisão 0,666, revocação 0,910; pessoas 0,698, lugares 0,505 |
| Concordância entre anotadores | **0,930** nos nomes entre duas pessoas (6 excertos); 0,957 com a pré-anotação revista (outros 6) |

## 3. Proposta de divisão da apresentação (15 min)

| Tempo | Parte | Quem (proposta) |
|---|---|---|
| 1 min | Cenário (a biblioteca), pergunta, critérios de resposta | Manuel |
| 2 min | Corpus: fontes, critérios, licença, divisão por obra, Zipf | Manuel |
| 1,5 min | Pré-processamento: decisões e efeito no vocabulário | Manuel |
| 3,5 min | Classificação, ablação, teste final | David |
| 1,5 min | Clustering | Domingos |
| 1,5 min | Extração de informação e análise de falhas | Carlos |
| 1 min | Ética, limitações, uso de IA | Carlos |
| 3 min | Demonstração (documento do docente + uma falha) | Manuel |

Cada um responde primeiro às perguntas da sua parte, mas **todos têm de saber a secção 4.1 a 4.4**.

---

## 4. Perguntas prováveis e respostas

### 4.1 Pergunta e desenho

**Qual é a pergunta? Como sabem se foi respondida?**
Que características estilométricas atribuem um excerto de uma obra nunca vista ao autor certo, e até que
ponto isso resiste à remoção dos nomes e da ortografia da edição. Antes de ver resultados fixámos quatro
critérios (introdução do artigo): F1-macro no teste muito acima da baseline; obras atribuídas por votação;
efeito da ablação menor do que a incerteza; obras da fonte minoritária bem atribuídas.

**Porque dividem por obra e não por excerto?**
Porque com divisão aleatória o modelo vê excertos da mesma obra no treino e aprende as personagens, os
lugares e o tema daquela obra, não o estilo do autor. O passo 1 mostra-o: o mesmo modelo dá F1-macro 0,966
com divisão aleatória e 0,421 por obra. Os 0,966 seriam um resultado falso para o cenário (obras novas).

**Porque F1-macro e não exatidão?**
Os autores estão desequilibrados (Camilo 15,2 %, Chagas 1,0 %). Responder sempre «Camilo» dá 15,2 % de
exatidão mas F1-macro 0,014: o F1-macro dá o mesmo peso aos 19 autores. Também reportamos exatidão, F1 por
autor e matriz de confusão.

**O que é a votação por obra?**
Cada obra é atribuída ao autor previsto na maioria dos seus excertos. É o que a biblioteca do cenário quer:
atribuir obras, não excertos soltos.

**Como garantiram que o teste não foi usado?**
As 19 obras de teste (1 por autor) foram sorteadas com semente fixa antes de qualquer modelo
(`corpus.yaml`). Todas as escolhas foram feitas só no desenvolvimento. O código recusa correr o teste
enquanto `TESTE_APROVADO = False`, e os modelos a testar foram fixados antes (`MODELOS_TESTE`). O teste
corre uma única vez.

### 4.2 Corpus

**De onde vêm os textos? E a licença?**
Projeto Gutenberg (74 obras, transcrições de edições antigas, quase todas antes da reforma de 1911) e
Wikisource em português (49, ortografia modernizada). Em Portugal e no Brasil os direitos duram 70 anos depois
da morte do autor; a última a morrer foi Ana de Castro Osório (1935), por isso tudo está em domínio público. O
repositório não guarda os textos: o script `corpus.py` descarrega-os.

**Que critérios usaram para escolher obras e autores?**
Ficção em prosa (sem teatro nem ensaio a meio), pelo menos 10 000 palavras por obra, e pelo menos 3 obras e
60 000 palavras por autor. As exclusões estão em `docs/fontes_dados.md`.

**Porque não há autores angolanos ou de outros PALOP?**
Os docentes sugeriram-no; procurámos, mas nenhuma das duas fontes tem prosa de ficção destes autores em
domínio público.

**Como limparam e segmentaram?**
Cada obra é cortada entre a sua primeira e a sua última frase (marcadores no `corpus.yaml`, verificados obra
a obra em `docs/validacao_obras.md`: as 20 iniciais pelo grupo, as novas com ajuda do assistente de IA, o que
está declarado), sem cabeçalhos, índices nem notas de terceiros. A tipografia das duas fontes é uniformizada
(travessões, reticências, espaços). Os excertos têm cerca de 400 palavras, seguidos, sem sobreposição, e
respeitam os parágrafos.

**Porque excertos de 400 palavras?**
Compromisso: texto suficiente para o estilo aparecer, e muitos exemplos por obra. A demonstração mostra o
limite: com documentos curtos (9 excertos) a votação falha mais.

**O que mostra a lei de Zipf?**
O declive log-log é −1,02, perto do −1 teórico, em todos os autores (−0,94 a −1,11). Poucas palavras são
muitíssimo frequentes (as 10 mais frequentes são 24 % dos tokens, as 100 mais frequentes 47,6 %) e são quase
todas palavras funcionais: é por isso que não as tiramos. Na cauda, 38,7 % das formas aparecem uma só vez.

**Qual é a maior dificuldade do corpus?**
Três: o desequilíbrio (Camilo tem 14,8 vezes mais excertos do que Chagas); seis autores com só 2 obras de
desenvolvimento; e as duas fontes com ortografias diferentes, que podem servir de atalho ao classificador.

### 4.3 Pré-processamento

**Que pré-processamento fizeram?**
Palavras `\w+` em minúsculas; ortografia atualizada (`text_norm`: «elle» → «ele», «vel-a» → «vê-la»); nomes
próprios trocados por `ZZZ`; acentos retirados. Esta é a **versão principal**. Não tirámos stopwords nem
fizemos stemming. A pontuação só entra nos n-gramas de caracteres.

**Porque não tiraram as stopwords?**
Em estilometria as palavras funcionais são o sinal: o autor escolhe-as sem pensar no tema. Tirá-las elimina
45 % dos tokens mas só 0,2 % das formas, ou seja, perde-se muito sinal e quase nada de vocabulário. Só com
palavras funcionais o SVM já chega a 0,342, 24 vezes a baseline.

**E stemming ou lematização?**
O stemmer RSLP reduz as formas em 66,7 %: junta tempos verbais, pessoas e derivações, que fazem parte do
estilo. Os n-gramas de caracteres já apanham as raízes comuns sem perder as terminações.

**Porque normalizar a ortografia?**
Porque a ortografia é da edição, não do autor: no Gutenberg é antiga, no Wikisource é modernizada. Sem
normalizar, o modelo podia aprender a fonte. As formas antigas por mil palavras vão de 0 a 69,1 no texto
original e de 0 a 4,2 no normalizado.

**Porque tirar os acentos?**
Porque há marcas da edição que a normalização não apaga: o Wikisource escreve «à» onde as edições antigas
escrevem «á» («à» aparece 4,1 vezes por mil palavras no Wikisource e 0,1 no Gutenberg). Sem acentos é o teste mais exigente a essas marcas. O custo é juntar
«é/e» ou «está/esta», e mesmo assim o resultado melhorou.

**Como funciona o `ZZZ`?**
Uma palavra é um nome se aparece com maiúscula a meio da frase pelo menos 2 vezes e quase nunca em minúscula
(menos de 1 vez em 10). Não usa os autores, só a escrita. No desenvolvimento encontra 3 883 nomes e troca 2,7 %
dos tokens. **Limite**: nomes que também são palavras comuns escapam («Clara», «Pilar», «Rosas», «Quaresma»,
«Coruja», «Leite»). A extração de informação mede quantos escapam: cerca de um quarto (revocação 0,757); dos
156 nomes anotados que a regra falha, 114 são também palavras comuns e 37 são raros (menos de 2 vezes).

### 4.4 Classificação

**Que representações usaram?**
TF-IDF de palavras; de palavras e bigramas; de n-gramas de 2 a 4 caracteres dentro das palavras; só das 200
palavras funcionais do NLTK; e vetores do BERTimbau. TF-IDF: a frequência da palavra no excerto, pesada pela
raridade nos excertos (as que estão em todo o lado valem menos); usamos `1 + log(tf)` para uma palavra
repetida 10 vezes não valer 10 vezes mais.

**Porque é que os n-gramas de caracteres ganham?**
Apanham ao mesmo tempo terminações («-mente», «-inha»), palavras funcionais curtas, pontuação («e,», «?...»,
«--») e partes de palavras raras, sem depender do vocabulário de cada obra. A literatura aponta-os como
robustos (Stamatatos 2009) e úteis em textos curtos (Shrestha et al. 2017), embora não haja um método que
ganhe sempre.

**Que classificadores e porquê?**
Regressão logística, SVM linear e Naive Bayes multinomial, os das aulas, mais a baseline. São rápidos,
funcionam bem com milhares de atributos esparsos e são explicáveis: os pesos mostram o que pesou em cada
autor (passo 6). Os autores pesam de forma inversamente proporcional ao seu número de excertos
(`class_weight="balanced"`; no NB, probabilidades iniciais iguais).

**O que é o C do SVM e o alpha do NB?**
C controla a regularização: C pequeno = margem larga, modelo mais simples; C grande = ajusta-se mais ao
treino. Alpha é a suavização do Naive Bayes: evita probabilidade zero para atributos que não apareceram num
autor. Escolhemos ambos numa grelha de potências de 10, pelo F1-macro na validação cruzada por obra.

**Como é a validação cruzada?**
`StratifiedGroupKFold` com 5 voltas: cada obra fica inteira de um só lado (grupo = obra) e a proporção dos
autores é parecida em todas as voltas. Verificámos que em todas as voltas os 19 autores estão no treino. Tudo
o que se aprende (vocabulário, IDF, escala dos vetores, classificador) aprende-se só com o treino de cada volta.

**Como escolheram o modelo principal?**
Regra fixada antes: para cada representação o melhor classificador e valor; o principal é o de F1-macro mais
alto. Deu o SVM de caracteres (0,765). Testamos também, para comparação, o BERTimbau e as palavras funcionais.

**O BERTimbau acerta mais obras (102 vs 99). Porque não é o principal?**
Porque a regra, fixada antes de ver os resultados, era o F1-macro, e 0,765 vs 0,753 está dentro da
incerteza (os intervalos sobrepõem-se). Mudar a regra depois de ver os números seria escolher à medida. O
BERTimbau vai ao teste na mesma.

**São complementares?**
Sim. O BERTimbau é muito melhor nos autores com poucas obras: Caminha 0,59 vs 0,31, Bernardo Guimarães 0,77
vs 0,57, Chagas 0,55 vs 0,46. Os caracteres ganham na maioria dos outros (Osório, Herculano, Lima Barreto).
Combiná-los fica como trabalho futuro: teria de ser decidido de novo só no desenvolvimento.

**Como usaram o BERTimbau?**
`neuralmind/bert-base-portuguese-cased`, sem afinação (só para extrair vetores). Cada excerto é partido em
pedaços de até 200 palavras (o BERT só lê 512 subpalavras); o vetor de cada pedaço é a média dos vetores das
palavras na última camada (768 dimensões) e o do excerto é a média dos pedaços. Os vetores são padronizados
com o treino de cada volta. Como ficam com comprimento perto de 28 (√768), o C adequado é muito menor: a
grelha desce até 0,0001.

**Porque não afinaram (fine-tuning) o BERT?**
Custo (não tínhamos GPU fixa; usámos o Colab só para os vetores), risco de sobreajuste com 104 obras, e
simplicidade. Mesmo sem afinação chegou perto do melhor modelo.

**Porque não usaram redes neuronais ou LLMs?**
Fora do que foi dado nas aulas e do que conseguimos justificar; e os modelos lineares sobre n-gramas são uma
base forte na literatura. Não usámos serviços externos nem modelos pagos.

**Os valores do desenvolvimento são otimistas?**
Um pouco: os hiperparâmetros foram escolhidos na mesma validação cruzada que os mede (não há validação
cruzada aninhada, que custaria 5 vezes mais). A estimativa sem esse enviesamento é a do teste.

**Como calcularam os intervalos de confiança?**
Desenvolvimento: bootstrap **por obra** (1 000 repetições; sorteiam-se com reposição as obras de cada autor),
porque os excertos da mesma obra são parecidos e o que varia é que obras calharam. Teste: só há 1 obra por
autor, por isso reamostram-se excertos; o intervalo é mais estreito do que a incerteza real, e dizemo-lo.

**Quais são os autores mais difíceis e porquê?**
Caminha (0,31), Chagas (0,46), Júlia Lopes de Almeida (0,56), Bernardo Guimarães (0,57), Pimentel (0,59),
Osório (0,60). Cinco destes seis têm só 2 ou 3 obras de desenvolvimento: quando uma está na validação, o
modelo treina com 1 ou 2. São absorvidos por contemporâneos do mesmo país: Caminha → Aluísio e Lima Barreto;
Pimentel e Chagas → Camilo; Júlia Lopes → Aluísio; Bernardo → Alencar.

### 4.5 Ablação e pistas (a segunda metade da pergunta)

**O que é a ablação?**
Os mesmos modelos, com os mesmos hiperparâmetros, em cinco versões do texto: original; normalizada; original
sem nomes; normalizada sem nomes; normalizada sem nomes nem acentos (principal). Cada diferença mede uma pista.

**O que mostrou?**
Tirar pistas **melhora**. Caracteres: 0,647 → 0,765 (os intervalos não se sobrepõem); BERTimbau 0,701 → 0,753;
bigramas 0,554 → 0,646. O maior salto é tirar os nomes (+0,08 nos caracteres).

**Porque é que tirar os nomes melhora?**
Os nomes das personagens do treino não aparecem nas obras novas: o modelo gastava peso nelas e isso não
generaliza. Sem nomes é obrigado a usar o estilo.

**Então o critério «ablação menor do que a incerteza» falhou?**
A diferença é maior do que a incerteza, mas no sentido favorável: o modelo não depende das pistas, é
prejudicado por elas. A resposta honesta: as pistas existem e confundem; tirá-las ajuda.

**O modelo aprende o autor ou a fonte?**
Medimos: nos 10 autores com obras das duas fontes, a exatidão na fonte minoritária (0,807) é igual à da
maioritária (0,804). Se o modelo aprendesse a fonte, a minoritária cairia. Mas por autor varia muito e com
poucos excertos (Bernardo 0,35/0,54; Júlia 0,52/0,27; Lima 0,96/0,78), e a fonte continua a ser adivinhável
a partir do texto. Fica como limitação.

**E o tema?**
Os pesos do passo 6 mostram também palavras de tema («capitão-mor», «índio» no Alencar; «godos», «cavaleiro»
no Herculano; «engenho» no Távora). É o risco do domínio e do género que a literatura descreve (van Halteren
2019; Ma et al. 2025): parte do acerto pode vir do tema e da época. O modelo só de palavras funcionais (0,342)
é o mais livre de tema.

**O que ficou mal tirado?**
O passo 6 mostra nomes que escapam ao `ZZZ` (ver 4.3) e grafias antigas que a normalização não apanha
(«seo», «pae», «quasi», «egreja»). Por isso o efeito medido na ablação é um **mínimo**: a versão «sem nomes»
tira a maior parte dos nomes, não todos. Não mudámos o corpus depois de congelado; fica nas limitações.

### 4.6 Clustering (Domingos)

> Atualizar se o clustering for repetido com o BERTimbau ou com os caracteres.

**O que fizeram?**
Só no desenvolvimento, 100 excertos por autor (1 900). TF-IDF das palavras funcionais → SVD para 50
dimensões → UMAP para 5 dimensões. KMeans, DBSCAN e HDBSCAN. Os autores só servem para interpretar no fim.

**Como escolheram o número de grupos?**
KMeans: a maior silhueta entre k = 2 e 10 (deu k = 2). DBSCAN e HDBSCAN: os parâmetros com maior DBCV, a
medida de validade para grupos por densidade.

**O que deu?**
Os grupos não correspondem aos autores: KMeans com NMI 0,035 e ARI 0,011, e os dois grupos têm os 19 autores.
DBSCAN/HDBSCAN: um grupo de ~1 850 excertos e outro de 53. Sem supervisão, a estrutura dominante destes
excertos não é a autoria. A interpretação dos grupos está por fazer.

**O que são silhueta, NMI, ARI, DBCV, UMAP?**
- Silhueta: para cada ponto compara a distância média ao próprio grupo com a distância ao grupo vizinho; de −1 a 1.
- NMI: quanta informação os grupos e os autores partilham; de 0 a 1.
- ARI: concordância com os autores, corrigida para o acaso; 0 = acaso, 1 = perfeito.
- DBCV: validade de grupos por densidade (formas não esféricas e ruído); de −1 a 1.
- UMAP: reduz dimensões preservando as vizinhanças locais. Atenção: pode criar grupos aparentes, por isso
  as métricas calculam-se no espaço de 5 dimensões e o 2D é só para desenhar.

### 4.7 Extração de informação (Carlos)

**O que extraem e porquê?**
Nomes de pessoas e de lugares. Liga-se ao resto do trabalho: a regra do `ZZZ` é uma extração de nomes, e a
avaliação diz quantos nomes lhe escapam.

**Como avaliaram?**
100 excertos de desenvolvimento (5 por autor + 5), em 4 ficheiros, com regras escritas
(`anotacao/LEIA-ME.md`): os ficheiros 1, 2 e 3 anotados à mão (Manuel, David, Domingos), o 4 pré-anotado por
assistente e revisto pelo Carlos. Dois sistemas: a regra do `ZZZ` e o spaCy `pt_core_news_sm` (PER e LOC),
treinado em notícias atuais. Precisão, revocação e F1, com intervalos por bootstrap. A unidade é cada palavra com
maiúscula de um nome, uma vez por excerto (643 palavras de nomes nos 100). 3 excertos de cada ficheiro (12) são
anotados também noutro ficheiro, para medir a concordância.

**Resultados?** (`reports/extracao.txt`, Tabela `tab:extracao` do artigo)
- Regra do `ZZZ`: F1 **0,834** [0,805; 0,861]. Precisão 0,928: quase nunca troca o que não é nome (17 dos 38
  erros são «Deus», que as regras da anotação não contam). Revocação 0,757: escapa um quarto dos nomes; dos 156
  que falha, 114 são também palavras comuns (Rosa, Rio de Janeiro, Santa, Cabeleira) e 37 aparecem menos de
  duas vezes com maiúscula no desenvolvimento.
- spaCy: F1 **0,769** [0,737; 0,799]. Revocação 0,910, mas precisão 0,666: um terço do que marca não é nome
  (palavras no início das frases e das falas, «Sim», «Fui», «Tenho»; tratamentos, «Sr», «Padre»; «Deus»).
  Pessoas 0,698, lugares 0,505 (precisão dos lugares 0,359). É um modelo de notícias atuais em ficção do
  século XIX.
- Concordância: **0,930** nos nomes entre duas pessoas (6 excertos; pessoas 0,952, lugares 0,818). Os lugares
  são também o mais difícil para quem anota.

**Que consequência tem para a ablação?**
A versão «sem nomes» ainda tem cerca de um quarto dos nomes. A ablação mede o efeito de tirar três quartos dos
nomes, não todos. Mesmo assim, foi a mudança que mais subiu o F1 dos caracteres (0,656 → 0,739).

**Porque não usaram o spaCy para tirar os nomes?**
Tiraria mais nomes (revocação 0,91), mas também muitas palavras que não são nomes (precisão 0,67), entre elas
palavras comuns do início das frases e das falas («Sim», «Fui», «Tenho»), que também fazem parte do estilo.
A regra erra pouco no que tira. Melhorar a remoção dos nomes fica nas Conclusões como trabalho futuro.

**Usaram IA na anotação?** (responder com exatidão: está no Anexo de IA do artigo)
Sim, num dos quatro ficheiros: o 4 foi pré-anotado por assistente de IA e o Carlos reviu as 28 linhas sem
mudar nenhuma. Seis dos doze excertos anotados duas vezes estão nesse ficheiro, por isso a concordância desses
seis compara uma pessoa com a pré-anotação revista (0,957) e é dada à parte; a concordância entre pessoas
(0,930) vem dos outros seis. O assistente verificou também os outros ficheiros (nomes que não estão no texto) e
reconstruiu o do David, que tinha sido gravado sem as aspas do texto, sem mudar nenhum nome; as correções foram
decididas pelo grupo.

### 4.8 Falhas, ética e uso de IA (Carlos)

**Como escolheram as 30 falhas?**
Por sorteio com a semente do projeto entre todos os erros do modelo principal no teste, mais 30 certos
sorteados como referência. Assim ninguém escolhe falhas «interessantes». As categorias (país, fonte, obra,
comprimento, ortografia, `ZZZ`, tipo de obra) foram fixadas antes do teste. A primeira regra (as 30 primeiras
por identificador) foi trocada antes do teste porque juntava as falhas em 1 ou 2 obras do Wikisource.

**O que mostram as falhas?** (`reports/falhas_teste.txt`) O modelo principal erra 358 dos 3 196 excertos
(11,2 %). Os erros concentram-se em poucas obras: *A Normalista* (Caminha) 69 %, a única obra mal atribuída,
quase sempre para Aluísio Azevedo (naturalistas brasileiros da mesma geração); *A Capital Federal* (Coelho
Neto) 36 %; *A Lenda da Meia-Noite* (Chagas) 34 %; *O Garimpeiro* (Bernardo Guimarães) 31 %. *Dom Casmurro* e
*Numa e a Ninfa* não têm erros. Nas 30 falhas sorteadas: ortografia antiga acima da mediana 17, `ZZZ` acima
da mediana 9, país errado 7, obra mal atribuída 5 (todas de *A Normalista*), tipo de obra 5, fonte 2,
comprimento 0; 5 falhas não cabem em nenhuma categoria e são todas de *O Garimpeiro*. O BERTimbau erra 10
das 30, as palavras funcionais 21. **O que conta é a comparação com todo o teste** (errados vs certos):
fonte 19 % vs 3 % (está associada aos erros); ortografia antiga 42 % vs 51 % e `ZZZ` 41 % vs 51 % (não estão:
os 17 de 30 da amostra eram acaso, porque «acima da mediana» apanha metade do teste por definição); tipo 18 %
vs 16 % (igual). **Se perguntarem pela correção:** na primeira versão do `falhas.py` as categorias só se
mediam nos erros e a linha dos 30 certos dava sempre 0; demos por isso ao ler o relatório, depois do teste, e
corrigimos à vista (commit próprio e uma frase no artigo), sem mudar categorias, cortes nem o sorteio.

**RGPD?**
Protege pessoas vivas: os autores e as personagens ficam de fora. Os únicos dados pessoais são os dos alunos
(divisão do trabalho, avaliação pelos pares). Nada é enviado a serviços externos; o BERTimbau é descarregado e
corre localmente.

**Regulamento da IA (UE 2024/1689)?**
É um protótipo de investigação que apoia um especialista; não está nas categorias de risco elevado. Classificámo-lo
como risco mínimo. A classificação depende do uso: se uma biblioteca o usasse para decidir uma acusação de
plágio a um autor vivo, a avaliação de risco teria de ser refeita, com revisão humana.

**Enviesamentos?**
Só 2 mulheres em 19 autores (Ana de Castro Osório, Júlia Lopes de Almeida); autores canónicos que chegaram às
fontes digitais; nenhum autor africano; desequilíbrio de obras; conjunto fechado: o sistema responde sempre um
dos 19, mesmo que o autor verdadeiro não esteja lá.

**Como usaram a IA no trabalho?**
Ver o Anexo B e `docs/registo_uso_ia.md`: código, análises e rascunhos de texto, sempre revistos pelo grupo.
Exemplo de erro do assistente detetado pelo grupo: a primeira versão da demonstração deixava os créditos do
Gutenberg e as notas de transcrição no primeiro excerto; deu-se por isso ao ler o resultado excerto a
excerto, e acrescentou-se um filtro. Cada um deve saber explicar todo o código da sua parte sem o assistente.

### 4.9 Demonstração (Manuel)

**Como funciona?**
`python demonstracao.py ficheiro.txt` (ou `--gutenberg N`). Corta o documento em excertos como no corpus, aplica
o mesmo pré-processamento (normalização, `ZZZ`, sem acentos), prevê cada excerto com o modelo treinado só no
desenvolvimento e atribui o documento por votação. Mostra a percentagem de votos e os atributos que mais
pesaram. Avisa se o texto já está no desenvolvimento e recusa as obras de teste enquanto o teste não estiver
aprovado.

**Exemplos preparados (`docs/demonstracao.md`; corridos a 01-12 com o mesmo modelo que foi aprovado, o SVM de
caracteres com C=1 na versão principal, por isso não é preciso repeti-los):**
- *A Neta do Arcediago* (Camilo, fora do corpus): Camilo, 122/129 excertos (95 %).
- *Voltareis, ó Christo?* (Camilo): Camilo, 12/12.
- **Falha 1**: *O Arrependimento* (Camilo, 9 excertos): Távora 4/9 (44 %). Documento curto, poucos votos.
- **Falha 2**: *Os Pobres* (Raul Brandão, fora dos 19): Eça 43/104 (41 %). Conjunto fechado: o sistema não
  sabe dizer «nenhum destes». Uma votação abaixo de 50 % é o sinal de dúvida.

**Se o documento do docente for de um autor fora dos 19?** Vai falhar e é esperado: explicar o conjunto
fechado e mostrar a percentagem de votos baixa. É um bom caso de falha.

---

## 5. Perguntas difíceis (preparar com cuidado)

1. **«A vossa resposta à pergunta?»** Os n-gramas de caracteres (terminações, palavras funcionais,
   pontuação) e os vetores do BERTimbau atribuem obras nunca vistas com F1-macro ~0,75–0,77 no
   desenvolvimento; tirar nomes e marcas da edição melhora em vez de piorar, mas a remoção não é completa.
   Teste: 0,853 e 18 de 19 obras (caracteres); 0,846 e 19 de 19 (BERTimbau).
2. **«Como sabem que é estilo e não tema?»** Não sabemos por completo. Temos três indícios: a ablação, o
   modelo só de palavras funcionais (24 vezes a baseline) e os pesos do passo 6. Os pesos também mostram tema.
3. **«Porque é que o intervalo do teste é tão estreito?»** Reamostra excertos de 1 obra por autor;
   subestima a incerteza, e dizemo-lo no artigo.
   **«Porque é que o teste (0,853) ficou acima do desenvolvimento (0,765)?»** Não sabemos separar as
   explicações. (1) No fim, cada modelo treina com as 104 obras, e na validação cruzada com ~83; quem mais
   sobe são os autores com 2 obras de desenvolvimento (Chagas 0,46 → 0,79; Osório 0,60 → 0,90; Júlia 0,56 →
   0,87), que na validação cruzada ficavam muitas vezes com uma só obra no treino. (2) Com uma obra sorteada
   por autor, o número depende muito de que obra calhou (Alencar desce de 0,95 para 0,65 com uma obra de 34
   excertos). Ressalva: a obra de teste do Herculano é o volume I das *Lendas e Narrativas*, e o volume II está
   no desenvolvimento. O que não fizemos: mexer em nada depois de ver o teste.
4. **«O que mudariam?»** Mais obras por autor (sobretudo os de 2 obras); combinar caracteres e BERTimbau;
   uma lista de nomes melhor (o spaCy ou uma lista manual); verificação de autoria para autores fora do
   conjunto (o «problema fundamental» de Koppel et al. 2012: decidir se dois textos, possivelmente curtos,
   são do mesmo autor); validação cruzada aninhada.
5. **«Quanto custa?»** (passo 5, num portátil sem GPU) SVM de caracteres: treino em 47 s com os 13 928
   excertos, previsão de 2,1 s por 1 000 excertos, modelo de 6,7 MB. BERTimbau: os vetores são o custo
   principal (883 s por 1 000 excertos na CPU, ~57 s na GPU; 436 MB de modelo), ou seja, cerca de 400 vezes
   mais lento a prever na CPU, para um F1-macro quase igual (0,846 vs 0,853 no teste).
6. **«Repete-se?»** Um comando reconstrói o corpus e reproduz a tabela principal; versões em
   `requirements.lock` e sementes fixas no código. Com o gutenberg.org em baixo, o espelho oficial dá os mesmos
   excertos (verificado obra a obra). O comando é `python reproduzir.py`: reconstrói o corpus, corre o teste e
   diz se a tabela do teste ficou igual à do artigo (sem GPU, os vetores do BERTimbau demoram cerca de 4 h).
   Limite: o Wikisource não fixa revisões, e uma página editada depois de 30-11 pode mudar alguns excertos.

## 6. Antes da apresentação

- [x] Preencher os «A COMPLETAR (teste)» desta folha depois do teste (05-12).
- [x] Preencher a extração de informação depois da anotação (06-12).
- [ ] Correr a demonstração uma vez antes, para o modelo ficar guardado em `data/processed/` (o primeiro treino
      demora ~1 min).
- [ ] Ter os ficheiros .txt dos exemplos e saber copiar um texto novo para .txt (UTF-8).
- [ ] Cada um lê o código da sua parte e a secção do artigo correspondente.
- [ ] Ensaio com cronómetro: 15 min no total.
- [ ] Para mais detalhe sobre a classificação: `docs/folha_estudo_classificacao.md` (atenção: os números são do
      corpus inicial de 20 obras; os desta folha são os atuais).
