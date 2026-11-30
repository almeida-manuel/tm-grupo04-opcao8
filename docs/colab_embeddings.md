# Calcular os vetores do BERTimbau no Colab (GPU)

Em CPU, os vetores das 5 versões do texto (desenvolvimento e teste) levam muitas horas; numa GPU do Colab, minutos.
Os vetores ficam num só ficheiro, `bertimbau.npz`, identificados pelo próprio texto, por isso servem depois em
qualquer computador. A classificação lê-os e só calcula os que faltarem.

**Antes de começar:** o `corpus.yaml` e o `corpus.py` têm de estar na versão final (com a regra dos pronomes) e
o `classificacao.py` não pode mudar as versões do texto (`VERSOES`) nem a forma de tirar os nomes (`lista_nomes`,
`tirar_nomes`). Se mudarem, os textos mudam e os vetores guardados deixam de servir.

## Passos

1. No GitHub: **Code > Download ZIP** (fica `tm-grupo04-opcao8-main.zip`).
2. No Google Drive, numa pasta `tm`: pôr o ZIP e o `data/processed/excerpts.jsonl` do computador onde se correu
   o `build` (cerca de 90 MB).
3. No Colab: **Runtime > Change runtime type > GPU** (T4 chega).
4. Correr, numa célula:

```python
from google.colab import drive
drive.mount("/content/drive")
!unzip -q -o /content/drive/MyDrive/tm/tm-grupo04-opcao8-main.zip -d /content
%cd /content/tm-grupo04-opcao8-main
!pip install -q -r requirements.txt
!mkdir -p data/processed && cp /content/drive/MyDrive/tm/excerpts.jsonl data/processed/
!nvidia-smi --query-gpu=name --format=csv
!python embeddings.py todas
!cp data/processed/embeddings/bertimbau.npz /content/drive/MyDrive/tm/
```

5. Descarregar `bertimbau.npz` do Drive para `data/processed/embeddings/` no computador onde corre a
   classificação (guardar antes uma cópia do que lá estiver).

## Notas

- `embeddings.py todas` escreve uma linha por versão (excertos e quantos faltavam) e o tempo de cada uma.
- Os vetores calculados na GPU podem diferir dos da CPU nas últimas casas decimais; os resultados podem mudar na
  3.ª casa. Dizer no artigo onde foram calculados.
- O custo para o passo 5 (tempo por 1000 excertos) mede-se no próprio passo 5, em 100 excertos e sem os vetores
  guardados, no computador onde corre a classificação. Para o artigo, convém dar os dois números: CPU (passo 5) e
  GPU (os tempos que `embeddings.py todas` escreve no Colab).
