.PHONY: all build deb portable test clean run install

all: build

build:
	@chmod +x build.sh scripts/*.sh
	@./build.sh

deb:
	@chmod +x scripts/build-deb.sh
	@./scripts/build-deb.sh

portable:
	@chmod +x scripts/build-portable.sh
	@./scripts/build-portable.sh

test:
	@python3 -m unittest discover -s tests -v

run:
	@python3 app.py

install:
	@chmod +x scripts/build-portable.sh
	@./scripts/build-portable.sh
	@cd build/portable-stage/battery-monitor-1.1.0-linux && ./install.sh

clean:
	@rm -rf build/ dist/ *.pyc __pycache__ */__pycache__
	@echo "Cleaned build artifacts."
