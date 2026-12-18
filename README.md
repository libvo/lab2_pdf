# lab2_pdf

## Подготовка окружения

1. Клонирование репозитория
```shell
$ git clone https://github.com/libvo/lab2_pdf.git && cd lab2_pdf
```
2. Установка пакетов
```shell
$ sudo apt install python3-pip
$ sudo apt install hashcat
$ curl -L -o pdf2john.py https://raw.githubusercontent.com/openwall/john/bleeding-jumbo/run/pdf2john.py
$ python3 -m pip install pikepdf  --break-system-packages
$ pip install --user pyhanko --break-system-packages
```

## Запуск замера
```shell
$  python3 bench.py

=== data/500.txt (500 строк) ===
  [1/3] check=2.369s hashcat=4.670s
  [2/3] check=1.935s hashcat=4.472s
  [3/3] check=4.216s hashcat=4.140s
  avg: check=2.84s hashcat=4.4273s

=== data/1000.txt (1000 строк) ===
  [1/3] check=8.042s hashcat=4.166s
  [2/3] check=0.447s hashcat=4.000s
  [3/3] check=4.753s hashcat=4.161s
  avg: check=4.4141s hashcat=4.1091s

...
```
