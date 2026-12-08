# Workflows для AI-агента

Это YAML-описания операций для чтения агентом, не конфигурация исполняемого workflow engine. Пути относительно корня checkout. Входы, scope и новая папка проверяются до чтения. Секреты не передаются как inputs. При каждом ненулевом exit code прекратите зависимые действия; используйте [диагностику](../06-troubleshooting/diagnostics.md).

## Локальная демонстрация

```yaml
workflow_id: offline_demo
title: "Проверить локальную установку"
description: "Создать и проверить встроенный синтетический набор"
preconditions:
  - "Python >=3.11; версия команды соответствует проверяемому пакету"
  - "Пользователь разрешил локальную запись; out/ru-demo не существует"
inputs:
  - name: output_folder
    type: path
    required: true
steps:
  - id: doctor
    action: "test-data-agent doctor"
    verification: "exit code 0; smoke пройден"
    on_failure: "Исправить окружение; не обращаться к внешним системам"
  - id: generate
    action: "test-data-agent demo --output out/ru-demo"
    verification: "exit code 0; 12 customers; manifest и validation существуют"
    on_failure: "Сохранить безопасную ошибку; выбрать новый output при конфликте"
  - id: verify
    action: "Прочитать локально manifest и validation_report"
    verification: "synthetic=true; source_rows_copied=false; validation_valid=true; seed=20260801; report.valid=true"
    on_failure: "Не принимать набор; прекратить передачу"
expected_outputs:
  - "out/ru-demo/customers.csv"
  - "out/ru-demo/dataset_spec.json"
  - "out/ru-demo/generation_manifest.json"
  - "out/ru-demo/validation_report.json"
requires_human_approval: false
```

`requires_human_approval: false` означает отсутствие дополнительного approval внутри уже разрешённой локальной демонстрации. Оно не расширяет разрешения пользователя.

## CSV с точным review перед генерацией

```yaml
workflow_id: plan_csv_review
title: "Создать CSV через проверенный план"
description: "Подготовить spec, получить review точного отпечатка, затем сгенерировать и проверить"
preconditions:
  - "Разрешён вход examples/csv_quickstart/customers.csv и запись out/ru-agent"
  - "Вход вымышленный; workspace не существует; seed=12345 и count=25 согласованы"
inputs:
  - name: source_csv
    type: path
    required: true
  - name: workspace
    type: path
    required: true
  - name: reviewed_spec_sha256
    type: string
    required: false
steps:
  - id: plan
    action: "test-data-agent agent-plan examples/csv_quickstart/customers.csv --workspace out/ru-agent --count 25 --seed 12345 --format csv"
    verification: "exit code 0; phase awaiting_approval; spec записан, данные ещё не созданы"
    on_failure: "Не продолжать; проверить путь, бюджеты и вход"
  - id: review
    action: "test-data-agent agent-review out/ru-agent --json; локально проверить dataset_spec.yaml"
    verification: "Проверены поля, sensitive, identifiers, диапазоны, связи; записан review.current_spec_sha256"
    on_failure: "Уточнить предметную область; после правок повторить review"
  - id: approval_gate
    action: "Показать человеку конкретный spec/checklist и fingerprint; получить review этого fingerprint"
    verification: "Согласование относится к текущему spec; source bytes не изменились"
    on_failure: "Остановиться до генерации; не считать молчание одобрением"
  - id: approve
    action: "Выполнить agent-approve out/ru-agent с --reviewed-spec-sha256, равным одобренному значению"
    verification: "exit code 0; статус сообщает завершение; manifest synthetic=true, source_rows_copied=false, validation_valid=true"
    on_failure: "Прочитать agent-status; при recovery_required использовать только его проверенный next action"
  - id: validate
    action: "Взять путь готовой папки из agent-status и выполнить validate с reviewed dataset_spec.yaml"
    verification: "exit code 0; report.valid=true; проверены все ожидаемые секции и count"
    on_failure: "Не принимать и не передавать набор"
expected_outputs:
  - "out/ru-agent/dataset_spec.yaml"
  - "Готовый набор и отчёты по путям из agent-status"
requires_human_approval: true
```

В YAML строки с `;` описывают последовательность действий, а не готовую shell-команду. Выполняйте каждое действие отдельно. `reviewed_spec_sha256` отсутствует при планировании и обязателен при approve. Нельзя автоматически взять свежий hash и считать его согласованным человеком.

## Профиль PostgreSQL

```yaml
workflow_id: postgres_profile_review
title: "Получить разрешённый профиль БД"
description: "Прочитать ограниченные агрегаты и подготовить spec без source rows"
preconditions:
  - "Человек подтвердил endpoint, TLS, read-only роль, schema/table/column scope и бюджеты"
  - "Extra postgres установлен; secret внедрён runtime и не выводится"
  - "Выходные файлы отсутствуют; назначение локальное и разрешённое"
inputs:
  - name: approved_database_scope
    type: configuration
    required: true
  - name: output_profile
    type: path
    required: true
steps:
  - id: local_check
    action: "test-data-agent doctor --require-extra postgres"
    verification: "exit code 0; проверка локальная, сетевой доступ не доказан"
    on_failure: "Исправить extra тем же Python"
  - id: profile
    action: "test-data-agent profile-postgres --output out/ru-postgres/profile.json"
    verification: "exit code 0; только согласованные entities/fields и агрегаты"
    on_failure: "Остановиться; не ослаблять scope/TLS; не возвращать driver text"
  - id: infer
    action: "test-data-agent infer-spec out/ru-postgres/profile.json --count 25 --output out/ru-postgres/dataset_spec.yaml"
    verification: "Spec создан; человек может проверить контракт; исходных строк нет"
    on_failure: "Уточнить метаданные; не брать row sample"
expected_outputs:
  - "out/ru-postgres/profile.json"
  - "out/ru-postgres/dataset_spec.yaml"
requires_human_approval: true
```

Этот workflow не разрешает генерацию по непроверенному spec или запись в БД. Живой пример **не проверен выполнением**. Trino-эквивалент и tool arguments: [MCP-инструкция](../04-advanced/mcp-integration.md) и [MCP Tools](../mcp_examples.md).

Для AI-предложения используйте локальный plan и [advisor exchange](../04-advanced/ai-integration.md). Перед внешней отправкой требуется отдельное согласование назначения и содержимого; после proposal — новый review. Для неопределённого запроса выберите безопасное планирование, остановитесь на первом отсутствующем обязательном факте и сообщите, что именно требуется.
