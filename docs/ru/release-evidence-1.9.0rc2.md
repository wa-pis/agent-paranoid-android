# Свидетельства выпуска 1.9.0rc2

[English](../release-evidence-1.9.0rc2.md) · Русский

**Кандидат опубликован; публичные артефакты проверены.** Владелец разрешил
подписанную приёмку и публикацию 2026-12-31; рекомендуемая стабильная версия —
1.8.2. Исторический
[чеклист в неизменяемом теге](https://github.com/wa-pis/agent-paranoid-android/blob/7cc406b3481a0d0dc915b5b1aecd23410db7321d/docs/release-evidence-1.9.0rc2.md)
сохраняет прежний запрет публикации на этапе подготовки. Позднее разрешение
относится только к этому кандидату. См. [статус](1.9.0rc2-release-status.md)
и [изменения](release-notes-1.9.0rc2.md).

## Точные исходники и подписанная приёмка

| Идентификатор | Значение |
| --- | --- |
| Подписанный тег | `v1.9.0rc2` |
| Объект тега | `5e800b21174db5a434bb7892ce1fcbf48bf42734` |
| Исходники пакета | `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |
| Дерево | `8b5edeeffaa7d5738f45f42cf4ba6798c46f06de` |
| Независимо проверенный состав | `203170e06cc5e9b2cdb17e9d6620d36e8dab1b45`; всё дерево совпало |
| SOURCE_DATE_EPOCH | `1798664412` |

[Подписанная приёмка #846](https://github.com/wa-pis/agent-paranoid-android/pull/846#signed-acceptance-for-v190rc2)
связывает полные исходники, политику, фактические артефакты и независимое
техническое AI-ревью без открытых P1/P2. Состав включает #845 и #838–#840,
три исправления тестов #844 и release metadata. Это не человеческий аудит.
Schema-1 manifest содержит 18 решений, точное AI-одобрение, четыре main gate
и хеши Ubuntu-дистрибутивов. RC6-S1–S4/S7–S19 закрыты в технической области;
S20 одобрен только в рамках наблюдаемых GitHub controls ниже.
Проверки версии, подписи, исходников и acceptance прошли до единственного
push тега; `RELEASE_ACCEPTED_COMMIT` прочитан обратно как точный SHA пакета.

## Квалификация до публикации

| Проверка точного SHA | Успешный запуск |
| --- | --- |
| CI | [52838933401](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933401) |
| Containers | [52838933232](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933232) |
| Documentation | [52838933181](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933181) |
| Security | [52838933352](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933352) |
| OpenSSF Scorecard | [52838933491](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933491) |
| Ubuntu preflight без публикации | [52839828511](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52839828511) |

Scorecard отделён от четырёх gate manifest. CI Python 3.11–3.15 прошёл по
8 246 тестов с 35 условными пропусками и покрытием строк 93,11–93,15%.
Вымышленные PostgreSQL/Trino, настроенные security scans, строгая документация,
OpenSpec и шесть сочетаний container target/platform прошли. Trivy прошёл в
настроенной области; утверждения об отсутствии любых уязвимостей нет.

Локальный release gate: 8 293/34, покрытие 93,14%. Ubuntu 26.04.1 LTS,
Python 3.12.16: 8 246/35, покрытие 93,15%, pytest 726,37 секунды. Два
модульных пропуска заменяют 48 docs-group кейсов из отдельного Documentation
workflow; один Linux resource-кейс объясняет остаток разницы
(`8293 - 48 + 1 = 8246`). Результаты сохраняют собственную среду и исходники.

22 уникальных профиля установленных артефактов прошли за одну фактическую
попытку: 220 успешных команд, без неуспешных команд. Покрыты Python 3.11–3.14,
wheel/extras, два sdist-профиля, семь реальных MCP stdio-профилей и два
обновления официальной 1.8.2. Все созданные окружения удалены. Эта матрица
работала на macOS/ARM64; она отделена от Ubuntu и публичного индекса.
Побайтовая идентичность между разными Python не заявляется.

Свидетельства RC1 и старого RC2 `b80c9a6`, не включавшего #845, остались
историческими. Итоговый main квалифицирован отдельно; ограниченный архив из
384 файлов сохранён вне замороженных исходников и независимо прочитан обратно.

## Дистрибутивы и публичная проверка

| Дистрибутив | Байты | Принятый и публичный SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc2-py3-none-any.whl` | 499721 | `5e738cceaa0c5fd57168d39bc75b966f4c0214cddded5ee3b50c1953b9944269` |
| `agent_paranoid_android-1.9.0rc2.tar.gz` | 4030783 | `11bb9b2029f9359633a7b7e58be9bdaceebec6802fe8fc98984c49d7cf4e6dfe` |

Хеш Ubuntu ZIP
`164978b4437a1f4a27a5d3434ad47b4623b0a07db04eb107eee604abc79ae1e4`
совпал с API artifact digest. Независимо проверены 203 runtime-файла wheel,
208 RECORD entries и 1 986 отслеживаемых файлов sdist. Wheel из sdist
побайтово совпал с Ubuntu wheel.

[Release 52911702508](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702508),
автоматически вызванный [PyPI 52913027745](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52913027745)
и [Containers 52911702298](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702298)
прошли с первой попытки. [GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc2)
опубликован `2026-12-31T06:04:15Z`; пакет доступен на
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc2/).
Оба tagged full gate прошли 8 246/35 на Python 3.12.16, покрытие строк 93,15%
(23 109 строк, 1 584 пропущено). Pytest занял 552,27 секунды в Release и
525,86 секунды в Containers; это отдельные времена от Ubuntu preflight.

Все пять Release assets совпали с API digests, четыре записи SHA256SUMS — с
байтами. Wheel/sdist совпали с подписанной приёмкой и официальными PyPI bytes
и metadata. Portable Sigstore bundle проверен с точным `release.yml` signer,
tag source ref, source digest и hosted runner. API Release сообщает
`immutable=false`; защита тегов и подписи артефактов — отдельные controls.

[Artifacts verifier 52915732559](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52915732559)
прошёл все 13 jobs с первой попытки: разрешение версии, восемь публичных
установок (`base`, `trino`, `mcp`, `mcp-trino`, `parquet`, `profiling`, `openai`,
`all`), Python workflow и три контейнера. Проверены hash-pinned установка,
doctor/demo, обновление публичной 0.12.0, вымышленные seeded
planning/approval/validation и audit verification. Это отдельная матрица от
допубликационных 22 профилей. Documentation step пропущен для artifacts scope;
это не успешная проверка документации.

Все GHCR indexes содержат linux/amd64, linux/arm64 и attestations:

| Target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Проверенный index digest |
| --- | --- |
| `cli` | `sha256:cb6379d2a21ec45908c8f4f2395279c2cf9d60efd445dae556dbbfa2d86d8cc9` |
| `generator-mcp` | `sha256:b1d3288a03d74804f31db4a88d34e45a88023e630434fa6feaacf8339fbe2d8f` |
| `trino-mcp` | `sha256:1b1a0d47a01ccfaee98145a91fabfbbf3d7d3b3ba6a3fd9dcfa68437bc107d8a` |

Проверены BuildKit SBOM, GitHub provenance и keyless Cosign signatures
неизменяемых indexes; каждый образ загружен и выполнен на AMD64 с hardened
настройками. Свидетельство — успешный точный workflow и сохранённый фактический
лог, а не дублирующее локальное выполнение контейнеров. ARM64 выполнялся в
отдельных допубликационных проверках, а не этими публичными pulls.

## Наблюдаемые controls и оставшиеся задачи

Свежие readbacks 2026-12-31 подтвердили main ruleset 19376395: подписанные
коммиты, строгие checks, PR/thread resolution, ноль обязательных approving
reviews. Tag ruleset 19637531 запрещает удаление, обновление и non-FF. У обоих
нет configured bypass actors. Окружение `pypi` допускает main/v*, не требует
reviewer и разрешает administrator bypass. Default workflow tokens read-only
и не могут одобрять PR. Actions: `allowed_actions=all`,
`sha_pinning_required=false`. Private PyPI administrator/Trusted Publisher
settings и человеческие личности не проверялись.

Отложенный #803 меняет lifecycle asset upload/replacement и immutable Release.
Зафиксированный выпуск использует проверенный action для первого создания с
фиксированными owned patterns без прежних assets на замену. Исторические
glob/minimatch advisory candidates не объявлены исправленными. Изменение
workflow/runtime потребует новых проверенных исходников и кандидата, а не
замены тега.

Общие численные цели [рефакторинга — English](../development/deep-refactor-original-targets.md)
не завершены; нового широкого benchmark или общего ускорения не заявлено.
Человеческий аудит, ETL-пилот, аутентифицированное происхождение Trino,
сравнение с конкурентами и большая реляционная ёмкость остаются открытыми.
Нет разрешения на реальный набор данных, source access, preserve-согласие или
новую transformation-активацию.

## Отдельная редакция документации

Package/tag source остаётся `7cc406b3481a0d0dc915b5b1aecd23410db7321d`.
Этот фактический текст имеет отдельный `documentation_revision` в
`documentation.json`; `package_commit` указывает на исходники пакета.
Каждая редакция отдельно требует свидетельств точного Pages SHA, сравнения с
сохранённой сборкой и full verifier; artifacts-only результат их не заменяет. Версионный RC2 и `next`
отмечены release candidate / not stable. Корень, stable alias, каталог и обычные
pins остаются на 1.8.2. README из тега и описание PyPI сохраняют этап подготовки;
старые RC1 и допубликационный архив RC2 не переписаны. Публикация стабильной
1.9.0 этим не разрешена.
