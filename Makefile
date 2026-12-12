.PHONY: all
all: build/coil_check

build/coil_check: third_party/coilbench/check.c
	@mkdir -p build
	$(CC) -O2 -Wall -Wextra $< -o $@
