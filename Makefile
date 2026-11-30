.PHONY: tudo corpus caracterizacao preprocessamento embeddings classificacao extracao test

# o pipeline todo, por ordem (os vetores do BERT, se faltarem, calculam-se dentro da classificação)
tudo: corpus caracterizacao preprocessamento classificacao

corpus:
	python corpus.py all

caracterizacao:
	python caracterizacao.py

preprocessamento:
	python preprocessamento.py

# com GPU: os vetores das 5 versões do texto de uma vez (ver docs/colab_embeddings.md)
embeddings:
	python embeddings.py todas

classificacao:
	python classificacao.py

# depois da anotação à mão em anotacao/
extracao:
	python extracao.py avaliar

test:
	pytest -q
