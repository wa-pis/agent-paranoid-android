# Справочник CLI

Этот индекс помогает выбрать команду. Полный список параметров, допустимых значений и defaults предоставляет встроенная справка установленной версии: `test-data-agent COMMAND --help`.

Команды запускают в терминале с активным окружением. Относительные пути разрешаются относительно текущего каталога. Общие флаги `--json` и `--debug` доступны согласно справке. `--json` означает машинную сводку, `--format json` — формат файлов данных. `--debug` используйте только при безопасном локальном разборе ошибки; не публикуйте технические детали с чувствительным контекстом.

| Группа | Команды и назначение |
| --- | --- |
| Знакомство | demo — офлайн-набор; doctor — локальная диагностика; examples — примеры |
| Профиль | profile-csv — файл; profile-example — папка; profile-postgres — БД; profile-query — агрегаты ограниченного запроса |
| Контракт и данные | infer-spec — spec из профиля; generate — генерация; generate-from-csv / generate-from-example — сокращённый процесс; validate — повторная проверка папки |
| Экспорт | export-postgres-sql — файл DDL+INSERT без подключения к БД |
| Review | agent-plan, agent-status, agent-review, agent-approve, agent-recover |
| Советник | agent-advise, agent-advisor-request, agent-advisor-apply |
| Сервисные | completion — скрипт дополнения shell; audit-verify — проверка HMAC-журнала |

`profile-csv-folder` — alias `profile-example`; `generate-from-csv-folder` — alias `generate-from-example`. Сокращения не добавляют нового поведения.

`generate SPEC` ожидает выходную папку. `generate --profile PROFILE` — отдельный путь с выходным файлом; не смешивайте его с DatasetSpec-входом. Для сокращённой CSV-команды обязательны `--count`, `--seed`, `--format`, `--output`. Для validate rows — папка, не файл. `--overwrite` допустим лишь там, где указан parser; не рассчитывайте на замену непустого multi-table output.

## Коды завершения

| Код | Значение и действие |
| --- | --- |
| 0 | Успех; для negative проверьте также ожидаемые нарушения |
| 1 | Валидация выявила ошибки; прочитайте отчёт |
| 2 | Аргументы, входы, путь, safety, бюджет или конфигурация |
| 69 | Нет optional dependency или недоступен внешний сервис |
| 70 | Неожиданная внутренняя ошибка; подготовьте безопасный reproducer |
| 74 | Ошибка ввода/вывода ОС; проверьте права и диск |
| 130 | Отмена Ctrl+C; проверьте состояние перед повтором |

JSON error codes и оболочка ответа: [CLI Automation](../reference/cli-automation.md), [ошибки](../reference/cli-errors.md). Отсутствие `--overwrite` — повод выбрать новый путь, а не удалять пользовательские данные.

## Точные параметры установленной версии

```bash
test-data-agent --version
test-data-agent --help
test-data-agent generate --help
test-data-agent profile-query --help
test-data-agent agent-approve --help
```

Подставьте нужную команду вместо примеров. Справка описывает локальный parser; она не подтверждает настройку базы, AI-провайдера или доступность внешнего сервиса.

## Пошаговые сценарии

- [CSV: профиль, спецификация и генерация](../03-user-guide/csv-generation.md).
- [Повторная проверка результата](../03-user-guide/result-validation.md).
- [Базы данных и query-source](../04-advanced/database-integration.md).
- [Review-first AI workflow](../04-advanced/ai-integration.md).
- [Подробные CLI workflows](../reference/cli-workflows.md).

Далее: [диагностика](../06-troubleshooting/diagnostics.md).
