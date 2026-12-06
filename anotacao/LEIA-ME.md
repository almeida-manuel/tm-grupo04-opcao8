# Anotação à mão: nomes de pessoas e de lugares

O enunciado pede que a extração de informação seja avaliada em pelo menos 100 documentos anotados à mão. Estes
ficheiros são essa anotação: 100 excertos de desenvolvimento (5 de cada autor e mais 5 ao acaso), sorteados por
`python extracao.py amostra`. Cada pessoa anota um ficheiro (`anotacao_1.csv` a `anotacao_4.csv`).

## Como anotar

1. Abrir o ficheiro no Excel ou no Google Sheets (separador `;`, codificação UTF-8).
2. Ler o `texto` de cada linha e escrever, sem olhar para o que os programas encontram:
   - em `pessoas`: os nomes de pessoas e personagens, separados por vírgulas;
   - em `locais`: os nomes de lugares, separados por vírgulas;
   - **`-`** na coluna quando não houver nenhum (assim sabe-se que a linha foi anotada);
   - em `notas`: dúvidas, se houver.
3. Cada nome uma só vez por excerto, escrito como está no texto (com as maiúsculas).
4. As 3 últimas linhas (`dupla` = `sim`) são também anotadas por outra pessoa: servem para medir a concordância
   entre anotadores. Anotar como as outras, sem combinar com ninguém.
5. Gravar no mesmo formato (CSV com `;`) e com o mesmo nome. No Google Sheets: Ficheiro > Transferir > CSV, e
   confirmar que o separador é `;`.

## O que conta

**Pessoas** (`pessoas`): personagens e pessoas reais, com nome próprio ou apelido: *Jorge*, *Luiza*, *João da Ega*,
*Napoleão*, *Camões*. Também alcunhas usadas como nome (*o Pescada*).
- Escrever só o nome, sem títulos nem tratamentos: «D. Luiza» → `Luiza`; «o padre Amaro» → `Amaro`; «sr.
  Conselheiro Accacio» → `Accacio`.
- **Não** anotar: *Deus*, *Nosso Senhor*, *Virgem* (quando usados como nome de Deus); profissões e cargos sem nome
  (*o padre*, *o conselheiro*); gentílicos (*os ingleses*).

**Lugares** (`locais`): cidades, vilas, aldeias, países, regiões, rios, serras, ruas e praças com nome próprio:
*Lisboa*, *Minho*, *Rio de Janeiro*, *Tejo*, *Botafogo*, «rua do Ouvidor» → `Ouvidor`.
- **Não** anotar: instituições e empresas (*Academia*, *Garnier*), títulos de livros e jornais, nomes de casas
  comerciais, e lugares sem nome próprio (*a aldeia*, *a quinta*).

**Casos duvidosos**: um nome que é pessoa e lugar (*S. Francisco* como igreja) vai para `locais` se, no texto,
for o lugar. Se não houver maneira de decidir, escolher e explicar em `notas`.

## Estado da anotação (06-12-2026)

| Ficheiro | Estado |
|---|---|
| `anotacao_1.csv` | anotado à mão por Manuel Almeida (05-12) |
| `anotacao_2.csv` | anotado à mão por David Costa (05-12). O ficheiro gravado tinha perdido as aspas do texto e trocado as vírgulas dos nomes por tabulações, e não se lia; a 06-12 foi reconstruído com o texto do original e os nomes do David, sem mudar nenhum. Duas correções confirmadas pelo David: tirado «Pernambuco» de 10030822-0020 (no texto só há «pernambucano») e «Ajax» passado de 10200271-0080 para 10200271-0081, onde está no texto |
| `anotacao_3.csv` | anotado à mão por Domingos de Eulária Dumba (05-12). Duas correções a 06-12, feitas no computador do Manuel: tirado «Porto» de 29435-0064 (não está no texto) e «ourives» de 63488-0064 (em minúscula, «rua dos ourives») |
| `anotacao_4.csv` | **pré-anotado por assistente de IA** (Claude Code, 01-12) com estas regras e **revisto linha a linha pelo Carlos**, que confirmou ao Manuel a 06-12 que reviu as 28 linhas sem mudar nada. O ficheiro é, por isso, a pré-anotação aceite pelo revisor, incluindo os 6 excertos partilhados com os ficheiros 1 e 3, que não foram anotados de raiz. Na concordância entre anotadores, os pares com este ficheiro contam à parte (`PRE_ANOTADOS` no `extracao.py`) |

A pré-anotação conta como trabalho de IA e está declarada no artigo (Anexo B) e em
`docs/registo_uso_ia.md`. Para que a avaliação sirva para dizer «anotação do grupo» (plano de 01-12; o
ponto 2 não se cumpriu do lado do ficheiro 4, e por isso a concordância separa os pares com ele):

1. o elemento responsável lê os 28 excertos outra vez e corrige o que estiver mal (é ele que assina a
   anotação, não o assistente);
2. os três excertos com `dupla = sim` são anotados por outra pessoa, **sem ver esta pré-anotação**, senão
   a concordância entre anotadores passa a medir duas cópias do mesmo assistente em vez de duas pessoas;
3. os outros três ficheiros são anotados à mão, como pede este guia.

Duas convenções que estas regras não decidem, aplicadas na pré-anotação e que o grupo tem de confirmar
(cada caso está também explicado na coluna `notas` do ficheiro):

* **títulos de nobreza**: um topónimo dentro de um título é a única forma de nomear a pessoa? então vai
  para `pessoas` e nunca para `locais` («o abade de Priscos» → `Priscos`; «o duque de Bragança» →
  `Bragança`). Se a pessoa já tem nome dito, o título fica de fora («Jacques de Armagnac, duque de
  Nemours» → só `Jacques de Armagnac`).
* **o que não é lugar**: direções cartográficas com maiúscula (*Sul*, *Norte*, *Oriente*) e edifícios ou
  instituições com nome (a Torre, a Alcaçova, o recolhimento, a loja, o jornal). Exceção do caso
  duvidoso acima: quando o texto fala do sítio como lugar, o nome vai para `locais` (a igreja de
  `S. José`, o recolhimento de `S. Lazaro`).

## Como se avalia

`python extracao.py avaliar` compara a anotação com dois programas: a regra que troca os nomes por `ZZZ` na
classificação e o reconhecimento de entidades do spaCy. Conta palavra a palavra: «João da Ega» vale como `João` e
`Ega`. O resultado (precisão, revocação e F1, com intervalos de 95 %, e a concordância entre anotadores) fica em
`reports/extracao.txt`. A concordância dá-se para todos os excertos anotados duas vezes, só para os pares entre
pessoas (ficheiros 1-2 e 2-3) e só para os pares com o ficheiro pré-anotado (1-4 e 3-4).
