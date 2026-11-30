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

## Se o Colab não tiver GPU livre: Kaggle

O Kaggle também dá GPU de graça (cerca de 30 horas por semana). Precisa de conta com o telemóvel confirmado, para
poder ligar a GPU e a Internet.

1. kaggle.com > **Create > New Notebook**.
2. À direita, em **Settings**: **Accelerator > GPU T4 x2** e **Internet > On**.
3. **Add Input > Upload**: criar um dataset privado (por exemplo `tm-grupo04`) com o ZIP do repositório e o
   `excerpts.jsonl`. O Kaggle descomprime o ZIP sozinho; a célula abaixo encontra os ficheiros onde estiverem.
4. Correr numa célula:

```python
import glob, os, shutil
repo = os.path.dirname(glob.glob("/kaggle/input/**/embeddings.py", recursive=True)[0])
shutil.copytree(repo, "/kaggle/working/repo", dirs_exist_ok=True)
%cd /kaggle/working/repo
!pip install -q -r requirements.txt
os.makedirs("data/processed", exist_ok=True)
shutil.copy(glob.glob("/kaggle/input/**/excerpts.jsonl", recursive=True)[0], "data/processed/")
!nvidia-smi --query-gpu=name --format=csv
!python embeddings.py todas
shutil.copy("data/processed/embeddings/bertimbau.npz", "/kaggle/working/")
```

5. Descarregar `bertimbau.npz` do painel **Output** (à direita, `/kaggle/working`).

## Plano B, sem GPU: só o mínimo, em CPU

`python embeddings.py minimo` calcula as versões original e principal (normalizada sem nomes nem acentos) no
desenvolvimento e a principal no teste: cerca de 30 600 excertos, 6 a 7 horas numa CPU. É o mínimo aprovado pelo
grupo a 30-11 (BERT só em 2 versões no passo 4). Correr de noite, com o computador ligado à corrente e sem
suspender.
