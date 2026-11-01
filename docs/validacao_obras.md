# Validação da limpeza, obra a obra

Para cada obra:

1. Ler o `INÍCIO` e o `FIM` em `reports/primeiros_ultimos.txt`.
2. Se ainda houver capa, índice, prefácio, notas ou catálogo, definir `start_marker` / `end_marker` em `corpus.yaml`.
3. Correr `python corpus.py build` e `python corpus.py report`; todas as verificações têm de dar OK.
4. Atualizar a linha da obra nesta lista e fazer commit com mensagem clara.

Ao ler o relatório:

- O `FIM` mostra os últimos 300 caracteres, por isso a primeira palavra pode vir cortada. A última não pode.
- Um resto final com menos de 200 palavras é descartado, por isso o `FIM` pode parar um pouco antes do fim real.
- O texto do `end_marker` fica de fora: tem de apanhar o que vem depois da última frase, não a própria frase.
- Nas obras de teste, ler apenas o início e o fim.

## Desenvolvimento

As pistas vêm de uma análise automática feita a 2026-11-01. São um ponto de partida e não substituem a leitura.

| Obra | Pistas no início | Pistas no fim | Estado |
|---|---|---|---|
| O Primo Bazilio | Sem pistas | Sem pistas | Em curso |
| O Crime do Padre Amaro | Créditos, nota de editor, obras do autor, prefácio | Lista de erros e nota de editor | Por validar |
| A Relíquia | Créditos | Colofão (`Porto: 1887--Typ.`) | Por validar |
| A Illustre Casa de Ramires | Créditos, obras do autor | Nota sobre a revisão das provas | Por validar |
| A Cidade e as Serras | Editores, direitos, obras do autor | Catálogo do editor | Por validar |
| O Mandarim | Créditos | Colofão (`62, Cancella Velha, 62`) | Por validar |
| Amor de Perdição | Créditos | `Encadernação N.° 2465` | Por validar |
| A Brazileira de Prazins | Edição e índice | Confirmar se a nota sobre plágio faz parte da obra | Por validar |
| O Bem e o Mal | Lista de volumes da coleção | Sem pistas | Por validar |
| A Morgadinha dos Cannaviaes | Créditos e nota de editor | Sem pistas | Por validar |
| Os Fidalgos da Casa Mourisca | Créditos e tipografia | Sem pistas | Por validar |
| Eurico, o Presbytero | Nota de editor | Notas, lista de erros e nota de editor | Por validar |
| Lendas e Narrativas II | Créditos | Índice | Por validar |
| A Cidade do Vicio | Tipografia e editor | Anúncio de outros livros | Por validar |
| Aves Migradoras | Créditos e editora | Índice. Falta também confirmar se é ficção | Por validar |

## Teste

Sem pistas de propósito: o texto destas obras não foi lido na análise automática.

| Obra | Estado |
|---|---|
| Os Maias | Por validar |
| A Queda d'um Anjo | Por validar |
| Uma Família Ingleza | Por validar |
| Lendas e Narrativas I | Por validar |
| Contos | Por validar |
