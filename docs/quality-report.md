# Аудит и проверка русскоязычной документации

Дата: **22 октября 2026 года**. Объект: исходный код `agent-paranoid-android` 1.5.0 из текущего checkout. Изменения касаются документации и навигации; runtime, публичные API, безопасность и зависимости не менялись. Поэтому отдельное изменение OpenSpec для поведения не создавалось. Уже существующая неотслеживаемая папка `openspec/changes/mcp-client-workflow-1-6-rc2/` оставлена без изменений.

## Этапы и источники

1. Исследованы pyproject.toml, README, навигация MkDocs, getting-started, reference, how-to, примеры и профильные agent-guides.
2. Сопоставлены parser CLI, модели core, публичный Python API, границы application/transport, генерация, валидация и конфигурация баз.
3. Созданы восемь русскоязычных разделов с маршрутом от демо до agent workflows. Англоязычные материалы сохранены; сложные вложенные контракты связаны с подробными действующими справочниками.
4. Примеры запущены на вымышленных fixtures. Выполнена проверка ссылок, focused tests и сборка сайта; результаты ниже.

Иерархия доказательств: код → тесты → выполненные примеры → документация. Непроверенный сетевой сценарий не считается выполненным по наличию текста или fake-теста.

## Условия воспроизведения

- ОС: macOS 26.6.2, arm64 (строка platform: `macOS-26.6.2-arm64-arm-64bit`).
- Python: CPython 3.11.2, существующее `.venv` с доступными optional dependencies.
- Исходный код: 1.5.0. Установленный console script в исходном окружении сообщал **1.4.0**, поэтому напрямую для проверки текущей версии не использовался.
- Для текущих исходников: `PYTHONPATH=src .venv/bin/python -m test_data_agent.cli ...`. Для Bash-примеров дополнительно `TDA_PYTHON="$PWD/.venv/bin/python"`.
- Проверочные выходы: новые папки `/private/tmp/apa-ru-docs-20261022/` и `/private/tmp/apa-ru-docs-exact-20261022/`. `/tmp` на этой ОС — symlink и был отклонён защитой путей; канонический `/private/tmp` прошёл.
- Для блоков из русских страниц использована локальная console-обёртка, вызывающая тот же интерпретатор с `-m test_data_agent.cli`. Единственная замена в командах: `out/ru-*` на новую абсолютную папку проверки. Внутренние JSON/CSV проверки также использовали заменённые пути.

Это проверка текущих исходников в доступном окружении, **не** проверка свежей установки wheel из PyPI.

## Проверенные примеры

Все строки таблицы относятся к ОС/Python/версии выше. Блоки терминального вывода в инструкциях не выдумывались; ожидаемые свойства проверяются по exit code, assert и артефактам.

| Сценарий | Команда проверки | Фактический результат |
| --- | --- | --- |
| Версия | `PYTHONPATH=src .venv/bin/python -m test_data_agent.cli --version` | 1.5.0 |
| Doctor | `PYTHONPATH=src .venv/bin/python -m test_data_agent.cli doctor` | Smoke и локальные extras ok; код 0 |
| Отдельные этапы CSV | `PYTHONPATH=src TDA_PYTHON="$PWD/.venv/bin/python" bash examples/csv_quickstart/run.sh /private/tmp/apa-ru-docs-20261022/csv` | 25 customers; повторная валидация успешна |
| Связанные таблицы и правила | `PYTHONPATH=src TDA_PYTHON="$PWD/.venv/bin/python" bash examples/relational_csv/run.sh /private/tmp/apa-ru-docs-20261022/related` | 12 customers, 12 orders; валидация успешна |
| Форматы и SQL-файл | `PYTHONPATH=src TDA_PYTHON="$PWD/.venv/bin/python" bash examples/output_formats/run.sh /private/tmp/apa-ru-docs-20261022/formats` | CSV/JSON/SQL/Parquet и postgres.sql созданы; SQL не исполнялся |
| Русские пошаговые инструкции | 26 bash-блоков из first-run, quickstart, basic-workflow, csv-generation, configuration, output-formats, result-validation, business-rules, ai-integration, diagnostics | Все блоки завершились кодом 0; manifest, count, повторяемость CSV, повторное чтение форматов и business valid проверены |
| Локальный AI workflow | `agent-plan`, `agent-review`, `agent-status --json`, `agent-advisor-request --exchange` из AI-инструкции | awaiting_approval; exchange записан локально; provider не вызывался; approve не выполнялся |
| Python API | Блок Python из [архитектуры](05-reference/architecture.md) | 3 checks, validate.valid=true, python API: ok |

Скрипт одноразовой проверки извлекал bash-блоки до раздела «Проверка результата» из перечисленных страниц. Не включал установку, live DB, MCP-клиент или provider. При повторе используйте новую папку: существующие результаты защищены от перезаписи.

## Найденные расхождения и проблемы

| Наблюдение | Действие |
| --- | --- |
| Console script 1.4.0 при checkout 1.5.0 | Проверки переведены на текущий src; в установку и диагностику добавлена сверка путей и версии |
| `/tmp` отклонён как unsafe filesystem path на macOS | Использован канонический `/private/tmp`; причина и безопасный способ описаны |
| PostgreSQL how-to отрицал date-bound поддержку query-source | Узкая оговорка исправлена по текущим sql_query модулям и temporal-bound тестам; для derived/sensitive выходов bounds по-прежнему подавляются |
| README и подробные docs были преимущественно английскими | Добавлен самостоятельный русский маршрут без удаления полезных материалов |
| В workspace уже есть дополнительная активная папка OpenSpec | Существующий тест перечисляет точное старое множество папок и падает; пользовательская папка и тест не изменены |

## Непроверенные возможности

**Не проверены выполнением:** установка из индекса или нового чистого окружения; Windows/Linux; живые PostgreSQL и Trino; credentials/TLS/квоты внешних AI; GigaChat и OpenAI сетевые вызовы; UI конкретного MCP-клиента; исполнение postgres.sql в сервере; ручное восстановление после падения/сбоя питания. Для проверки нужны изолированная среда, явный scope и отдельные live acceptance checks.

Source-preserving selective transformation не объявлена работающим публичным CLI/MCP. Статистическая анонимность, полнота восстановленных бизнес-правил и совпадение байтов между любыми окружениями не обещаются.

## Контроль качества

Практические инструкции включают назначение, результат, требования, последовательные шаги, место запуска, ожидаемое поведение, критерий успеха, восстановление при ошибке и следующий шаг. Концепции и справочники отделены от инструкций. Agent workflows содержат проверяемые preconditions, inputs, verification, on_failure, outputs и approval gates.

Проверены локальные ссылки и YAML workflows; sensitive inputs не использованы, production fixtures не создавались. Человеческий тест с независимым новичком не проводился; это остаётся рекомендацией для дальнейшего улучшения. Автоматические проверки не заменяют такую проверку понятности.

Рекомендуемые следующие работы: чистая установка на каждой поддерживаемой ОС, live smoke только на вымышленных данных, проверка конкретного MCP-клиента и отдельный пользовательский walkthrough. При изменении CLI обновляйте встроенную справку русского справочника по parser и повторяйте примеры.

## Результаты автоматических проверок

- `PYTHONPATH=src .venv/bin/python -m pytest tests/test_documentation.py tests/test_cli_parser_contract.py tests/test_postgres_temporal_bounds.py tests/test_sql_query_profiling.py tests/test_sql_query_temporal_bounds.py tests/test_mcp_sdk_roundtrip.py -q`: **100 passed, 1 failed**. Единственное падение — `test_completed_openspec_changes_are_archived_and_baselined`: тест ожидает точный список папок без уже существующей `mcp-client-workflow-1-6-rc2`. Проверка локальных ссылок прошла.
- `PYTHONPATH=src .venv/bin/python -m mkdocs build --strict --site-dir /private/tmp/apa-ru-site-20261022`: успешно, без предупреждений. `docs/README.md` оставлен входом для репозитория и явно исключён из сборки; главная русская страница сайта — `ru.md`. Это устраняет конфликт README/index в MkDocs.
- Все три YAML workflow разобраны через `yaml.safe_load`; проверены обязательные поля и verification/on_failure каждого шага.
- Проверено наличие единой структуры всех основных практических инструкций; `git diff --check` прошёл.

## Созданные и изменённые файлы

Создано 30 Markdown-файлов. Список ниже одновременно служит навигацией по результату.

- `README.md`: входная страница репозитория, исключена из сайта из-за конфликта с index.
- [ru.md](ru.md)
- [quality-report.md](quality-report.md)
- [01-introduction/capabilities.md](01-introduction/capabilities.md)
- [01-introduction/overview.md](01-introduction/overview.md)
- [01-introduction/terminology.md](01-introduction/terminology.md)
- [02-getting-started/first-run.md](02-getting-started/first-run.md)
- [02-getting-started/installation.md](02-getting-started/installation.md)
- [02-getting-started/quickstart.md](02-getting-started/quickstart.md)
- [02-getting-started/requirements.md](02-getting-started/requirements.md)
- [03-user-guide/basic-workflow.md](03-user-guide/basic-workflow.md)
- [03-user-guide/configuration.md](03-user-guide/configuration.md)
- [03-user-guide/csv-generation.md](03-user-guide/csv-generation.md)
- [03-user-guide/output-formats.md](03-user-guide/output-formats.md)
- [03-user-guide/result-validation.md](03-user-guide/result-validation.md)
- [04-advanced/ai-integration.md](04-advanced/ai-integration.md)
- [04-advanced/business-rules.md](04-advanced/business-rules.md)
- [04-advanced/database-integration.md](04-advanced/database-integration.md)
- [04-advanced/mcp-integration.md](04-advanced/mcp-integration.md)
- [05-reference/architecture.md](05-reference/architecture.md)
- [05-reference/cli-reference.md](05-reference/cli-reference.md)
- [05-reference/configuration-reference.md](05-reference/configuration-reference.md)
- [06-troubleshooting/common-errors.md](06-troubleshooting/common-errors.md)
- [06-troubleshooting/diagnostics.md](06-troubleshooting/diagnostics.md)
- [06-troubleshooting/faq.md](06-troubleshooting/faq.md)
- [07-security/data-safety.md](07-security/data-safety.md)
- [07-security/limitations.md](07-security/limitations.md)
- [08-agent-guides/agent-instructions.md](08-agent-guides/agent-instructions.md)
- [08-agent-guides/agent-safety-rules.md](08-agent-guides/agent-safety-rules.md)
- [08-agent-guides/agent-workflows.md](08-agent-guides/agent-workflows.md)

Изменены четыре существующих файла:

- Корневой `README.md`: добавлена ссылка на русский раздел.
- [index.md](index.md): добавлена ссылка на русский маршрут.
- [how-to/postgresql.md](how-to/postgresql.md): исправлена оговорка о temporal bounds query-source.
- `mkdocs.yml`: добавлена русская навигация и исключение README, конфликтующего с index.

На этапе первоначального аудита коммит и публикация сайта не выполнялись. Исходный код и существующие пользовательские изменения не редактировались.

## Проверка перед коммитом

Повторно сверены справка CLI с текущим parser, YAML workflows, ссылки, навигация и утверждение о temporal bounds с кодом и тестами. В меню первых шагов исправлен порядок чтения: требования → установка → первый запуск → быстрый старт. Состав коммита ограничен Markdown-документацией и `mkdocs.yml`; посторонняя папка OpenSpec исключена.
