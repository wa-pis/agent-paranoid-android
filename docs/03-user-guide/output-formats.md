# Выбрать формат результата

## Для чего это нужно

Выберите формат, который принимает ваша тестовая система. Генерируемые файлы содержат новые строки; экспорт SQL не читает и не выгружает исходные строки.

## Что получится в результате

CSV, JSON, SQL, Parquet и отдельный PostgreSQL DDL+INSERT из одного spec.

## Предварительные требования

Установлен Python 3.11+ и пакет проекта. Терминал открыт в корне репозитория `agent-paranoid-android`; виртуальное окружение активно. Входы — только вымышленные файлы из репозитория. Папка назначения новая; есть права чтения входов и записи результата. Для команд ниже используйте macOS/Linux; в PowerShell вводите каждую команду одной строкой без `\`. Дополнительно установлен extra parquet; Bash для готового скрипта.

## Пошаговое выполнение

### Шаг 1. Сгенерируйте все форматы

**Что сделать:** Запустите существующий сценарий форматов.

**Где выполнить:** macOS/Linux, корень checkout.

**Команда или пример:**

```bash
bash examples/output_formats/run.sh out/ru-formats
```

**Что должно произойти:** Созданы подпапки csv, json, sql, parquet и postgres.sql.

**Как проверить:** В каждой подпапке есть manifest и validation_report.json.

**Если не получилось:** Если PyArrow отсутствует, установите .[parquet] в активное окружение; повторите в новой папке.

### Шаг 2. Проверьте доступные для чтения форматы

**Что сделать:** Повторите валидацию CSV, JSON и Parquet по тому же spec.

**Где выполнить:** Корень checkout.

**Команда или пример:**

```bash
test-data-agent validate examples/output_formats/dataset_spec.yaml out/ru-formats/csv
test-data-agent validate examples/output_formats/dataset_spec.yaml out/ru-formats/json
test-data-agent validate examples/output_formats/dataset_spec.yaml out/ru-formats/parquet
```

**Что должно произойти:** Прочитаны экспортированные данные.

**Как проверить:** Каждая команда возвращает 0.

**Если не получилось:** Не передавайте sql-папку в validate: обратное чтение SQL не является этим контрактом.

## Проверка результата

В manifest каждого набора проверьте synthetic=true, source_rows_copied=false и validation_valid=true. SQL здесь только сформирован; его исполнение на сервере в этом аудите не проверялось.

## Типичные ошибки

| Ошибка | Причина | Решение |
| --- | --- | --- |
| Отсутствует pyarrow / missing_dependency | Не установлен extra parquet | Установите `.[parquet]` и проверьте doctor --require-extra parquet. |
| SQL не читается validate | Валидатор читает данные, а не SQL-скрипты | Проверяйте bundle до экспорта; исполнение проверяйте только в разрешённой одноразовой БД. |

## Различия форматов

| Формат | Файлы | Ограничения |
| --- | --- | --- |
| csv | `<entity>.csv` | Текстовое представление; типы задаются spec |
| json | `<entity>.json` | Строки сущности в JSON |
| parquet | `<entity>.parquet` | Нужен PyArrow; отдельное optional extra |
| sql | `<entity>.sql` | Кавычки и INSERT; без CREATE TABLE |
| export-postgres-sql | Один `.sql` | Транзакция, CREATE TABLE, FK и INSERT; PostgreSQL |

Для одного формата выполните `test-data-agent generate examples/output_formats/dataset_spec.yaml --seed 271828 --format csv --output out/ru-one-format`. Команда сверена с parser; эквивалентный вызов исполняется скриптом выше.

`export-postgres-sql` создаёт файл, но не подключается к целевой БД. Сам файл содержит операции записи. Перед его исполнением человек должен проверить целевой сервер, базу, роли и SQL; используйте отдельную пустую тестовую БД. Создание файла не является разрешением на его исполнение.


## Следующий шаг

[Валидация](result-validation.md).
