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

## Como se avalia

`python extracao.py avaliar` compara a anotação com dois programas: a regra que troca os nomes por `ZZZ` na
classificação e o reconhecimento de entidades do spaCy. Conta palavra a palavra: «João da Ega» vale como `João` e
`Ega`. O resultado (precisão, revocação e F1, com intervalos de 95 %, e a concordância entre anotadores) fica em
`reports/extracao.txt`.
