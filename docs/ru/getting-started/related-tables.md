# Связанные таблицы

[English](../../getting-started/related-tables.md) · Русский

Вымышленный e-commerce пример создаёт `customers → orders → order_items`.
Работайте из checkout с пакетом, установленным в активное Python-окружение.
Выберите новую выходную папку; база данных, AI-провайдер и реальные данные
не нужны.

## Профилирование и вывод спецификации

```bash
test-data-agent profile-example examples/relational_csv/input \
  --no-cache --output out/relational/profile.json

test-data-agent infer-spec out/relational/profile.json \
  --count 12 \
  --decimal-fields examples/relational_csv/decimal-fields.yaml \
  --output out/relational/inferred_dataset_spec.yaml
```

Профиль содержит метаданные трёх сущностей. Десятичные декларации задают независимо
написанные вымышленные границы, а не выводят min/max исходных денежных значений.

## Проверка контракта

```bash
python examples/relational_csv/configure_spec.py \
  out/relational/inferred_dataset_spec.yaml \
  out/relational/dataset_spec.yaml
```

Проверка этого примера отклоняет выведенную обратную связь `order_items → orders`
и старую построчную формулу суммы заказа, сохраняя их как отклонённых кандидатов.
Она подтверждает существующий native aggregate mapping: `orders.amount` равен
сумме его `order_items.line_total`, включая ноль для заказа без позиций.
Клиентский агрегат суммирует заказы этого клиента. Деньги используют точный
`DECIMAL(8,2)`; количество и цена в заказе остаются отдельными синтетическими
атрибутами.

Проверьте `dataset_spec.yaml`: число строк, первичные ключи, чувствительность,
распределения, границы дат, связи и ограничения. Должны быть две активные связи:
`orders.customer_id → customers.customer_id` и
`order_items.order_id → orders.order_id`. Confidence вывода не является
одобрением бизнес-модели. Для нового домена самостоятельно проверьте кандидата
и задайте настоящие бизнес-правила до генерации; готовый скрипт проверки
применим только к вымышленному примеру.

## Генерация и повторная валидация

```bash
test-data-agent generate out/relational/dataset_spec.yaml \
  --seed 24680 --format csv \
  --business-rules examples/relational_csv/rules.yaml \
  --output out/relational/generated

test-data-agent validate out/relational/dataset_spec.yaml out/relational/generated \
  --business-rules examples/relational_csv/rules.yaml \
  --output out/relational/revalidation_report.json
```

Ожидаются по 12 строк в `customers.csv`, `orders.csv` и `order_items.csv`.
Manifest должен содержать `synthetic=true`, `source_rows_copied=false` и
`validation_valid=true`. Идентификаторы создаются заново, дочерние ключи ссылаются
на созданных родителей. Повторная валидация использует ту же спецификацию и
бизнес-правила, сохраняя `generated/validation_report.json`. Для следующего
повтора выберите новое имя отчёта.

## Независимая проверка сохранённых данных и ETL

```bash
python examples/relational_csv/check_etl.py out/relational/generated
```

Проверка перечитывает сохранённый результат, проверяет PK/FK, сверяет каждую
позицию точной формулой `quantity * unit_price` и каждый заказ с суммой его
позиций, затем загружает данные в новую SQLite в памяти с деньгами в целых
копейках. SQLite повторяет групповую сверку, включая пустые заказы. Должны быть
отклонены четыре неверные правки: два внешних ключа, формула позиции и обратный
порядок дат. Ожидаются `financial_totals_reconciled=true`,
`rejected_invalid_mutations=4` и по 12 строк на таблицу. Проверка возвращает
только счётчики и закрывает временную базу.
Этот автоматический прогон не является внешним пользовательским пилотом и не
доказывает соответствие выведенного контракта новому бизнесу.

## Полный пример и восстановление

```bash
bash examples/relational_csv/run.sh out/relational-example
python examples/relational_csv/check_etl.py out/relational-example/generated
```

Скрипт повторяет все этапы для вымышленной фикстуры с seed `24680`.
Используйте новую папку; не перезаписывайте сохранённые свидетельства. При ошибке
валидации локально проверьте отчёт и контракт. После изменения входов используйте
`--no-cache`: кеш метаданных учитывает файлы и разрешения, но не является
криптографическим доказательством неизменности. Вывод правил использует не более
заданного `--rule-sample-rows` (по умолчанию 50 000).

Для явно проверенного нечувствительного enum в новом staged workflow добавьте
тот же field-scoped `--local-category orders.status` при профилировании.
Свободный текст `orders.cancellation_reason` не подходит. Исключение не копирует
исходные строки и не раскрывает категории внешним advisors или default MCP.
См. [профили и спецификации](../concepts/profiles-and-specs.md) и
[scorecard пилота — English](../../getting-started/product-validation-pilot.md#pilot-scorecard).
