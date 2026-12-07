PYTHON ?= python3
ASM = $(PYTHON) src/assembler.py
VM = $(PYTHON) src/interpreter.py

.PHONY: test examples clean

test:
	$(PYTHON) -m unittest discover -s tests -t .

examples:
	mkdir -p build
	$(ASM) examples/spec_test.json build/spec_test.bin --test
	$(ASM) examples/copy_array.json build/copy_array.bin
	$(VM) build/copy_array.bin build/copy_array.xml 0 14
	$(ASM) examples/bswap_demo.json build/bswap_demo.bin
	$(VM) build/bswap_demo.bin build/bswap_demo.xml 0 4
	$(ASM) examples/bswap_vector_1.json build/bswap_vector_1.bin
	$(VM) build/bswap_vector_1.bin build/bswap_vector_1.xml 0 6
	$(ASM) examples/bswap_vector_2.json build/bswap_vector_2.bin
	$(VM) build/bswap_vector_2.bin build/bswap_vector_2.xml 0 6
	$(ASM) examples/bswap_vector_3.json build/bswap_vector_3.bin
	$(VM) build/bswap_vector_3.bin build/bswap_vector_3.xml 0 6

clean:
	rm -rf build
