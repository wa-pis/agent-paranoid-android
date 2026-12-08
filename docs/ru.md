# Документация на русском языке

Руководство для пользователя и AI-агента по текущему исходному коду **1.5.0**.
Начните с демонстрации: база данных и AI-сервис для неё не нужны.

| Ваша задача | Куда перейти |
| --- | --- |
| Понять назначение | [Обзор](01-introduction/overview.md), [возможности](01-introduction/capabilities.md), [термины](01-introduction/terminology.md) |
| Установить и попробовать | [Требования](02-getting-started/requirements.md) → [установка](02-getting-started/installation.md) → [первый запуск](02-getting-started/first-run.md) → [быстрый старт](02-getting-started/quickstart.md) |
| Работать с CSV и спецификацией | [Основной процесс](03-user-guide/basic-workflow.md), [CSV](03-user-guide/csv-generation.md), [настройка](03-user-guide/configuration.md) |
| Получить и проверить файлы | [Форматы](03-user-guide/output-formats.md), [валидация](03-user-guide/result-validation.md) |
| Подключить расширения | [Базы данных](04-advanced/database-integration.md), [бизнес-правила](04-advanced/business-rules.md), [MCP](04-advanced/mcp-integration.md), [AI](04-advanced/ai-integration.md) |
| Найти точный параметр | [CLI](05-reference/cli-reference.md), [конфигурация](05-reference/configuration-reference.md), [архитектура](05-reference/architecture.md) |
| Исправить проблему | [Ошибки](06-troubleshooting/common-errors.md), [диагностика](06-troubleshooting/diagnostics.md), [вопросы](06-troubleshooting/faq.md) |
| Проверить безопасность | [Безопасность данных](07-security/data-safety.md), [ограничения](07-security/limitations.md) |
| Поручить работу агенту | [Выбор инструкции](08-agent-guides/agent-instructions.md), [workflows](08-agent-guides/agent-workflows.md), [правила безопасности](08-agent-guides/agent-safety-rules.md) |
| Посмотреть результаты аудита | [Отчёт о качестве](quality-report.md) |

## Как читать примеры

`out/ru-*` — относительные пути внутри корня репозитория. Каждый сценарий использует отдельную новую папку. Для повтора выбирайте новое имя, а не удаляйте предыдущий результат. `python` означает интерпретатор активного виртуального окружения. В приложении терминала сначала перейдите в корень клонированного проекта.

Примеры с `examples/` требуют копию репозитория; установленная демонстрация `demo` — нет. Установка из индекса, Windows, живые базы и внешние AI-вызовы **не проверены выполнением** в этом аудите. Команды локальных примеров проверены на macOS, Python 3.11.2, исходный код 1.5.0; точные условия и команды приведены в [отчёте](quality-report.md).

Существующая [англоязычная документация](index.md), подробные справочники и ссылки сохранены. Источник истины: код → тесты → выполненные примеры → документация. Этот раздел описывает текущий checkout; он не доказывает доступность пакета в индексе или развёрнутого сервиса.
