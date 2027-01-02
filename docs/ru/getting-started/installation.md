# Установка

Кандидат `1.8.2rc2` опубликован; публичные артефакты проверены.
Точные идентификаторы и проверка документации после публикации записаны в
[статусе кандидата — English](../../1.8.2rc2-release-status.md).
Стабильная `1.8.2` опубликована; публичные артефакты проверены.
См. [статус — English](../../1.8.2-release-status.md) и первую принятую контрольную
точку документации — [C1 (`e6269d2`) — English](../../release-evidence-1.8.2.md#first-accepted-documentation-checkpoint-c1),
прошедшую отдельную публикацию и проверку. Последующие редакции требуют
собственных проверок.


[English](../../getting-started/installation.md) · Русский

Рекомендуемая стабильная версия — **1.8.2**. Нужны Python 3.11+, место для результата и отдельная рабочая папка. CI поддерживает CPython 3.11–3.15.

Стабильная `1.9.0` готовится локально и не опубликована в публичном индексе. См. [статус подготовки](../1.9.0-release-status.md). Команды ниже сохраняют проверенную 1.8.2.

Кандидат `1.9.0rc3` опубликован; публичные пакеты и образы проверены. См.
[статус](../1.9.0rc3-release-status.md), [изменения](../release-notes-1.9.0rc3.md)
и [свидетельства](../release-evidence-1.9.0rc3.md). Для отдельного окружения
используйте [точные pins](#candidate-evaluation) ниже. Основные pins остаются
на 1.8.2; документация проходит отдельную приёмку.

Кандидат `1.9.0rc2` опубликован; публичные пакеты и образы проверены.
Его [статус](../1.9.0rc2-release-status.md) и
[свидетельства](../release-evidence-1.9.0rc2.md) сохраняют собственные
идентификаторы прежнего кандидата. Последующие редакции документации проходят
отдельную приёмку. Кандидат `1.9.0rc1` опубликован;
публичные артефакты проверены. См. [его статус](../1.9.0rc1-release-status.md).
Основные команды ниже продолжают использовать стабильную `1.8.2`.


Перед установкой проверьте [статус выпуска](../../1.8.2-release-status.md).
Команды ниже используют опубликованную 1.8.2; для примеров с `examples/` нужен checkout той же версии.

Для `generate --stream-csv [--workers 1..4]` достаточно base. Дополнение
`profiling` нужно для точного подсчёта distinct в больших входных CSV через
DuckDB/Arrow, а не для генерации. Ограничения, fallback и отдельный seed stream
описаны в [руководстве по потоковому CSV — English](../../how-to/parallel-generation.md).

## Установка из PyPI

На macOS/Linux откройте терминал в выбранной рабочей папке и выполните по очереди:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "agent-paranoid-android==1.8.2"
test-data-agent --version
test-data-agent doctor
```

Ожидается версия 1.8.2 и doctor passed. Если команда не найдена, активируйте окружение и проверьте путь команды. Doctor использует временную вымышленную фикстуру и не обращается к внешним сервисам. Ошибка TLS при установке требует исправления сертификатов/индекса, а не отключения проверки.

Установка из индекса и загрузка зависимостей **не проверялись выполнением** этим аудитом. Локальный wheel 1.6.0 и доступные зависимости проверены отдельно; это не доказательство чистой PyPI installation.

## Windows PowerShell

Откройте PowerShell в рабочей папке; не используйте Bash activation. Отдельный маршрут без изменения ExecutionPolicy:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "agent-paranoid-android==1.8.2"
.\.venv\Scripts\test-data-agent.exe --version
.\.venv\Scripts\test-data-agent.exe doctor
```

Ожидается 1.8.2 и doctor passed. При отсутствии launcher установите поддерживаемый Python. Windows-выполнение здесь не проверено. В следующих инструкциях заменяйте python и test-data-agent этими путями; вводите Bash-команды с продолжением строки одной строкой.

## Необязательные extras

Base поддерживает CSV, JSON и SQL export. Устанавливайте нужный extra с тем же точным pin: например, python -m pip install "agent-paranoid-android[parquet]==1.8.2". Доступны parquet, profiling, mcp, trino, postgres, openai и gigachat; all предназначен для разработки/демо/контейнеров.

Проверьте extra локально через test-data-agent doctor --require-extra parquet, заменив имя. Это не проверка сети, credentials или подключения БД/provider. GigaChat и OpenAI adapters остаются experimental. См. [поддержку](../reference/support-policy.md) и [footprint — English](../../reference/dependency-compatibility.md#installation-footprint).

## Проверка кандидата {#candidate-evaluation}

Стабильная 1.8.2 — рекомендуемый публично проверенный выпуск. Для проверки
[опубликованного кандидата](../1.9.0rc3-release-status.md) выберите
один точный вариант установки в отдельном окружении:

```bash
python3 -m pip install "agent-paranoid-android==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[parquet]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[mcp]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[mcp,trino]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[openai]==1.9.0rc3"
python3 -m pip install "agent-paranoid-android[gigachat]==1.9.0rc3"
```

Это альтернативные варианты, а не последовательные шаги. Кандидат не разрешает
доступ к исходным строкам и не заменяет проверку спецификации и одобрение набора.

## Когда нужна копия репозитория

Демо ниже работает без Git. Примеры с examples/ требуют checkout 1.8.2, например отдельный clone тега v1.8.2. Не переключайте изменённую или старую рабочую копию автоматически. Разработка описана в [Contributing](https://github.com/wa-pis/agent-paranoid-android/blob/main/CONTRIBUTING.md), сборка сайта — в [Publishing Documentation — English](../../development/documentation.md).

Перед обновлением существующих фикстур прочитайте [миграцию](../reference/generation-contract-migration.md). Package version и DatasetSpec schema_version различаются.

## Первый запуск без собственных данных

### Для чего это нужно

Демонстрация проверяет весь базовый путь на встроенной вымышленной таблице. Она не требует клонирования репозитория, базы данных или AI.

### Что получится в результате

Новая папка `out/ru-demo` с 12 синтетическими покупателями и проверочными артефактами.

### Предварительные требования

Установка завершена. Откройте терминал в выбранной рабочей папке, активируйте окружение; убедитесь, что out/ru-demo ещё не существует.

### Пошаговое выполнение

#### Шаг 1. Запустите демонстрацию

**Что сделать:** Создайте набор из встроенной фикстуры.

**Где выполнить:** Терминал, рабочая папка.

**Команда или пример:**

```bash
test-data-agent demo --output out/ru-demo
```

**Что должно произойти:** Генератор создаёт customers.csv, csv_profile.json, dataset_spec.json, validation_report.json и generation_manifest.json.

**Как проверить:** Команда завершилась кодом 0; вывод содержит validation: passed.

**Если не получилось:** При существующей папке выберите out/ru-demo-2. При недоступной команде вернитесь к установке.

#### Шаг 2. Проверьте manifest

**Что сделать:** Проверьте флаги и фиксированный seed демо, не печатая строки.

**Где выполнить:** Тот же каталог.

**Команда или пример:**

```bash
python -c "import json; from pathlib import Path; m=json.loads(Path('out/ru-demo/generation_manifest.json').read_text()); assert m['synthetic'] is True and m['source_rows_copied'] is False and m['validation_valid'] is True and m['seed']==20260801; print('demo: ok')"
```

**Что должно произойти:** Печатается demo: ok.

**Как проверить:** Все assert выполнены.

**Если не получилось:** При отсутствующем файле проверьте путь и предыдущую ошибку. При неверном флаге остановитесь и не используйте набор.

### Проверка результата

Откройте `validation_report.json`: `valid` должен быть `true`. В `customers.csv` должно быть 12 строк данных плюс заголовок. Демо не подтверждает сохранение связей и бизнес-правил: в его входе нет таких свидетельств.

### Типичные ошибки

| Ошибка | Причина | Решение |
| --- | --- | --- |
| `unsafe filesystem path` | Путь содержит запрещённый компонент или symlink | Используйте обычную новую папку внутри рабочей папки. На macOS `/tmp` может вести в `/private/tmp`. |
| `output` уже существует (точный текст зависит от операции) | Защита от перезаписи | Выберите новое имя папки. |



### Следующий шаг

[Быстрый старт с CSV](first-csv.md).
