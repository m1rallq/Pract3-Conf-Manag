#!/bin/bash
# Демонстрация ассемблирования и выполнения.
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

echo
echo '=== Копирование массива и дамп памяти ==='
bash run.sh -i examples/copy_array.asm -o copy_array.bin || exit 1
bash run.sh interpret -i copy_array.bin -o copy_array.csv -r 100 202 || exit 1
sed -n '1,4p' copy_array.csv
tail -n 3 copy_array.csv
