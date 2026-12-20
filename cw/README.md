# Курсовая работа по АиСД — Вариант 4.6

**Тема:** Каталог тарифов  

**Уровень:** Хорошо (вариант `4.6`)  

**Автор:** Riazanov Andrei

**Язык реализации:** Python 3.12

## Структура проекта

- `src/main.py` — консольный интерфейс и точка входа
- `src/tests.py` — набор воспроизводимых тестов для проверки операций, граничных случаев, обработки ошибок и сохранения баланса дерева.
- `src/modules/avl.py` — самобалансирующееся АВЛ-дерево.
- `src/modules/benchmark.py` — замеры времени выполнения операций и расхода памяти.
- `README.md` — описание проекта и примеры запуска.

## Запуск

Все команды ниже выполняются из каталога `src`:
```bash
cd src
```

### Основная программа
```bash
python3 main.py
```


### Тесты
```bash
pytest tests.py
```

### Исследование и графики
Для построения графиков требуется `matplotlib`:
```bash
python3 modules/benchmark.py
```

---

## Примеры запуска

### Пример 1. Цены и диапазон

**Команда запуска:**
```bash
cd src
python3 main.py
```

**Ввод (`stdin`):**
```text
1
5
PUT tea 100
PUT soup 300
PUT cake 200
RANGE cake soup
LOWER su
```

**Вывод (`stdout`):**
```text
Course work for option 4.6, created by Riazanov Andrei.
OK
OK
OK
ITEMS 2
cake 200
soup 300
VALUE tea 100
```


### Пример 2. Обновление и пустая выборка

**Команда запуска:**
```bash
cd src
python3 main.py
```

**Ввод (`stdin`):**
```text
1
5
PUT tea 100
PUT tea 120
GET tea
RANGE a b
LOWER z
```

**Вывод (`stdout`):**
```text
Course work for option 4.6, created by Riazanov Andrei.
OK
OK
VALUE 120
ITEMS 0
NONE
```


### Пример 3. Неверный диапазон и обработка ошибок

**Команда запуска:**
```bash
cd src
python3 main.py
```

**Ввод (`stdin`):**
```text
1
4
PUT tea 100
RANGE z a
DEL soup
GET tea
```

**Вывод (`stdout`):**
```text
Course work for option 4.6, created by Riazanov Andrei.
OK
Error: RANGE
Error: NOT_FOUND
VALUE 100
```
