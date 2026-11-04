.PHONY: corpus caracterizacao test

corpus:
	python corpus.py all

caracterizacao:
	python caracterizacao.py

test:
	pytest -q
