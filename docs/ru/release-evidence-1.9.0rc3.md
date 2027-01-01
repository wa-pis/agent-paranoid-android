# Свидетельства выпуска 1.9.0rc3

[English](../release-evidence-1.9.0rc3.md) · Русский

**Кандидат опубликован; публичные артефакты проверены.** Владелец отдельно
разрешил подписанную приёмку и публикацию 2027-01-01.
Стабильная 1.8.2 остаётся рекомендуемой.
[Неизменяемый tagged checklist](https://github.com/wa-pis/agent-paranoid-android/blob/2059d8a58045b148a0f4d2fc82295ffc83e44974/docs/release-evidence-1.9.0rc3.md)
сохраняет прежнее решение только о подготовке; эта фактическая редакция
его не переписывает. См. [статус](1.9.0rc3-release-status.md),
[изменения](release-notes-1.9.0rc3.md) и
[процесс — English](../release.md#190rc3-published-candidate).

## Принятые исходники

| Идентификатор | Значение |
| --- | --- |
| Подписанный annotated tag | `v1.9.0rc3` |
| Tag object | `15fa6784a599bb7300107ea41f1d5dc23dbadced` |
| Исходники пакета | `2059d8a58045b148a0f4d2fc82295ffc83e44974` |
| Полное дерево | `77f441cb85dc45f6951f58443f0cb7c580b1d63a` |
| Независимо проверенный fix head | `5da7fbef416d43f8c03ef52ca34d9ea71ac06e70`; полное дерево совпадает |
| SOURCE_DATE_EPOCH из commit | `1798819738` |
| Принятое сравнение | `v1.9.0rc2`, исходники `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |

[#868](https://github.com/wa-pis/agent-paranoid-android/pull/868) добавил
release-documentation guard и регрессии подготовки;
[#869](https://github.com/wa-pis/agent-paranoid-android/pull/869) закрыл
независимо выявленный пробел эквивалентных точных pins. Полное сравнение
учитывает документацию/OpenSpec после RC2. Runtime меняет только версию;
зависимости, workflow, схемы, fixtures и activation сохранены. Свидетельства
RC2/head не заменяют final-main.

Независимые технические AI-ревью исходников/политики, helpers, local/CI,
Ubuntu-артефактов, установленной матрицы и сохранённого архива связали
полный состав с точными исходниками без открытых P1/P2. Schema-1 manifest
связывает 18 обязательных решений по замечаниям, scoped approval, четыре
main gate и оба фактических Ubuntu-хеша. Scorecard и Ubuntu учитываются
отдельно. Старые qualification receipts сохраняют полномочия только на
подготовку; новая публикационная приёмка разрешает только кандидата.
[Подписанная приёмка #869](https://github.com/wa-pis/agent-paranoid-android/pull/869#signed-acceptance-for-v190rc3) сохраняет решения и область полномочий.

## Проверки точных исходников

| Gate | Успешный запуск |
| --- | --- |
| CI | [53163646916](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646916) |
| Containers | [53163646806](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646806) |
| Documentation | [53163646794](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646794) |
| Security | [53163646833](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646833) |
| OpenSSF Scorecard | [53163647094](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163647094) |
| Ubuntu no-publish preflight | [53163965930](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163965930) |

Пять main workflow использовали точный SHA: 51 успешная проверка и четыре
ожидаемых условных пропуска. CI выполнил suites/wheel checks Python 3.11–3.15.
Вымышленные БД, настроенные security checks, строгие docs/OpenSpec и отдельные
container target/platform build/health/workload прошли. Успех Trivy не означает
отсутствие всех уязвимостей.

Принятый локальный full gate: 8 353 passed, 34 skipped, 93,14% покрытия,
415,69s pytest. Первая попытка сохранила 8 304 passed, один failed и 36 skipped:
вымышленный `metadata_fetch` worker отказал в cleanup как незавершённом,
не вернув snapshot. Причина не установлена. Пять неизменённых диагностических
повторов прошли; затем независимо разрешён ровно один неизменённый полный
повтор после установки существующей frozen docs group. Исходники, тесты
и дедлайны не менялись; первоначальный сбой сохранён.

Ubuntu 26.04.1 LTS/Python 3.12.16: 8 306 passed, 35 skipped, 93,15%,
555,14s pytest. 48 docs-group cases и один Linux-only case объясняют разницу:
`8353 - 48 + 1 = 8306`; module/platform skips дают 35 вместо 34. Все 60 новых
guard-регрессий выполнились в обеих успешных областях.

Матрица установленного пакета прошла 22 профиля и 220 команд за одну попытку:
Python 3.11–3.14 на macOS/ARM64, wheel/extras, два sdist-профиля, семь реальных
MCP stdio и два обновления официальной 1.8.2. Независимое ревью сверило
командные логи, хеши и конечную очистку процессов; все окружения удалены.
Воспроизводимость заявлена внутри seeded environment; межверсионная
побайтовая идентичность Python не заявлена. Это отдельные результаты от
Ubuntu, CI и public-index acceptance.

Архив exact-source qualification заморожен и независимо прочитан обратно;
неуспешные попытки, исправления проверяющих и исходная preparation-only
authority сохранены. Квалифицируемые исходники не менялись.
Durable qualification index SHA-256 — `430d751ef087c0608acffb8acd1ab47d8cef4d8946ca6b2ce1548da7f619f76c`; summary SHA-256 — `0f1d35876c5046fbbd4e0d663f8d8e1dfde8bd0848ef2a188e6e53acf49e412c`. Архив содержит 540 файлов, 21 089 744 байта и явное source-to-archive mapping.

## Дистрибутивы и публикация

| Дистрибутив | Байты | Принятый и публичный SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc3-py3-none-any.whl` | 499772 | `7c7e89d9d453b3f5d151bfbea632d3beadb79d7c1dc99ba91ce8af7036c69619` |
| `agent_paranoid_android-1.9.0rc3.tar.gz` | 4054501 | `f82472c0f09349135807295066be6cf1c5b044b8f17d2d1e027e3d1a1707e966` |

Ubuntu artifact ZIP SHA-256
`872665e53113c1d020fff2a374340ce9d0af004d21f9d07acb92c2afffe3c7d8`
совпал с API digest. 203 runtime payloads wheel, RECORD и 1 997 tracked
sdist files независимо сверены с Git. Wheel из sdist совпал с Ubuntu wheel.

[Release 53179763981](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179763981),
[PyPI 53181071151](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53181071151)
и [Containers 53179764052](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179764052)
завершились успешно. [GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc3)
опубликован в `2027-01-01T18:31:38Z`; пакет есть на
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc3/).
Все пять public Release assets совпали с API sizes/digests, все четыре
записи SHA256SUMS проверены. Wheel/sdist совпали с подписанными Ubuntu bytes
и PyPI metadata/bytes. Portable Sigstore bundle проверен для обоих файлов:
точный `release.yml` signer, tag ref, source digest и hosted runner.
Release API сообщает `immutable=false`; защита tag refs и подписанные
идентичности артефактов — отдельные controls. Признак prerelease — `true`.

Оба tag-publication full gate прошли 8 306/35 на Python 3.12.16 с 93,15%
покрытия (23 109 строк, 1 584 пропущены). Release pytest — 535,81s,
Containers — 737,64s; в каждом также прошли 28 direct boundary checks.
Это отдельные результаты от Ubuntu preflight и локального полного gate.

| Public Release asset | Байты | SHA-256 |
| --- | ---: | --- |
| `SHA256SUMS` | 432 | `5ee6b0768f45fc0857e0fd7eadf7adac5931a5cca8d2963988cf0d9c70edbdb2` |
| `agent-paranoid-android-1.9.0rc3.sigstore.json` | 11193 | `9a117a9e7f3ec4a907d4ed4cad3655704509a42c3376d0be9f0ceeefb5b1eb73` |
| `agent_paranoid_android-1.9.0rc3-py3-none-any.whl` | 499772 | `7c7e89d9d453b3f5d151bfbea632d3beadb79d7c1dc99ba91ce8af7036c69619` |
| `agent_paranoid_android-1.9.0rc3.tar.gz` | 4054501 | `f82472c0f09349135807295066be6cf1c5b044b8f17d2d1e027e3d1a1707e966` |
| `sbom.cdx.json` | 3166 | `9244cff437a4dca2bfece3fa7baf28aec3dd2299da02f74550d4d30f87a7ece7` |

## Публичные проверки

[Artifacts verifier 53182286691](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53182286691)
прошёл все 13 jobs: разрешение точного выпуска, восемь установок extras,
Python workflow и три контейнера. Выполнены hash-pinned installation,
doctor/demo, upgrade с публичной 0.12.0, вымышленные seeded planning/approval/
validation и audit verification. Шаг документации пропущен из-за
scope=artifacts; это не успешная проверка документации.

Индексы GHCR содержат linux/amd64, linux/arm64 и attestations:

| Target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Проверенный index digest |
| --- | --- |
| `cli` | `sha256:6b6ed0c21e672e244f66cfc322d1e2299813d21fc2ebbeae93f84e42c1e7b2e3` |
| `generator-mcp` | `sha256:64159425edc16b17b375fc56de6e46acb64e97c877f5f0ee3f85ec088fc21362` |
| `trino-mcp` | `sha256:35852581e83b9a8aa77fdfdb07c99286babe61aa8dc5202b5fd08c5faf30a1e5` |

Проверены BuildKit SBOM, source-bound GitHub provenance и Cosign signatures;
каждый immutable index выполнялся на AMD64 с hardened settings. ARM64
runtime покрывают отдельные допубликационные target/platform gates;
публичный verifier не выполнял ARM64 workloads.

## Отдельная документация и ограничения

Package source остаётся `2059d8a58045b148a0f4d2fc82295ffc83e44974`.
`documentation_revision` отделён от `package_commit` в `documentation.json`.
Каждая редакция требует exact-revision Pages evidence, retained-build/
served-byte comparison и full verifier. Artifacts-only run этого не доказывает.
Нумерованная RC3 edition и `next` имеют статус release candidate / not stable.
Root/stable, stable-only каталог и обычные pins остаются на 1.8.2; старые RC
сохранены. Tagged README/PyPI description сохраняют исходный этап подготовки.

Свежая проверка 2027-01-01 подтвердила main ruleset 19376395 (подписанные commits, PR/thread resolution, strict checks, 0 обязательных approving reviews) и tag ruleset 19637531 (запрет delete/update/non-FF); bypass actors не настроены. PyPI environment допускает main/v*, без required reviewer, с administrator bypass. Default token read-only и не может одобрять PR; Actions policy допускает all и не требует глобального SHA pinning. Частные настройки PyPI/Trusted Publisher и человеческие личности не проверялись. Deferred #803 закрыт без merge; изменение release lifecycle требует отдельной квалификации. Исторические glob/minimatch advisories не объявлены исправленными; zero-vulnerability не заявлена.

Stable 1.9.0 не разрешён. Шесть прежних OpenSpec proposals и незавершённая
внешняя/численная работа не закрыты новым guard proposal. Человеческий аудит,
ETL-пилот с участником, Trino provenance, сравнение с конкурентами,
общая программа рефакторинга и большая реляционная ёмкость требуют своих
свидетельств. AI-ревью не заменяет человеческий аудит или согласие на данные.
Реальные данные, preserve-одобрение и новая activation не разрешены.
