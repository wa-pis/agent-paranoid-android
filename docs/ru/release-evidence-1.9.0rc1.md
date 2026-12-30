# Свидетельства выпуска 1.9.0rc1

[English](../release-evidence-1.9.0rc1.md) · Русский

**Кандидат опубликован; публичные артефакты проверены.**
Владелец разрешил выпуск точного SHA 2026-12-30. Рекомендуемой остаётся stable 1.8.2.
Эта запись заменяет preparation checklist; его исторические bytes сохранены
в [неизменяемом исходнике](https://github.com/wa-pis/agent-paranoid-android/blob/21e4b9c80f3ee7c5a439bc27222326569c457879/docs/ru/release-evidence-1.9.0rc1.md).
См. [статус](1.9.0rc1-release-status.md) и [изменения](release-notes-1.9.0rc1.md).

## Исходники и подписанная идентичность

| Идентичность | Значение |
| --- | --- |
| Подписанный annotated tag | `v1.9.0rc1` |
| Tag object | `77555666f2f7ea3a96a14fa8be5594fca89573ad` |
| Исходники пакета | `21e4b9c80f3ee7c5a439bc27222326569c457879` |
| Tree | `b088eb42a291cd2a18a09421efedda3181f59697` |
| Проверенная композиция | `e91fbfd95c777ed5fa799ac1a35d8cc787e415e6`; полное дерево совпадает |
| SOURCE_DATE_EPOCH коммита | `1798579545` |

[Приёмка в PR #836](https://github.com/wa-pis/agent-paranoid-android/pull/836#signed-acceptance-for-v190rc1)
фиксирует независимые технические AI-ревью полных исходников/policy/docs,
реальных Ubuntu artifacts и итоговых свидетельств. Блокирующих замечаний нет.
Это не человеческий аудит. Подписанный schema-1 JSON связывает source,
18 findings, exact-source AI approval, четыре gate и хеши двух distributions.
RC6-S1–S4/S7–S19 закрыты в техническом source/artifact/regression scope;
S20 approved только в ограниченном observable-control scope ниже. Четыре
tag/package/signature/acceptance validators прошли до push. Accepted commit
установлен и прочитан обратно как точный SHA пакета.

## Проверки точного source и установка

Успешны exact-main [CI 52617198869](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198869),
[Containers 52617198842](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198842),
[Documentation 52617198872](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198872),
[Security 52617198811](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198811),
[Scorecard 52617198946](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198946) и
[Ubuntu preflight 52617447487](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617447487).
Пять основных workflow: 51 успешный job и 4 условных skip; Python 3.11–3.15,
optional/minimum profiles, вымышленные PostgreSQL/Trino, strict docs/OpenSpec
и шесть platform/target container checks прошли. Scorecard не входит в четыре
ключа gates подписанного manifest.

Ubuntu `scripts/check_release.sh`: 8 042 успешных теста, 35 условных пропусков,
pytest — 547,33 с, покрытие строк — 93,00693% (21 599/23 223). Два module-level skip без
docs group заменяют 48 кейсов, исполненных отдельным Documentation job;
Linux resource case объясняет остальную разницу с историческими 8 089/34.
Результаты не переносятся между source/environment.

Матрица установки дала 22 уникальных успешных профиля: Python 3.11–3.14,
wheel/extras, два sdist-профиля, семь реальных MCP-профилей и два обновления
с официального stable 1.8.2. Сохранены части 19+2+1; partial receipts не
переписаны. Из 227 попыток команд 226 успешны; один dependency-index timeout
произошёл до product probes. Финальная чистая среда использовала 53 исходных
cached wheels, сверенных по полным frozen hashes; архивы не реконструировались,
TLS и assertions не ослаблялись. Все 24 среды удалены. Это локальная приёмка
точных bytes до публикации, отдельная от публичного index verifier.

## Дистрибутивы и публикация

| Distribution | Bytes | Принятый SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc1-py3-none-any.whl` | 498012 | `e34d87623b0d494d5e2d27851e24996f1d96af5241a2e5e7adfce4d1e462c0ef` |
| `agent_paranoid_android-1.9.0rc1.tar.gz` | 3995588 | `bdb831ba3272b43b4de30fc56fa6a9a510ca03456f0da775575e3d3f57726cce` |

Ubuntu ZIP `e5f98e1298b0e6b3a58536b9fa886c741e0d6dcb819a53bd87319830ac8e8d0e`
совпал с API digest. Оба distribution побайтово равны локальной main-сборке.
Проверены RECORD/200 runtime payloads wheel и 1 967 tracked sdist-файлов;
пересобранный из sdist wheel имеет тот же hash. Хеши исторического e91 не
переиспользуются.

[Release 52732282158](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282158),
автоматический [PyPI 52734561081](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52734561081)
и [Containers 52732282208](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282208)
успешны. Кандидат опубликован на
[GitHub](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc1) и
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc1/).
Оба tag full gate дали 8 042/35 и 93,00693% покрытия на CPython 3.12.16;
pytest — 718,84 с в Release и 734,59 с в Containers. Это отдельные измерения,
не время preflight или полного job.

Пять публичных Release assets совпали с API digests, четыре записи SHA256SUMS
также проверены. Wheel/sdist совпали с signed acceptance и официальным PyPI JSON.
Portable Sigstore bundle независимо проверен с точным release.yml signer,
source-ref тега и требованием hosted runner.

## Приёмка публичных артефактов

[Artifacts verifier 52735539635](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52735539635) прошёл все 13 jobs: разрешение
release identity, восемь профилей публичной установки, Python workflow и три
контейнера. Проверены hash-pinned установка, doctor/demo, обновление с публичной
0.12.0, вымышленные seeded agent planning/approval/validation и audit verification.
Эти проверки отделены от прежней матрицы 22. Шаг документации пропущен по
artifacts scope и не считается проверкой docs.

Каждый index содержит linux/amd64, linux/arm64 и attestations:

| GHCR target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Проверенный index digest |
| --- | --- |
| `cli` | `sha256:36cde32db25b4b6106e3cc4a0c91f2208aa8ad37c85b11a04c4fbb1268b9c51a` |
| `generator-mcp` | `sha256:dd2ca5c4353527cc344039677e5036df52544a8fa75df51edd18bb60d987e7ae` |
| `trino-mcp` | `sha256:2b6febab6197899c8ca302c49632433c7e04a8777c526c2641dfaafc6f3833e1` |

Verifier проверил BuildKit SBOM, GitHub provenance и keyless Cosign signatures
этих неизменяемых indexes, затем скачал и запустил каждый на AMD64 с hardened
settings. ARM64 workloads проверялись отдельными шестью target/platform jobs
до публикации. Локальный Docker подтвердил платформы CLI; локальные чтения
остальных targets получили сетевой EOF и не объявляются успешными независимыми
проверками.


## Контроль, границы и документация

Свежие readbacks 2026-12-30 подтвердили main ruleset 19376395: signed commits,
strict checks, PR/thread resolution, zero required approving reviews; tag
ruleset 19637531 запрещает deletion/update/non-FF. Настроенных bypass actors
нет. PyPI environment разрешает main/v*, без required reviewer, с admin bypass.
Default workflow token read-only и не может approve PR. Actions policy:
allowed_actions=all, sha_pinning_required=false. Release API сообщает
immutable=false; protected tag refs и подписанная идентичность артефактов —
отдельные контроли. Private PyPI admin/Trusted
Publisher settings и личности людей не проверялись.

#803 повторно рассмотрен: update action меняет asset-upload/replacement и
immutable-release lifecycle. Закреплённый выпуск использует проверенный action
для первого создания с фиксированными owned patterns, без замены assets.
Исторические glob/minimatch advisory candidates не объявляются исправленными;
нулевая уязвимость не заявляется. Исправление workflow/runtime требует нового
reviewed source/RC, а не переноса тега.

Исторические измерения 53bc/f86: 60 последовательных запусков с одинаковыми
spec/данными, без медианной API-регрессии свыше 5%. Новые main timing и общее
ускорение не заявляются. Production LOC 42473→42494, CC 10165→10158, F 17→16:
большие цели сокращения не завершены. Human audit/pilot, Trino provenance и
другие внешние evidence tasks открыты. Выпуск не одобряет реальный датасет,
preserve, source access или новую transformation activation.

Версионный RC guide и next используют SHA пакета `21e4b9c80f3ee7c5a439bc27222326569c457879`; stable root/catalog
остаются 1.8.2. documentation.json отдельно показывает documentation_revision; эта фактическая
редакция и её deployment требуют собственной проверки. README/PyPI description
неизменяемого тега сохраняют историческую preparation checkpoint. Отключённый Cloudflare workflow не считается новым прошедшим gate.
Сетевые TLS-ошибки и преждевременное создание только локального тега сохранены
как неудачные попытки; точное публичное чтение evidence и validators прошли
до отправки тега на сервер.
