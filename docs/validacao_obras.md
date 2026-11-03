# Validação da limpeza, obra a obra

Para cada obra:

1. Ler o `INÍCIO` e o `FIM` em `reports/primeiros_ultimos.txt`.
2. Se ainda houver capa, índice, prefácio, notas ou catálogo, definir `start_marker` / `end_marker` em `corpus.yaml`.
3. Correr `python corpus.py build` e `python corpus.py report`; todas as verificações têm de dar OK.
4. Atualizar a linha da obra nesta lista e fazer commit com mensagem clara.

Marcadores: o `start_marker` é a primeira frase da obra e o `end_marker` a última; ambos ficam dentro da obra.
Cada um tem de aparecer uma só vez no ebook. Copiar o texto de `data/raw/<id>.txt`, porque os travessões variam
entre `--` e `—`.

Ao ler o relatório:

- O `INÍCIO` e o `FIM` mostram as primeiras e as últimas 50 palavras do texto limpo, já com os marcadores
  aplicados. O `FIM` tem de acabar na última frase da obra.
- Se as últimas palavras ficarem fora dos excertos (resto final com menos de 200), o relatório indica quantas.
  É normal e não exige nada.
- Nas obras de teste, ler apenas o início e o fim.

## Desenvolvimento

As pistas vêm de uma análise automática feita a 2026-11-01, antes dos marcadores, e mostram o que foi retirado.

| Obra | Pistas no início | Pistas no fim | Estado |
|---|---|---|---|
| O Primo Bazilio | Sem pistas | Sem pistas | Validado |
| O Crime do Padre Amaro | Créditos, nota de editor, obras do autor, prefácio | Lista de erros e nota de editor | Validado |
| A Relíquia | Créditos | Colofão (`Porto: 1887--Typ.`) | Validado |
| A Illustre Casa de Ramires | Créditos, obras do autor | Nota sobre a revisão das provas | Validado |
| A Cidade e as Serras | Editores, direitos, obras do autor | Catálogo do editor | Validado |
| O Mandarim | Créditos | Colofão (`62, Cancella Velha, 62`) | Validado |
| Amor de Perdição | Créditos | `Encadernação N.° 2465` | Validado |
| A Brazileira de Prazins | Edição e índice | Nota final sobre plágio | Validado |
| O Bem e o Mal | Lista de volumes da coleção | Sem pistas | Validado |
| A Morgadinha dos Cannaviaes | Créditos e nota de editor | Sem pistas | Validado |
| Os Fidalgos da Casa Mourisca | Créditos e tipografia | Sem pistas | Validado |
| Eurico, o Presbytero | Nota de editor | Notas, lista de erros e nota de editor | Validado |
| Lendas e Narrativas II | Créditos | Índice | Validado |
| A Cidade do Vicio | Tipografia e editor | Anúncio de outros livros | Validado |
| Aves Migradoras | Créditos e editora | Índice | Validado |

## Teste

Sem pistas de propósito: o texto destas obras não foi lido na análise automática.

| Obra | Estado |
|---|---|
| Os Maias | Validado |
| A Queda d'um Anjo | Validado |
| Uma Família Ingleza | Validado |
| Lendas e Narrativas I | Validado |
| Contos | Validado |

## Outras verificações (2026-11-03)

- Tipografia da transcrição uniformizada em todas as obras: itálicos, negritos, ligaduras, travessões, apóstrofos
  e aspas. O `report` confirma que não sobra nenhuma destas marcas.
- Normalização ortográfica revista, com duas regras novas: `cc` passa a `c` e `sc` no início da palavra, antes de
  `e` ou `i`, passa a `c`. Grafias arcaicas nas obras de desenvolvimento: 55,8 por mil antes e 1,3 depois.
- *Aves Migradoras* e *A Cidade do Vicio* são coletâneas de contos (`kind: collection`).
