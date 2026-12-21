# Makefile for OntoUML DirectKG v1.0.0 Technical Report (report-v2)
MAIN = main
OUT_PDF = ontouml-directkg-v1.0.0-technical-report-v2.pdf

.PHONY: all pdf fallback clean distclean

all: pdf

pdf:
	latexmk -pdf -interaction=nonstopmode -halt-on-error $(MAIN).tex
	cp $(MAIN).pdf $(OUT_PDF)

fallback:
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN).tex
	biber $(MAIN)
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(MAIN).tex
	cp $(MAIN).pdf $(OUT_PDF)

clean:
	latexmk -C $(MAIN).tex
	rm -f $(MAIN).bbl $(MAIN).bcf $(MAIN).run.xml $(MAIN).blg $(MAIN).log

distclean: clean
	rm -f $(OUT_PDF)
