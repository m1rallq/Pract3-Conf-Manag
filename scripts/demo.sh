#!/bin/bash
<<<<<<< Updated upstream
# Демонстрация этапа 2: тесты спецификации, пример программы, ошибки.
=======
# Демонстрация ассемблирования и выполнения.
>>>>>>> Stashed changes
cd "$(dirname "$0")/.." || exit 1

echo "=================================================================="
echo "  examples/spec_tests.asm — тесты из спецификации"
echo "=================================================================="
cat examples/spec_tests.asm
echo
echo "\$ ./run.sh -i examples/spec_tests.asm -o spec.bin -t"
bash run.sh -i examples/spec_tests.asm -o spec.bin -t
echo
echo "\$ od -An -tx1 spec.bin      # содержимое двоичного файла"
od -An -tx1 spec.bin

echo
echo "=================================================================="
echo "  examples/program.asm — пример программы"
echo "=================================================================="
echo "\$ ./run.sh -i examples/program.asm -o program.bin"
bash run.sh -i examples/program.asm -o program.bin
echo "размер program.bin: $(wc -c < program.bin) байт"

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
<<<<<<< Updated upstream
rm -f spec.bin program.bin err.bin
=======

echo
echo '=== Копирование массива и дамп памяти ==='
bash run.sh -i examples/copy_array.asm -o copy_array.bin || exit 1
bash run.sh interpret -i copy_array.bin -o copy_array.csv -r 100 202 || exit 1
sed -n '1,4p' copy_array.csv
tail -n 3 copy_array.csv
>>>>>>> Stashed changes
