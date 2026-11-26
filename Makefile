.PHONY: all validate test build serve
all: validate test build
validate: ; python -m caf_crosswalk validate
test: ; python -m unittest discover -s tests -v
build: ; python -m caf_crosswalk diagrams && python -m caf_crosswalk report
serve: ; python -m caf_crosswalk serve
