# Path to unodit; override with `make unodit-zip UNODIT=/path/to/unodit.py`
UNODIT ?= ../../unodit/unodit.py

unodit-code:
	python "$(UNODIT)" -m 'sidebar_convert' -d "$(CURDIR)/extension" -a 'LibreThinker' -p 1

unodit-files:
	python3 "$(UNODIT)" -m 'sidebar_files' -d "$(CURDIR)/extension" -a 'LibreThinker' -p 1

unodit-zip:
	python3 "$(UNODIT)" -m 'sidebar_oxt' -d "$(CURDIR)/extension" -a 'LibreThinker' -p 1
	mkdir -p dist
	mv "extension/LibreThinker''.oxt" dist/LibreThinker.oxt
