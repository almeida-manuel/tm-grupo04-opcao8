# Demonstração na apresentação (semana de 07-12)

O enunciado pede que a demonstração aplique o pipeline **a um documento novo indicado pelo docente** e mostre **pelo
menos um caso em que o sistema falha**. O script é o `demonstracao.py`.

## Antes da apresentação

1. `git pull`, e o `excerpts.jsonl` de 30-11 à noite em `data/processed/` (ver `docs/estado.md`).
2. Correr uma vez, para treinar e guardar o modelo (cerca de 1 min com o SVM de caracteres):
   `python demonstracao.py --gutenberg 25844`. Nas vezes seguintes demora 2 a 3 segundos.
3. Depois de o grupo fixar os `MODELOS_TESTE` (a seguir aos passos 2 a 7 do David), correr de novo os exemplos
   abaixo: o modelo guardado volta a treinar-se sozinho quando a lista muda, e os resultados podem mudar.
4. Ter internet ou os textos já descarregados: os exemplos do Gutenberg ficam em `data/raw/` depois da primeira vez.

## No dia

- O docente dá um texto: guardá-lo num `.txt` (UTF-8) e correr `python demonstracao.py ficheiro.txt`.
  Se for um .docx ou .pdf, guardar como texto. Se tiver notas do editor no início, apagá-las.
- O docente dá um livro do Gutenberg: `python demonstracao.py --gutenberg NÚMERO`.
- Para comparar com o modelo só de palavras funcionais: acrescentar `--modelo 3`. O `--modelo 2` (embeddings)
  calcula os vetores do documento na CPU, cerca de 1 s por excerto, e guarda-os no `bertimbau.npz`.

## Como ler o resultado

| Parte | O que é | Matéria |
|---|---|---|
| Documento | Palavras depois da limpeza e número de excertos (cerca de 400 palavras cada, como no corpus) | pré-processamento |
| Nomes trocados por ZZZ | Os nomes próprios encontrados pela regra da classificação, com contagens | extração de informação |
| Votação dos excertos | Quantos excertos foram atribuídos a cada autor | classificação |
| ATRIBUIÇÃO | O autor mais votado e a percentagem de votos (é a regra usada nas obras de teste) | classificação |
| O que mais pesou | Os n-gramas de caracteres (ou palavras) que mais puxaram o texto para esse autor: valor no texto × peso do modelo; «_» é o espaço | explicabilidade (passo 6) |
| Excerto a excerto | O autor previsto e o segundo mais provável em cada excerto | |
| Avisos | O modelo escolhe sempre um dos 19 autores; texto curto; texto já visto no treino; tempos | limitações, custo |

## Exemplos já corridos (01-12-2026)

Modelo principal proposto a 18-11: SVM linear, n-gramas de caracteres, C = 1, treinado com os 13 928 excertos de
desenvolvimento (texto normalizado, sem nomes e sem acentos). Nenhuma destas obras está no corpus: ficaram de fora
pelos critérios (ver `docs/fontes_dados.md`). *A Neta do Arcediago* é a continuação de *A Filha do Arcediago*;
*O Arrependimento* e *Voltareis, ó Christo?* têm menos de 20 000 palavras; Raul Brandão não é autor do corpus.

| Documento | Gutenberg | Autor real | Resultado | Para mostrar |
|---|---|---|---|---|
| *A Neta do Arcediago* | 29740 | Camilo | **Camilo**, 122 de 129 excertos (95 %) | obra nunca vista de um autor conhecido |
| *Voltareis, ó Christo?* | 25844 | Camilo | **Camilo**, 12 de 12 (100 %) | texto curto que corre bem |
| *O Arrependimento* | 23346 | Camilo | Franklin Távora, 4 de 9 (44 %); Camilo só 2 | **falha**: texto curto (4 004 palavras) e votação dividida; o Brasil aparece na história («Rio de Janeiro», «Brazil») |
| *Os Pobres* | 20841 | Raul Brandão (fora do corpus) | Eça, 43 de 104 (41 %); Fialho 24 (23 %) | **falha**: autor desconhecido; o modelo tem de escolher um dos 19 e a votação fica dividida |

Com `--modelo 3` (só palavras funcionais), *A Neta do Arcediago* também vai para Camilo, mas com 59 de 129
excertos (46 %): as palavras funcionais sozinhas separam pior os autores, como no desenvolvimento do corpus
inicial (F1-macro 0,551, contra 0,827 dos caracteres).

Tempos no PC do Manuel: treino 63 s (caracteres) ou 16 s (palavras funcionais), uma só vez; depois, cerca de 2 s
para ler o corpus e preparar o texto e menos de 0,5 s para prever um livro inteiro.

Com uma obra do desenvolvimento (por exemplo *O Primo Basílio*, `data/raw/42942.txt`), o programa dá o autor certo
em todos os excertos, mas avisa que o modelo já viu o texto: não serve como demonstração.

## Pontos para explicar a quem pergunte

- **Porque votação?** Um excerto de 400 palavras às vezes engana-se; um livro tem dezenas de excertos e a maioria
  costuma acertar. É a mesma regra das obras de teste.
- **Votação dividida = dúvida.** Nos dois casos de falha, o autor escolhido tem menos de metade dos votos; nos casos
  certos, tem quase todos. Não há um limiar fixado pelo grupo, por isso não se diz «não sei»: mostra-se a votação.
- **Autor fora do corpus.** O modelo não sabe dizer «nenhum destes»: é uma limitação a discutir no artigo
  (atribuição em conjunto fechado).
- **O que mais pesou.** Em *Os Pobres* pesaram para Eça a pontuação («:», «..», «--e») e «dum». São marcas de
  estilo, mas a pontuação e as contrações também dependem da edição: liga-se à pergunta de investigação.
- **Obras de teste.** Até ao teste final, o programa recusa os números das 19 obras de teste (lê só o
  `corpus.yaml`, não o texto).
