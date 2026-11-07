.PHONY: corpus caracterizacao preprocessamento test

corpus:
	python corpus.py all

caracterizacao:
	python caracterizacao.py

preprocessamento:
	python preprocessamento.py

test:
	pytest -q
