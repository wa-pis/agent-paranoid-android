# Команды CLI

В development после stable 1.8.2 оценка размера использует ревизию модели 2:
ширина синтетических идентификаторов учитывает эффективный seed (по умолчанию
0), домены, число строк и фиксированные пулы. Это ограниченная арифметика
метаданных без генерации строк. Логический размер INTEGER остаётся равным
8 байтам, строковые ключи учитываются по UTF-8. Старые отчёты ревизии 1 читаются,
кеши калибровки прежней ревизии обновляются. Диапазоны неопределённости,
эвристика служебных файлов и лимиты выполнения сохранены; формулы и связи
могут изменить ширину значений. См. [сравнение и ограничения](../../development/1.9.0-identifier-forecast.md).

[English](../../reference/cli.md) · Русский

Команда пакета — test-data-agent. Справка установленной версии является точным источником options:

```bash
test-data-agent --version
test-data-agent --help
```

Для конкретной команды используйте test-data-agent COMMAND --help. Вызов без команды показывает доступные операции и безопасные начальные действия, затем возвращает 0.

Изменение в разработке, ещё не выпущено: команды сохранения профиля,
вывода спецификации, отчёта о связях и экспорта PostgreSQL SQL передают
`--overwrite` до атомарной записи. Без этого флага сохраняется файл другого
процесса, появившийся после предварительной проверки или непосредственно при
установке результата. Явное разрешение сохраняет прежнюю замену файла.
Исправление не меняет уже установленные выпуски и не разрешает заменять входы.

Изменение в разработке, ещё не выпущено: `validate --output` отклоняет путь,
совпадающий со спецификацией, внешними бизнес-правилами или существующей записью
каталога набора, включая жёсткие ссылки, даже с `--overwrite`. Выбирайте отдельный
путь отчёта. Явная перезапись независимого внешнего отчёта и создание нового
отчёта внутри обычного набора сохраняются вместе с дедлайном и атомарной записью.

## Генерация и проверка

| Команда | Назначение | Результат |
| --- | --- | --- |
| demo | Встроенный вымышленный пример | Синтетический CSV bundle |
| profile-csv | Один CSV | Безопасный profile JSON |
| profile-parquet | Один Parquet с extra parquet | Безопасный profile JSON |
| profile-example | Папка CSV, файл на сущность | Relational profile JSON |
| infer-spec | Вывод проверяемого DatasetSpec | YAML/JSON spec |
| generate-from-csv | Сокращённый путь одной таблицы | Файл и проверочные артефакты |
| generate-from-example | Сокращённый путь связанных таблиц | Bundle |
| generate | По spec или безопасному профилю | Файл или bundle |
| validate | Проверка bundle по spec | Validation report |

Стабильная 1.8.2 предоставляет `generate --stream-csv [--workers 1..4]` и
`doctor --require-extra profiling`. Эти опции отсутствуют
в стабильной 1.7.1. См. [статус выпуска](../../1.8.2-release-status.md) и
[ограничения потокового CSV — English](../../how-to/parallel-generation.md).

### Импорт JSON Schema (локально, ещё не выпущен)

`import-json-schema` доступна только в локальной версии кода в разработке.
Опубликованный стабильный пакет `1.8.2` этой команды не содержит.
Команда читает метаданные схемы и сохраняет JSON-кандидат `DatasetSpec`
для рассмотрения:

```bash
test-data-agent import-json-schema schema.json \
  --entity widgets --count 100 --seed 7 --output dataset_spec.json
```

Локальный входной путь и все четыре параметра обязательны. `--count` должен
быть положительным, `--seed` — неотрицательным, в пределах действующих лимитов
генерации. Выберите новый путь `.json`: существующий файл и путь, совпадающий
со входом, отклоняются. Символические ссылки и входы/выходы, не являющиеся
обычными файлами, запрещены. Нет `--overwrite`, передачи документа через
stdin/stdout или автоматической генерации.

Схема должна явно задавать `$schema` как
`https://json-schema.org/draft/2020-12/schema`, `type: object` и
`additionalProperties: false`. Все свойства обязательны и не допускают null.
Поддерживается одна сущность с плоскими полями:

- `boolean` с явным синтетическим допущением 50/50;
- `integer` с включительными `minimum` и `maximum` от -1 000 000 до
  1 000 000; кандидат содержит соответствующие правила проверки;
- `string` с явными `minLength` и `maxLength` от 1 до 256.

Необязательные поля, null/type unions, `number`, вложенные объекты/массивы,
ссылки, разрешение URI, enum, константы, defaults, examples, аннотации и все
остальные неподдерживаемые ключевые слова отклоняются. Поддерживаемые ограничения
переносятся в действующие правила генерации и нормализации DatasetSpec.
Проверки приватности также могут отклонить схему.

Импорт переносит ограничения генерации и не добавляет строгую проверку исходных
JSON-значений по JSON Schema. Последующая проверка DatasetSpec принимает `0`/`1`
и логический текст, например `"true"`, для boolean-полей, а также целочисленный
текст, например `"3"`, для integer-полей; число с плавающей точкой без дробной
части, например `3.0`, может быть отклонено. Сводка импорта схемы с boolean- или
integer-полями содержит фиксированное допущение `datasetspec_scalar_coercion`;
сводка для схемы только со string-полями его не содержит. Обычная генерация в
режиме valid создаёт строки с правильными типами в заданных пределах и с
допустимой длиной текста. Null и пустые строки остаются недопустимыми для всех
поддерживаемых non-nullable полей.

Лимиты входа: 256 KiB, глубина 8, 4 096 декодированных узлов и 128 свойств.
Имена сущности и свойств соответствуют `[A-Za-z_][A-Za-z0-9_]*` и содержат
не более 64 ASCII-символов; числовой токен — не более 64 ASCII-байт.
Более строгие настроенные лимиты и единый дедлайн действуют до сохранения кандидата.

Импорт не обращается к БД, сети или провайдеру и не создаёт строки.
Глобальный `--json` возвращает существующий конверт ответа со счётчиками,
фиксированными допущениями, `review_required: true` и выбранным путём артефакта.
Обычный, JSON и `--debug` вывод ошибок не раскрывает содержимое схемы.
Рассмотрите сохранённый кандидат и синтетические допущения перед отдельным
[запуском `generate`](../../reference/cli-workflows.md#reviewed-datasetspec).
Сохранение не одобряет набор и не подтверждает распределения исходных данных.

## Базы данных

| Команда | Назначение |
| --- | --- |
| profile-postgres | Ограниченный read-only профиль PostgreSQL |
| profile-query | Aggregate-only профиль виртуальной сущности из проверенного PostgreSQL/Trino SELECT |
| export-postgres-sql | Новый PostgreSQL DDL/INSERT script из проверенного контракта |

SQL export создаёт файл. Ни экспорт, ни validate сгенерированного SQL bundle не исполняют SQL в БД. Прямой команды profile-trino нет: используйте Trino MCP или документированный Python API.

## Review-first агент

| Команда | Назначение |
| --- | --- |
| agent-plan | Создать профиль и spec; остановиться до generation |
| agent-review | Metadata checklist и текущий fingerprint |
| agent-advise | Проверяемое предложение optional provider |
| agent-advisor-request | Локальный AdvisorRequest/Exchange |
| agent-advisor-apply | Проверить и применить proposal, сохранив review gate |
| agent-status | Прочитать фазу и next action |
| agent-approve | Генерация по конкретному одобренному spec |
| agent-recover | Проверить опубликованный checkpoint и завершить metadata без новых строк |

Локальный exchange не следует отправлять провайдеру без provider-safe projection. Review fingerprint не заменяет фактического рассмотрения spec человеком.

## Отдельная трансформация

Transform-review читает fixed source/policy/mappings и возвращает value-free решения и snapshot_sha256. --trace добавляет ограниченные ordinal events без literals. --decide редактирует уже валидную policy; SAVE не является approval. --edit-actions/--edit-formats требуют --decide.

Transform-approve — локальный controlling-TTY issuer receipt для eligible preservation. Transform-execute потребляет exact digest и matching receipt, когда сохранение требуется. Agents/MCP receipt не выдают.

Transform-batch имеет create, review, approve, validate, execute и query-execute. Создание profile не одобряет решения. Configured SQL acquisition захватывает разрешённые результаты один раз; дальнейшие session consumers используют frozen capture без reconnect, с конечными admission/expiry/cleanup budgets.

Вход review выбирается policy: CSV, ограниченный Parquet либо captured-query envelope, а не SQL-script. Mapping paths относительны policy. Native Parquet transformation имеет более узкий контракт, чем генерация Parquet; произвольные nested/timestamp shapes не обещаются.

Finite fictional stable campaign завершена с [записанными ограничениями](../../release-evidence-1.6.0.md); она не одобряет пользовательский набор или изменённую activation. Полные options и форматы: [оригинальный CLI contract — English](../../reference/cli.md). Готовый проверенный пример: [локальная трансформация](../how-to/transformation.md).

## Утилиты и aliases

Examples показывает рецепты; doctor выполняет локальный smoke; completion печатает сценарий оболочки; audit-verify проверяет HMAC log.

Profile-csv-folder — alias profile-example; generate-from-csv-folder — alias generate-from-example. Они сохраняют options канонических команд.

Далее: [workflow](cli-workflows.md), [JSON](cli-automation.md), [ошибки](cli-errors.md).
