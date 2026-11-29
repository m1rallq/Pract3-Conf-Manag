#!/bin/bash
# Демонстрация этапа 1: промежуточное представление и ошибки.
cd "$(dirname "$0")/.." || exit 1

echo "=================================================================="
echo "  examples/spec_tests.asm — тесты из спецификации"
echo "=================================================================="
cat examples/spec_tests.asm
echo
echo "\$ ./run.sh -i examples/spec_tests.asm -o spec.bin -t"
bash run.sh -i examples/spec_tests.asm -o spec.bin -t

echo
echo "=================================================================="
echo "  examples/program.asm — пример программы"
echo "=================================================================="
echo "\$ ./run.sh -i examples/program.asm -o program.bin -t"
bash run.sh -i examples/program.asm -o program.bin -t

echo
echo "=================================================================="
echo "  Ошибки"
echo "=================================================================="
for file in examples/errors/*.asm; do
    echo
    echo "\$ cat $file"
    cat "$file"
    echo "\$ ./run.sh -i $file -o err.bin"
    bash run.sh -i "$file" -o err.bin
    echo "(код выхода: $?)"
done
