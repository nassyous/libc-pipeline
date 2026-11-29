# Compile et lance un test C à la main, sans passer par le pipeline.
#   make -C tests FUNC=strlen                       # teste workspace/my_strlen.c
#   make -C tests FUNC=strlen SRC=fixtures/ok.c     # teste un autre fichier

FUNC    ?= strlen
SRC     ?= ../workspace/my_$(FUNC).c
BUILD   := ../workspace/build
BIN     := $(BUILD)/test_my_$(FUNC)

CC      := gcc
CFLAGS  := -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all -g

.PHONY: test clean

test: $(BIN)
	./$(BIN)

$(BIN): test_$(FUNC).c $(SRC) | $(BUILD)
	$(CC) $(CFLAGS) $^ -o $@

$(BUILD):
	mkdir -p $@

clean:
	rm -rf $(BUILD)
