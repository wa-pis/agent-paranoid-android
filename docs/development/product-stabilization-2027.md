# APA: продуктовая стабилизация и следующий этап — 2027-01-02

## Решение для владельца

1. **Stable 1.9.0:** выбран публично проверенный RC3; отдельный кандидат
   подготовлен в [draft #871](https://github.com/wa-pis/agent-paranoid-android/pull/871).
   Текущий подписанный head — `a67156e51e0c39789444f819392a555f85fc5769`, дерево
   `543726aa3ac7f808ec552786b054a7d9afc2a431`. Допустимость полного diff независимо
   подтверждена; итоговые gates и новые артефакты перечислены ниже с фактическим
   статусом. **Публикация NO-GO без отдельного разрешения и final-main acceptance.**
2. **Реальные блокеры:** не обнаружен новый подтверждённый runtime-дефект в шести
   продуктовых сценариях. Для выпуска нужны все exact-source/artifact проверки,
   разрешённое слияние, final-main gates и отдельное решение о публикации.
   Открытые человеческий аудит, реальные пилоты и внешнее provenance нельзя
   объявлять выполненными. Доступное приложение не нашло исторический heartbeat;
   координационная программа metric-only refactoring приостановлена.
3. **Что объединять:** в stable — только разрешённую композицию RC3 promotion.
   Из исходных 24 PR полезен отдельный security-test patch #860 (+26 test LOC),
   сохранённый для следующей development-задачи; он не применён к stable.
4. **Что упростить/закрыть:** 1 A, 2 B, 10 C, 11 D в исходной очереди.
   #760 и #842 требуют указанных исправлений; #756 и #866 рекомендованы к
   закрытию как устаревший draft и несоразмерная интеграция. Слияния/закрытия этой
   очереди не выполнялись; таблица ниже содержит каждый PR и зависимости.
5. **Что прекратить:** автоматические extraction/dedup/CC PR без практической
   причины. LOC, Radon и F/E теперь рекомендательные; прежние недостигнутые
   пороги не помечены достигнутыми. Безопасность, CI и release policy сохранены.
6. **Удобство:** все шесть операторских репетиций работают на опубликованном RC3;
   в MCP понадобилось одно исправление пути effective spec. Обнаружены реальные
   навигационные/версионные противоречия и исправлены восемь README/EN/RU файлов
   отдельно от stable. Самостоятельный успех новичка и человеческое время ещё
   не измерены; внешних участников — **0**.
7. **Причина выбрать APA:** единый проверяемый цикл DatasetSpec → связанные
   синтетические данные → исполняемые правила → независимая валидация через
   CLI/Python/MCP. Это техническая комбинация, а экономия против Faker/Python/SQL
   — проверяемая гипотеза. MCP, seed и relations сами по себе не уникальны.
8. **Следующие функции:** сначала исправления подтверждённых препятствий;
   recipes и диагностика только при наблюдаемом спросе. Нет оснований
   автоматически добавлять UI, REST, distributed generation, интеграции или SDK.
9. **Что проверить на людях:** самостоятельную установку, целевую ETL/backend/BI/
   MCP задачу, подсказки, пригодность данных, рекомендацию и реальный возврат
   через 30 дней. Программа 3–5 пилотов и пустая таблица подготовлены; контакты
   требуют отдельного разрешения.
10. **Следующий этап:** завершить разрешённое продвижение RC3, отдельно принять
    узкие продуктовые docs, провести пилоты после разрешения и только затем
    решить состав/старт 1.10.0. Бесконечная рефакторинговая программа прекращена.

## Основание, границы и организация

Authoritative default branch получена заново: `refs/heads/main`,
`03f1929a36f67fbd02fb3e4f041724054d8040e6`. Основная пользовательская копия
сохранена чистой на `codex/prepare-1-9-resource-evidence` / `8579e0ab`, 0 ahead /
108 behind. Работа ведётся в отдельных ветках от свежего main: эта продуктовая
композиция и `codex/stable-1.9.0-rc3-promotion`. Старые worktree/коммиты не
сбрасывались, не stash/rebase и не удалялись; зависимости/lock не обновлялись.

Независимые параллельные направления: очередь/техдолг; stable readiness и
точный promotion diff; продуктовые сценарии; конкуренты/стратегия. Слот релизного
ревью использован после конкурентного исследования, без дублирующих тяжёлых
прогонов. Авторство AI и границы ревью раскрыты; оно не является человеческим
аудитом. Внешние SQL/production/provider данные, dataset approval и изменение
transformation activation не использованы и не разрешены.

### Автоматизация и текущие планы

Облачный lookup показал три не относящиеся к APA paused-задачи; доступная
локальная TOML-конфигурация относится к другому проекту и не менялась.
Исторический журнал APA содержит native heartbeat
`7ac53ff0-3a8b-46fa-9325-39c1ea3a25c1`, но exact ID отсутствует в доступных
живых SQLite/TOML. Штатный view отобразил карточку без live config; частичные
update-запросы отклонены валидацией без изменений. Последующий полный штатный
update с запросом PAUSED вернул **Automation does not exist in the app and
could not be updated**. Это NOT_FOUND в доступном приложении, а не успешная
пауза и не доказательство отсутствия во всех профилях. Исторический ACTIVE
не считается текущим статусом; новая автоматизация не создана, native config
не изменена. Сообщение инструмента о возможном ручном удалении — предположение,
а не установленная причина.

Под nonblocking lock к текущей координации добавлена прямая новая директива
владельца: unattended metric-only source/test/PR work запрещён, программа
помечена paused. Сохранены точный backup, исходные targets/metrics/claims,
история задач, прежняя native-конфигурация и все evidence. Независимый readback
подтвердил ожидаемые изменения и права 0600. Последний записанный запуск №71
был завершён без active execution/worker/reader/pending CI; старые active claims
не выдаются за живые процессы. Не отключены CI, Dependabot, безопасность,
релизные проверки или независимый мониторинг. В доступных интерфейсах активной
APA-автоматизации не найдено; координационный запрет сохраняет новую директиву
владельца независимо от исторической записи heartbeat.

EN/RU roadmap, `openspec/project.md`, действующая deep-refactor proposal/delta/
tasks/design и начало текущего ledger обновлены. Исторический ledger, числовые
измерения и неизменяемые архивы не переписаны. Active OpenSpec inventory
пересобран; семь предложений не объявлены закрытыми только из-за смены целей.
Это не скрытое изменение runtime, ADR или release policy.

## Stable 1.9.0: состояние квалификации

База — signed `v1.9.0rc3`, объект тега
`15fa6784a599bb7300107ea41f1d5dc23dbadced`, package source
`2059d8a58045b148a0f4d2fc82295ffc83e44974`, дерево
`77f441cb85dc45f6951f58443f0cb7c580b1d63a`. Public RC3 full verifier
[53184695911](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53184695911)
прошёл 13/13. Signed acceptance и durable qualification/publication archives
сохраняют свои identities; их индексы/финальные readback receipts проверены,
а неизменные тяжёлые проверки RC3 не повторялись ради отчётности.

Полный RC3→stable diff: 25 путей / 31 hunk, включая уже принятую фактическую
документацию #870. Разрешены только root version, classifier, `__version__`,
release metadata и paired docs/navigation. Parsed metadata/lock comparison
подтверждает неизменный dependency graph/hash; runtime кроме версии, tests,
scripts, fixtures, schemas, workflows и containers — прежние байты RC3.
Ни #866, ни новый feature/refactor/dependency patch в stable не включены.

Независимое source/policy ревью `a67156e5` — PASS, P1/P2=0; подпись коммита и
RC3 проверены через неизменённый `.github/release-signers`. Сфокусированные
171 tests, strict MkDocs и 37 strict OpenSpec items прошли. Первый frozen head
`f2805e27` сохранил неуспешный full gate: 8351 passed / 34 skipped / 2 doc
failures, 412.34s. Исправлены только README length/active stable notices;
неуспех не назван infrastructure. Его лишние CI/preflight остановлены с
сохранённой причиной; завершённый Security PASS не отменялся.

**GO — техническая подготовка exact head; NO-GO — публикация stable сейчас.**

| Проверка | Фактический результат |
| --- | --- |
| Полный локальный release gate, macOS/Python3.13.14 | 8353 passed, 34 skipped, 382.47s; coverage 93.14%; Ruff/mypy, 28 прямых boundary tests, ресурсные бюджеты, схемы и seed smoke — PASS. |
| [Ubuntu preflight 53298816310](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53298816310) | Ubuntu 26.04.1 / Python 3.12.16; 8306 passed, 35 skipped, 669.35s; coverage 93.15%; build/installed wheel — PASS. |
| Source→artifact comparison | Все 2007 tracked файлов sdist, 203 wheel payloads / 208 RECORD rows, metadata/dependency graph, modes/epoch и 512 KiB ceiling — PASS. |
| Чистая установка и upgrade 1.8.2 | 13/13 cells — PASS: 9 wheel profiles, sdist base/all, официальная PyPI 1.8.2 → новые bytes base/all; CLI/Python API/MCP и same-environment seeded repeatability. Установки на Darwin / Python 3.13.14; это не Linux runtime evidence. |
| PR CI | 51 SUCCESS, 5 SKIPPED; все checks завершены без failure, head `a67156e5`. Отдельные wheel compatibility jobs проверяют base/gigachat/all на Python3.11–3.15; это CI-сборки, не подмена hashes скачанных Ubuntu bytes. |
| Документация/спецификации | 171 focused tests, strict MkDocs, 37/37 strict OpenSpec — PASS; исходный full head и Ubuntu receipt не подменены продуктовой веткой. |

Результаты двух полных наборов указаны раздельно: локальная среда дополнительно
содержит docs group; Ubuntu workflow устанавливает all-extras без docs group,
поэтому пропускает два docs-модуля с 48 тестами и отдельно выполняет один
Linux-only spawn-memory test. Формула разницы: 8353−48+1=8306 passed,
34−1+2=35 skipped. Docs workflow проверяет оба модуля и strict MkDocs;
остальные 291 модуль совпадают по progress counts. Одинаковый selected set
в разных окружениях не утверждается.

GitHub raw `run.head_sha` и workflow controller — `03f1929a…`, а фактический
проверенный checkout/input — `a67156e5…`. Содержимое workflow и scripts побайтно
одинаково между controller, candidate и RC3. Dispatch на main с exact input
не объявлен запуском будущего final-main.

| Реальный Ubuntu distribution | Bytes | SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0-py3-none-any.whl` | 499740 | `e13c2d7b08e5a013909b9ed0dd5c8bac9d22a4de6c8211bf1bdacd870c437f1b` |
| `agent_paranoid_android-1.9.0.tar.gz` | 4063348 | `0e1b90c80ed5daa11bd050fe62e28ec7853319957d96ac581e5f825f0709fd49` |

[Машинная сводка точного кандидата](evidence/product-stabilization-2027-stable-preparation.json)
сохраняет SHA/tree, receipt hashes, фактические окружения, историю неуспеха и границы
приёмки. Неизменные успешные full gates повторно ради отчёта не запускались.

Текущий разрешённый результат — отдельный release PR и технически проверяемый
stable-кандидат. Подготовка не создаёт публичный tag/Release/PyPI/images и не
меняет `RELEASE_ACCEPTED_COMMIT`, stable catalog, root/default или aliases.
Final-main review/gates/Ubuntu acceptance и explicit publication decision
остаются отдельными условиями [действующего плана](stable-release-1.9.0-plan.md).
Все доступные head-проверки отделены от этих ещё не исполненных этапов.

### Две отдельные тематические композиции

| Работа | Состав и решение |
| --- | --- |
| [Release PR #871](https://github.com/wa-pis/agent-paranoid-android/pull/871) | A: accepted-RC3 version/documentation-only stable preparation; independent review and its own gates; без публикации. |
| Текущая product-stabilization ветка/PR | A: новая директива, единый отчёт, advisory metrics, EN/RU roadmap и восемь подтверждённых docs-исправлений; не входит в frozen stable. |

Они дополняют исходный snapshot 24 PR ниже. До отдельного разрешённого действия
очередь не закрывается/не сливается автоматически; источник, merge и artifacts
не смешиваются. Слияние release PR и публикация — разные решения.

## Остаточные риски и решения владельца

- Разрешить слияние подготовленного release PR после полного green CI и
  независимой приёмки; затем выполнить final-main gates и принять отдельное
  решение о stable publication. Подготовка не является таким решением.
- Подтвердить disposition C/D очереди, особенно закрытие #756/#866; не
  интегрировать дорогое прошлое ради уже затраченного времени. #860 рассмотреть
  отдельно в следующем development checkpoint, #760 не чинить ослаблением safety.
- Разрешить внешние контакты и выбрать 3–5 пилотов/правила хранения безопасной
  обратной связи. Пока 0 participants; автоматические timings не human TTV.
- Решить содержание/старт 1.10.0 после evidence спроса. Пропорции усилий —
  ориентир, не обязательство добавлять функции или refactors.
- Human security audit и external provenance/authentication остаются открытыми.
  Нет статистической anonymity certification, general DDL/JSON Schema import,
  production-capacity claim или доказанного рыночного превосходства.
- Предложения убрать дублирующий release execution требуют открытого отдельного
  policy review: в этом задании ни один safety/release gate не отключён.

Ниже — согласованные приложения к этому же отчёту, а не новые программы работ.
Источники/метрики лежат в `docs/development/evidence/product-stabilization-2027-*`;
raw receipts и воспроизводимые проверки удерживаются отдельно от runtime.

<a id="pr-triage"></a>

## Приложение 1. Вся исходная очередь PR и стоимость техдолга

Срез: 2027-01-02T12:25:17.674141+00:00; authoritative main `03f1929a36f67fbd02fb3e4f041724054d8040e6`. GitHub APIs и локальные Git-объекты прочитаны заново. Рабочие деревья, открытые PR, Issues и исторические доказательства не изменены. Это disposition review, а не техническая приёмка всех 24 голов или разрешение слияния.

### Решение

**24 open PR, 0 обычных open Issues.** 1 A, 2 B, 10 C, 11 D. A означает существенную подтверждённую пользу, но не автоматически готовое слияние. B требует указанного упрощения/исправления; C отложить до потребности; D рекомендовать закрытие. Все PR пока сохранены.

Stable 1.9.0 должен сохранять runtime принятого RC3; ни одна из этих веток не нужна для продвижения. Даже полезный #860 добавляет новые сценарии безопасности и не подмешивается автоматически в version-only stable. Минимальный отдельный последующий кандидат — только +26 строк #860, без производственных изменений.

### Таблица решений по всем open PR

| PR | Класс | Prod / tests / docs net LOC; файлов всего | Реальная польза и решение | Сложность / производительность / риск и сопровождение | Зависимости |
| --- | --- | --- | --- | --- | --- |
| [#756](https://github.com/wa-pis/agent-paranoid-android/pull/756) | **D** | +0 / +208 / +84; 29 | Superseded: документированный relational onboarding уже перенесён в main и эволюционировал; старый draft конфликтует. Не интегрировать старый 29-file composition; сохранить историю и рекомендовать закрытие. | Новой публичной возможности нет; снижения метрик недостаточно. Производительность не измерена; риск регрессии высокий; добавляется legacy-обвязка. | stale duplicated delivery |
| [#760](https://github.com/wa-pis/agent-paranoid-android/pull/760) | **B** | +0 / +0 / +0; 1 | Сопровождение Trino-зависимости полезно, но широкий диапазон допускает ранее запрещённые версии. Только отдельное узкое предложение с доказательством безопасности разрешённого диапазона, синхронными lock/policy и regression review; текущие safety tests не ослаблять. | Новой публичной возможности нет; эффект не измерен. Риск высокий; остаётся стоимость будущих обновлений и ревью. | runtime dependency compatibility review + lock |
| [#763](https://github.com/wa-pis/agent-paranoid-android/pull/763) | **C** | +0 / +0 / +0; 7 | Action исправляет настройку mirror; в APA такого воспроизведённого сбоя не найдено. Сохранить Dependabot; после stable рассмотреть в общем maintenance checkpoint с upstream source review, не в promotion. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: bounded, but still future update/review cost. | workflow supply-chain review |
| [#802](https://github.com/wa-pis/agent-paranoid-android/pull/802) | **C** | +0 / +0 / +0; 1 | Патч upload-pages-artifact; подтверждённого APA-дефекта нет. Рассмотреть планово после stable; не смешивать workflow update с принятой RC3 promotion. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: bounded, but still future update/review cost. | workflow supply-chain review |
| [#842](https://github.com/wa-pis/agent-paranoid-android/pull/842) | **B** | +0 / +0 / +0; 1 | Upstream описывает проверки идентичности/целостности asset upload и ограничение удаления; это полезная защита издателя. Провести отдельный review точного action commit и сценариев отказа, затем согласовать adoption; не менять release workflow в stable promotion. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: bounded, but still future update/review cost. | release workflow review and fresh candidate policy |
| [#847](https://github.com/wa-pis/agent-paranoid-android/pull/847) | **C** | -6 / +443 / +67; 8 | Единая идентификационная политика пяти consumers может снизить будущий drift; реального дефекта сейчас нет. Отложить до изменения identifier policy или доказанной стоимости сопровождения. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: no new algorithmic gain; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866; no thematic dependencies |
| [#848](https://github.com/wa-pis/agent-paranoid-android/pull/848) | **C** | -1 / +136 / +0; 2 | Один индекс вместо повторных сканирований inference matches; нет подтверждённого пользовательского bottleneck. Отложить; сохранить прежний bounded timing (0.826/0.945/0.994/0.999) как частный, не продуктовый эффект. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: historical bounded ratios only; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866 |
| [#849](https://github.com/wa-pis/agent-paranoid-android/pull/849) | **C** | +8 / +140 / +6; 5 | Удаляет реальный deferred import cycle (7→6), но блокирующего bootstrap/поддержки дефекта не найдено. Сохранить как архитектурный резерв при изменении auth/config, а не обязательный release deliverable. | one deferred SCC removed, +1 private module, old aliases retained; perf: unmeasured; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866; private introspection tradeoff |
| [#850](https://github.com/wa-pis/agent-paranoid-android/pull/850) | **D** | -6 / +728 / +0; 2 | Объединение fallback dispatch не исправляет наблюдаемый дефект; −6 prod LOC при +728 test LOC. Рекомендовать закрыть как избыточный в текущей программе; сохранить исходные safety-regression/equivalence evidence. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: high; maintenance: new legacy implementation/harness to maintain. | included by #866; transformation policy-sensitive |
| [#851](https://github.com/wa-pis/agent-paranoid-android/pull/851) | **C** | -8 / +409 / +0; 4 | Общий bounded native schema admission полезен при изменении двух адаптеров, но drift/дефект не продемонстрирован. Отложить до согласованной adapter-policy задачи; не оплачивать абстракцию/Protocol/409tests ради −8LOC. | one shared schema helper + Protocol, +4 funcs; public policy unchanged; perf: unmeasured; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866 |
| [#852](https://github.com/wa-pis/agent-paranoid-android/pull/852) | **D** | +0 / -40 / +0; 2 | Только −40 test LOC через fixture и parameterization; нет наблюдаемой проблемы пользователя/сопровождения. Рекомендовать закрыть мелкую дедупликацию; исходные 81 scenario остаются в main. | shared explicit fixture; parameterized nodeids change; perf: test speed not measured; regression risk: low; maintenance: bounded, but still future update/review cost. | included by #866 |
| [#853](https://github.com/wa-pis/agent-paranoid-android/pull/853) | **D** | -9 / +282 / +0; 4 | Один compact JSON helper вместо двух даёт −9LOC и меняет private ownership/pickle/introspection. Рекомендовать закрыть minor dedup; сохранять provider budget/error/Unicode regressions, не второй serializer oracle в постоянном suite. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866 |
| [#854](https://github.com/wa-pis/agent-paranoid-android/pull/854) | **D** | -3 / +487 / +0; 2 | Механический temporal dispatch −3LOC/−5CC; F→E не пользовательское улучшение. Рекомендовать закрыть; сохранить историческое equivalence доказательство и production-behavior regression в основной базе. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | included by #866 |
| [#855](https://github.com/wa-pis/agent-paranoid-android/pull/855) | **C** | -6 / +800 / +0; 4 | Общий сбор references может предотвратить approval/loader drift при будущих изменениях. Отложить до необходимости изменения reference contract; не добавлять 225 строк old callers + большой harness ради −6LOC. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: high; maintenance: new legacy implementation/harness to maintain. | included by #866; approval boundary |
| [#856](https://github.com/wa-pis/agent-paranoid-android/pull/856) | **D** | +0 / -52 / +0; 3 | Только metadata test builder и −52 test LOC; нет продемонстрированного дефекта. Рекомендовать закрыть как minor test dedup; все прежние cases остаются. | ordinary fresh metadata test builder; no runtime owner change; perf: test speed not measured; regression risk: low; maintenance: bounded, but still future update/review cost. | included by #866 |
| [#858](https://github.com/wa-pis/agent-paranoid-android/pull/858) | **D** | +1 / +367 / +0; 2 | Nullability fold: +1 prod LOC/−7CC без нового поведения; +367 тестовых строк. Рекомендовать закрыть как metric refactor; не трогать уже принятый Parquet runtime. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: timing not admitted; unqualified; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | separate thematic; not #866 |
| [#859](https://github.com/wa-pis/agent-paranoid-android/pull/859) | **C** | -3 / +111 / +0; 2 | Общее admission/statement charge в двух Postgres methods — умеренная ownership польза без дефекта. Отложить до реального изменения admission policy; компактные public-method regressions уместнее полного composition. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: performance open; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | separate thematic; not #866 |
| [#860](https://github.com/wa-pis/agent-paranoid-android/pull/860) | **A** | +0 / +26 / +0; 1 | Явные deterministic cases закрывают реальный пробел probabilistic alias-sensitivity coverage; сохранён Hypothesis fuzz. Принять в отдельную development composition после собственного review/current-base CI; не включать автоматически в stable из-за freeze test-scenario policy. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: not a performance change; regression risk: low; maintenance: bounded, but still future update/review cost. | test only; independent of all refactors |
| [#861](https://github.com/wa-pis/agent-paranoid-android/pull/861) | **C** | -7 / +434 / +0; 3 | Накопительные byte counters вместо repeated sums дают алгоритмическую ownership пользу; end-user bottleneck/timing не подтверждены. Отложить; при реальном bottleneck перенести только этот patch с explicit limit/error/cleanup contracts, измерить fixed workload. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: linear accounting claim; comparative performance OPEN; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | thematic independent; historical composition includes #847–860 |
| [#862](https://github.com/wa-pis/agent-paranoid-android/pull/862) | **D** | -3 / +494 / +0; 2 | Упрощает version guard атомарного writer на −3LOC, но добавляет 494testLOC и затрагивает race/rollback safety. Рекомендовать закрыть minor consolidation; сохранить existing publication/identity/race regressions и qualification history. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: comparative performance OPEN; preflight CANCELLED; regression risk: high; maintenance: new legacy implementation/harness to maintain. | thematic independent; historical composition B5 |
| [#863](https://github.com/wa-pis/agent-paranoid-android/pull/863) | **D** | -8 / +162 / +11; 5 | −8LOC через перенос budget factory; дублирующий transport constructor не подтверждён как проблема. Рекомендовать закрыть; сохранять request budget freshness/boundary tests без frozen factory copies. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: unmeasured; regression risk: medium; maintenance: new legacy implementation/harness to maintain. | thematic independent; historical AE composition |
| [#864](https://github.com/wa-pis/agent-paranoid-android/pull/864) | **C** | +2 / +384 / +0; 2 | Единая SQL projection authorization может упростить будущую security policy, но сейчас no defect и +2prodLOC. Отложить до реального изменения policy; сохранять явные public sensitivity/source guards. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: performance OPEN; regression risk: high; maintenance: new legacy implementation/harness to maintain. | thematic independent; #865 targets separate full composition |
| [#865](https://github.com/wa-pis/agent-paranoid-android/pull/865) | **D** | -3 / +196 / +0; 2 | Три dict.setdefault вместо membership/read/store: −3LOC, +196tests, нет реальной проблемы. Рекомендовать закрыть как metric change; не вливать 37-commit composition через зависимую ветку. | See source diff and disposition; no new public capability; metric reduction alone is advisory; perf: performance and before/after comparison OPEN; regression risk: high; maintenance: new legacy implementation/harness to maintain. | base is full 400f composition, not main or #864 thematic head |
| [#866](https://github.com/wa-pis/agent-paranoid-android/pull/866) | **D** | -31 / +3333 / +73; 36 | Интеграция десяти refactors добавляет +3375 net lines суммарно ради −31production; подтверждённого defect fix нет. Не вливать всю композицию; рекомендовать закрыть интеграционный draft после owner disposition, сохранив heads/evidence. | one deferred SCC removed, but much larger maintained differential suite; no public feature; perf: no release/performance qualification of exact ten-only source; regression risk: high; maintenance: new legacy implementation/harness to maintain. | octopus contains exact heads #847–856; excludes #858–865 and bot PRs |

Подробные added/deleted, точные heads, target bases, merge-bases, свежие check counts и поля всех десяти критериев — в [машинная инвентаризация](evidence/product-stabilization-2027-pr-inventory.json). Даты/метрики из PR body приведены как исторические утверждения, не как повторно выполненный benchmark. Это физические diff-строки: `src/`, `tests/`, `docs/` учитываются раздельно; workflows, packaging и examples — `other`.

### #866: пересчёт и архитектурная цена

- Head `df7f5bfac21844152c4976f9ad8436412a4ade4e`, tree `35cfcfeb7cea493ef222d4f07658beddc0ff75cb`, реальная merge-base/current PR comparison `301a07f67d7a430d08580efe661ddcae46b34ed9`.
- Git octopus имеет 11 родителей: указанную base и все десять точных голов #847–856. Проверка `merge-base --is-ancestor` прошла для всех десяти. Сумма тематических диффов совпадает с интеграционным; #858–865 и Dependabot туда не входят.
- Проверено по Git numstat и GitHub files API: **production 176 added / 207 deleted = −31 LOC; tests 3504 / 171 = +3333; docs 73 / 0 = +73. 36 файлов, 3753 additions / 378 deletions, +3375 net LOC всего.** Исторические показатели подтвердились.
- Девять новых test-модулей содержат **3425 строк**. В семи из них имеется десять полных старых функций/выражений на **551 строку** (остальное — harness, fixtures, параметризация и проверки). Этот счёт включает docstrings/blank lines внутри извлечённых функций и не подменяет общее число test LOC.
- Реальная архитектурная польза: одна deferred SCC исчезает (#849), общие policy owners уменьшают риск будущего drift. Ни воспроизведённого user defect, ни продуктового speedup для полного ten-only состава не установлено. Новые приватные helpers/Protocol/alias ownership усложняют review и будущие изменения.
- Старые CI/body receipts не квалифицируют новое слияние с RC3. Из текущих 7 коммитов main поверх #866 base входят RC3 guard/version/docs changes. Прямой endpoint diff main..head включает их отсутствие; для оценки предлагаемого PR использована merge-base diff, не ошибочное объявление этих удалений новой feature scope. Нельзя брать старый whole tree как stable source.

### Дифференциальные тесты: постоянные контракты и разовое доказательство

| PR / модуль | Что сохранять как постоянную регрессию | Что относится к разовому evidence / как уменьшить копирование при будущей необходимости |
| --- | --- | --- |
| 847 identifier/scalable domain | Лексикографические ordinals, seed determinism, source-free identifiers, error-before-callback, budget admission и mutation resistance; small explicit expected outputs across engines. | Два одинаковых `_previous_domains` по6 строк и runtime monkeypatch old/new — qualification increment. Не нужны два постоянно поддерживаемых algorithm copies. |
| 848 inference rules | Highest priority, first rule index/tie semantics, rejection only conflicting highest actions, protected/unknown/category early gates. | В136LOC нет полного старого engine copy. Уже explicit expected outcomes; оставить только если сам algorithm change когда-либо принят. |
| 849 imports | Public exception identity, historic aliases/pickle compatibility, cold bootstrap import order. | В140LOC нет полного old implementation. Вытеснение поддерживаемых contracts только ради сокращения suite не допускается. |
| 850 row dispatch | Явные expected values/nulls/provenance, preserve/sensitive/unknown refusal, noncopy synthesis, mapped-before-fallback, Decimal/temporal semantics, deadline and receipt/execution safeguards. | 147-line complete `_transform_row` plus runtime oracle recompilation — разовое equivalence proof; сохранить frozen source/hash и raw results в evidence. При принятии patch заменить comparison-only cases explicit expected tuples/events. Сначала доказать что независимые guard tests не потеряны. |
| 851 native capture schemas | Bounded native tuple/type/duplicate/name/nullability admission, allowed type/DECIMAL boundaries per adapter, detached value-free errors, cleanup/import cancellation order. | 40+38-line copies PostgreSQL/Trino schema functions — equivalence oracle. Постоянно достаточно компактной таблицы input → expected schema/error и самостоятельных safety cases; adapters cannot share expected-policy implementation. |
| 853 provider JSON size | Exact UTF-8 bytes for Unicode/emoji, fixed payload budget edges, detached error envelope, lazy usage getters and public provider behavior. | Две9-line legacy serializers and private ownership/pickle oracle machinery не нужны постоянно ради9LOC. Таблица known bytes/expected errors сохраняет independent oracle. |
| 854 temporal mappings | Type/null/duplicate/shape checks, canonical/noncanonical ISO, Z/offset handling, DECIMAL ordering, value-free exceptions. | 71-line old complete validator string+self recursion — one-off. Сохранить original hash/evidence, заменить old/new pairs expected-value and refusal tables; explicit safety assertions remain. |
| 855 approval/source reference | Per-field sensitivity/approval remains controlling-TTY-only; exact policy/source/classification digest binding; mapping/generation kind separation; sorted bounded reads, mutation/cleanup/failclosed behavior. | 180-line old approval +45-line old loader are high-risk historical oracles. Не удалять до mapping всех unique safety scenarios на independent expected behavior tests и нового review. Archive evidence сохраняется побайтно; нельзя делать blanket removal. |
| 858 Parquet coercion | Strict scalar/nullability/Decimal/date coercion, row-major error precedence и value-free failure. | 40-line `_old_coerce_parquet_cell` — разовое доказательство, compact expected output/type/error table пригоднее permanent suite. |
| 859 Postgres methods | Оба public methods: type/connection/deadline/statement/limit order, all4 cumulative method combinations и sanitized execution errors. | Нет полного старого implementation copy; additions в existing test могут быть useful при реальной admission задаче, но refactor не обязателен. |
| 860 sensitivity alias | Три exact sensitive-field sets и safe-SELECT refusal cases +explicit Hypothesis example, вместе с прежним fuzz strategy. | Это постоянная security regression; отсутствует old implementation copy. Исторический alias guard mutant failed2cases как expected; второй physical mutant не запускался, не выдаётся за PASS. |
| 861 accounting | Cumulative policy/capture bytes checked at exact threshold, snapshot identity, callback mutation, admission/error order, cleanup обеих SQL variants. | 101+127-line full contextmanager caller strings — one-off equivalence; compact frozen payload sizes and explicit event sequence suffice if adopted. Performance diagnostic refused before execution: not speed evidence. |
| 862 atomic writer | Real stat identity/ctime/size, no-overwrite atomicity, four publication/rollback windows, attacker replacement refusal, fd closure and identity-limited cleanup. | 112-line old writer+2-line helper copy — one-off. Critical races cannot be removed simply because old/new equality is bulky. Prefer independent filesystem behavior contract with adversarial mutation and explicit final inventory; preserve historic canceled preflight and all prior source tests. |
| 863 MCP factory | Fresh budget per invocation, raw payload charged once, constructor→charge→return, finite defaults/boundary/refusal и entrypoint alias injection if supported. | Два8-line source strings +factory old/new harness — one-off. Explicit budget snapshot and constructor events are compact independent oracle. |
| 864 SQL authorization | Public sensitive source/alias sets, direct-source classifications, allowlist/bounds, canonical query fingerprint, failclosed first guard order and no data/provider use. | 164-line frozen authorization block (6defs) — one-off proof. Security classification table and independent expected fingerprints/errors must survive; не делать oracle из новой private helper. |
| 865 batch consistency | Domain/component/relationship conflicting signatures are refused in correct order, bounded snapshot/receipt binding и final validation. | 196-line characterization содержит **нет** полного old implementation; это public execution contract. Сама3-line metric change не оправдывает отдельную delivery chain; сохранить evidence и существующие negative cases. |

Ни один тест/исторический oracle в ходе этого аудита не удалён. Копии старых safety-critical реализаций могут быть полезны как зафиксированный исторический эталон; это не обязанность вечно исполнять весь differential harness в каждом обычном pytest. Любое сокращение постоянного suite требует case-by-case assertion mapping и независимого review; это отдельное обоснованное предложение, а не новый автоматический refactoring task.

### Минимальная полезная интеграционная композиция

[минимальная композиция](evidence/product-stabilization-2027-security-tests.patch) содержит только exact26-line diff `tests/test_property_safety.py` из #860; no production, docs, deps, workflows or version changes. Patch проверяется `git apply --check` на свежем main. Он **не применён** ни к stable, ни к общей ветке и не является новым PR. Исходная сохранённая голова #860: `3ab9f60747fcb161ab1566e3b211c1919a4831d5`.

Предлагаемый порядок: stable RC3 promotion сохраняет своё содержимое; после отдельного решения принять #860 в последующую development baseline. Workflow maintenance (#842/#763/#802) рассматривать отдельно с exact upstream review, а #760 заново спроектировать безопасно. Для этого не нужен большой #866 или композиционные предки #865. Все C/D ветки сохраняются до owner disposition; «потрачено время» не аргумент слияния.

### Неустранённый #760

Текущий patch меняет только две строки pyproject, расширяя `<0.336.0` до `<0.342.0`; lock и reviewed dependency policy не меняются. Existing [CI53160833016](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53160833016) имеет5failed Python jobs, [docs53160833122](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53160833122) —1failed docs job. В прочитанных failed logs: `unreviewed dependency range drift for trino`, два assertions что0.336.0 должен оставаться excluded, и `uv.lock needs to be updated`/`--check` вdocs. Это реальная несогласованность и security range reopening, а не infrastructure-only failure. Upstream PR-body CVE statement не считается самостоятельной проверкой advisory. Не чинить путём удаления safety checks или blanket policy relaxation.

### Активные OpenSpec / незавершённая работа

| Active ID | Незакрытых checkbox | Product disposition |
| --- | ---: | --- |
| `bounded-profile-statistics` | 1 | Нужно внешнее provenance/version evidence; adapter fix только после воспроизведения. AI не создаёт внешнюю фактологию. |
| `deep-refactor-original-targets` | 11 | Приостановить обязательные числовые completion gates и hourly deep-refactor work; сохранить measurements/history; качественные compatibility/privacy/resource gates действуют для реально нужных изменений. Не помечать unmet targets выполненными. |
| `external-feedback-1-6` | 1 | Нужны реальные исторические Trino auth/config evidence и причина401; release publication не закрывает. |
| `fix-unpublished-stable-documentation-guard` | 6 | RC3 уже опубликован/верифицирован; tasks checklist отстаёт от evidence. Root должен сверить точные receipts/baseline и помечать/архивировать только подтверждённое; данный triage этого не сделал. |
| `port-local-improvements-1-7-1` | 1 | Остаётся explicit-SHA human review decision; technical AI review не substitute. |
| `project-evidence-and-onboarding` | 2 | Независимый human security review и настоящий participant ETL pilot; automated run/AI review не substitute. |
| `trino-authenticated-profiling` | 1 | Внешние version/config facts для authenticated failure; не менять defaults без воспроизведённого gap. |

Все7active IDs перечислены; `_template` иarchive исключены. В [машинная инвентаризация](evidence/product-stabilization-2027-pr-inventory.json) сохранены исходные unchecked task texts. Неизменные исторические журналы не переписаны. На момент отдельного локального среза было174registered worktrees и132local branches не ancestor свежего main. Четыре worktree имели dirty files, включая активную работу root по stable; они не очищались/неизменялись. Это не174активных task: большинство — сохранённые historical sandboxes; ownership/retention disposition нужен до отдельного удаления.

### Стоимость процесса и предложения

По existing commit check-runs24openheads получено **1356 distinct contexts**, суммарные started→completed интервалы **2218.8job-min = 36.98job-hour**. Это сумма параллельных job durations, не elapsed wall time, не billed runner time/$, не полная история повторов и отмен. Срез включает literal composition+PR contexts на одном head #865 (91checks), поэтому ID дедуплицированы. У22heads50success+5skip; у#76043success+6failure+6skip; у#86586success+5skip. Существующий PR body51success относится к прежнему срезу/контекстам и не заменяет свежий API.

Предложения без скрытого изменения policy:

1. Один полезный change → один thematic PR, при необходимости один проверяемый integration checkpoint. Не10 отдельных extraction PR плюс обязательная octopus composition только ради metric progress. Для #866 сейчас10sourcePR+1integrationPR на31production saved line; необходимость11CI qualification cycles не подтверждена пользовательской задачей.
2. Не выполнять заново дорогостоящий acceptance для неизменного SHA/tree/environment при уже подходящем source-bound receipt. Отличать source, synthetic merge, literal composition, final main, distributions и docs identities; reuse — только в действительно применимом scope.
3. При возобновлении полезной задачи пользоваться одним компактным ledger+machine receipts вместо отдельного narrative report на каждый helper. Поддерживать одну таблицу task/acceptance disposition и ссылки на неизменяемые evidence.
4. Differential qualification runs сохранять как immutable evidence. Постоянный regression suite ориентировать на explicit public behavior/safety contracts. Не удалять whole oracle blocks без mapping unique scenarios; не генерировать новую волну «сокращений тестов» ради LOC.
5. Workflow/dependency updates группировать по общей supply-chain review причине, когда это допустимо policy; не добавлять в frozen stable. Сохранять Dependabot/security scans/CI/release gates. Любое изменение trigger/matrix/gate/retry policy — отдельное reviewable предложение, а не действие этого отчёта.
6. Retention/cleanup174worktrees — отдельный согласованный lifecycle process: определить автора/владельца, сохранить durable refs/evidence, затем удалить только unused own sandbox. В этом аудите ни stash/reset/rebase/delete, ни архивирование чужой работы не выполнялись.

Все GitHub источники — primary API/PR/files/check-runs и существующие logs; все ссылки на PR приведены в таблице. Дополнительные raw API responses, исходные oracle-файлы и counts сохранены рядом. Новых дорогостоящих pytest/CI/benchmarks для24PR не запускалось.


## Приложение 2. Продуктовый аудит, сценарии и программа пилотов

Срез 2027-01-02. Это автоматическая операторская репетиция, **не внешний
пользовательский пилот**. Участников: 0. Ни с кем не связывались. Публичный wheel
`1.9.0rc3` установлен в новую venv CPython 3.11.2 / macOS 27.2.1 / arm64.
SHA256 wheel: `7c7e89d9d453b3f5d151bfbea632d3beadb79d7c1dc99ba91ce8af7036c69619`
(499772 байта); package source: `2059d8a58045b148a0f4d2fc82295ffc83e44974`.
Документация и примеры прочитаны из свежего main
`03f1929a36f67fbd02fb3e4f041724054d8040e6`.

### Решение для координирующего отчёта

Шесть вымышленных сценариев выполняются; явные PK/FK, точные денежные
сверки, независимая валидация и SQLite-загрузка работают на этом артефакте.
11 повторно созданных файлов CSV/JSON побайтово совпадают в одном окружении.
Публичный Python API example дополнительно создаёт и валидирует 16 JSON-записей.
Нового подтверждённого runtime-блокера stable этот аудит не установил.
Решение GO/NO-GO по stable должно учитывать отдельные exact-SHA release gates.

Главная обнаруженная проблема — доступность правильного маршрута и объяснение
границ, а не скорость этих маленьких примеров. Текущий pilot-guide ошибочно
отрицает DDL import вообще; банковский пример спрятан в roadmap; после MCP
generation overrides ранний spec не совпадает с manifest и возвращается
`Tool execution failed` без подсказки. Указание сохранённого effective spec
разрешает последний случай без изменения правил или данных. Фактический
неуспех сохранён, а не исключён из результатов.

Эти наблюдения обосновывают узкую корректировку EN/RU docs отдельно от stable.
Они не доказывают востребованность, самостоятельный успех новичка, принятие
продукта или достижение трёх-/пятнадцатиминутного пользовательского ориентира.

### Метод и границы

Установлены опубликованный wheel и только затем optional `mcp` extra; исходники
APA не импортировались из checkout. Использовались README, user docs,
публичный `--help`, опубликованные MCP tool schemas и записанные артефакты.
Внутренняя реализация не использовалась для обхода недостатков инструкции.
Примерам e-commerce, banking и DDL по документации нужен checkout; использован
изолированный checkout указанного main. CLI demo выполнено вне checkout.

Все входы вымышленные: bundled demo, `examples/postgres_ddl/schema.sql`,
авторская flat JSON Schema, `examples/relational_csv`, `examples/banking`,
две строки MCP-фикстуры с reserved example.com email. Внешняя БД, provider,
production data, transformation и локальные preservation receipts не использованы.
MCP — реальный stdio server и официальный Python SDK `ClientSession`, не mock.
Desktop-клиент, его UI/permissions и реальная человеческая approval-сессия не
проверялись; `approve_dataset_plan`/`recover_dataset_plan` не вызывались.

Базовая загрузка wheel и установка зависимостей без pip cache: **6.1677 с**.
Создание venv успешно, но отдельного секундомера на этот шаг не было.
Дополнительная установка MCP: **6.7175 с**. Общая базовая venv используется во
всех сценариях; установка не выполнялась повторно шесть раз. Установленные
версии полностью сохранены в `logs/freeze.stdout` и `logs/freeze-final.stdout`.
В частности Faker 40.83.0, Pydantic 2.14.4, PyYAML 6.0.5, MCP SDK 2.4.1.
Репозиторный lockfile и глобальные пакеты не изменены.

Время ниже — elapsed time процессов с нового запуска Python, а не время чтения,
авторства схемы, ревью или ввода команд человеком. Большой throughput, RSS и
производственная ёмкость здесь не измерялись. Документы читались локально
пакетными чтениями/поиском: число UI-переходов не измерено; вместо выдуманного
click count записаны реально использованные пути документов.

### Шесть выполненных сценариев

| Сценарий | Результат | До генерации, с | Генерация/валидация, с | Основные команды после setup | Ручные исправления | Документов использовано |
| --- | --- | ---: | ---: | --- | --- | ---: |
| Quick Start | 12 customers; CLI revalidation PASS | 1.0682 | 1.3410 | demo + validate; просмотр/проверка отдельно | 0 | 3 |
| PostgreSQL DDL | 20 catalog_items + 20 purchases; 104 checks PASS | 0.5865 | 0.8598 | import, generate, validate | 0 | 3 |
| JSON Schema | 30 widgets; 33 checks PASS | 0.5590 | 0.8257 | import, generate, validate | 0 исправлений; 1 авторский входной файл | 3 |
| E-commerce | 12×3 таблицы; 53 checks + SQLite PASS | ≤1.3830 | 1.6277 | launcher + ETL checker: 2 пользовательские / 6 внутренних команд | 0 | 4 |
| Banking | 4 accounts / 24 transactions; Decimal PASS | 0.2707 | 0.5030 | runner + verify-only | 0 | 2 |
| MCP | 4 customers; corrected fresh workflow 4/4 PASS | ≤1.0506 | 1.0506 для чистого корректного повтора | 4 tool calls + initialize/tools-list | 1 исправление spec_path; отдельно 1 исправление audit harness | 5 |

Для e-commerce и MCP точный момент первого полезного файла внутри launcher/
session отдельно не засекался; указана верхняя граница по завершению всего
процесса. Числа не округлены до вымышленного времени человека.

#### Quick Start

После установки выполнены `test-data-agent demo --output artifacts/demo`,
`doctor`, отдельный `validate` против сохранённого `dataset_spec.json`.
CSV просмотрен локально; 12 строк, manifest содержит `synthetic=true`,
`source_rows_copied=false`, `validation_valid=true`. Повтор demo и отдельно
документированного `generate-from-csv` для 25 строк дал те же CSV bytes.
README demo не требует клона; First CSV tutorial требует `tests/fixtures` или
ссылочного executable example из checkout. Это разные условия начала работы.

#### PostgreSQL DDL

Выполнены три команды из CLI reference с вымышленным
`examples/postgres_ddl/schema.sql`, `--count 20 --seed 7`.
Независимый checker без импорта APA повторно читает CSV: 20 уникальных PK каждой
таблицы, все FK разрешаются, quantity 1–12, цены — точные DECIMAL с двумя
знаками в объявленном диапазоне. SQL не исполнялся.
Это поддержка **ограниченного** CREATE TABLE, не произвольного dump:
SERIAL/defaults, quoted/schema-qualified names, composite keys, nullable поля и
более сложные CHECK не поддержаны. Даже INTEGER/INT key bounds имеют известный
общий safety veto, явно описанный reference. Успех BIGINT-примера не снимает
эти ограничения и не доказывает import пользовательской production-схемы.

#### JSON Schema

Авторская схема строго draft 2020-12: required integer quantity 1–12, boolean
enabled, string label length 3–12, `additionalProperties=false`. Она сохранена
в `artifacts/widgets-schema.json`. Import, generate JSON и validate прошли.
Независимый checker проверил **raw** JSON types, bounds, length, exact key set и
30 записей, а не только DatasetSpec scalar coercion. Это плоское подмножество,
не nested/array/reference/nullable/number JSON Schema или general instance
validator. Готового сквозного JSON Schema input fixture в пользовательском
примере не было; потребуется авторство входной схемы или ещё один понятный
пример, а не новый importer/абстракция.

#### E-commerce и Banking

Документированный e-commerce launcher прошёл profile/infer/fixed fictional
review/generate/revalidate. `check_etl.py` сверил item arithmetic и суммы заказов
точной десятичной арифметикой, загрузил SQLite in-memory с integer cents,
повторил сверки и отверг четыре мутации: два FK, item total, reversed dates.
Это автоматический целевой ETL rehearsal, не внешний pilot.

Banking runner и verify-only сверили 4 счёта/24 проводки; дополнительный checker
без APA imports независимо подтвердил PK/FK, наличие положительных и
отрицательных сумм, сумму postings каждого счёта и
`closing_balance = opening_balance + net_change` через `Decimal`. Не проверены
double-entry, transfers, FX, chronological balances или regulatory fitness;
они не входят в контракт примера.

#### Реальный MCP: сохранённый неуспех и корректный маршрут

`agent-paranoid-android[mcp]==1.9.0rc3` установил SDK 2.4.1 внутри заявленного
диапазона `>=1.28.1,<3.0.0`. SDK обнаружил 16 инструментов. Использован direct
операторский маршрут, заранее разрешённый заданием, не поддельное human approval.

1. `profile_csv(customers.csv → profile.json)` — PASS.
2. `infer_dataset_spec(profile.json → dataset_spec.json,count=4)` — PASS.
3. `generate_dataset(dataset_spec.json → generated,seed=81,format=csv)` — PASS.
4. `validate_dataset(dataset_spec.json,generated,output=revalidation.json)` —
   FAIL с фиксированным `Tool execution failed`; отчёт не опубликован.

Публичный permissions contract требует spec с matching manifest. Через чтение
публичных артефактов выяснено: inference оставил seed=null/format=json, а
generation override сохранил seed=81/format=csv в
`generated/dataset_spec.yaml`. CLI reference также объясняет effective saved
spec. После передачи именно этого файла MCP validate дал PASS. Никакие данные,
manifest, settings или проверки не удалялись/не ослаблялись. CLI validate той же
исходной пары отдельно дал PASS; этот интерфейсный контраст объясняет, почему
общая диагностика особенно мешает пользователю, но сам по себе не доказывает
нарушение заявленного matching-manifest MCP контракта.

Новый workspace затем прошёл все четыре исправленные calls с первого прохода
за 1.0506 с. Первый ошибочный маршрут сохранён в `mcp-results.json` и logs;
исправление — `mcp-results-effective.json`, чистый повтор —
`mcp-results-repeat.json`. Всего 9 tool calls: 8 success, 1 contract refusal.
Во всех ответах отсутствуют две source canary email строки, rows не возвращены.
Суммарное время первоначального discovery/маршрута/коррекции: 4.2115 с,
включая отдельную ошибку **авторского audit harness**: SDK 2 назвал Python field
`input_schema`, а прежняя форма `inputSchema` вызвала AttributeError при печати
schema. Исправлен serializer `model_dump(by_alias=True)`; это не ошибка APA.

### Пять ролей

| Роль | Задача и вход | Ценность | Ручная настройка / барьер | Почему отказаться / использовать снова |
| --- | --- | --- | --- | --- |
| Backend developer | Тестовые сущности и связанные записи; schema/spec/CSV | Seeded fixtures, PK/FK, executable rules и повторяемый export | Установка Python, review spec; DDL только bounded subset | Откажется при неподдержанном обычном DDL или более простой собственной фабрике. Вернётся при экономии поддержки связанных fixtures |
| Data Engineer | ETL/integration rehearsal; CSV folder или authored spec | Multi-table CSV, exact totals, manifests, independent SQLite check | Checkout примеров, review inferred/rejected relationships; подключение реальной ETL отдельно | Не получит faithful source distributions или general query preservation автоматически. Вернётся, если набор проходит целевой ETL без ручного ремонта |
| QA engineer | Воспроизводимые valid/boundary/controlled-invalid cases | Детерминированные datasets и явные validation reports | Явное моделирование правил и expected invalid cases | Откажется, если текущее seeded pytest fixture решает задачу дешевле. Вернётся, если ошибки и негативные сценарии легче воспроизводить |
| Аналитик данных | Прототип отчёта/BI без source rows; safe profile/spec | Связи, размеры, суммы для функционального прототипа | Самостоятельные правила, периоды, distributions; domain utility review | Не заменяет statistical synthesizer/anonymity evaluation. Вернётся для проверки структуры и pipeline, если не нужна статистическая похожесть |
| AI-agent/MCP developer | Автоматизировать metadata→spec→generation→validation | Workspace-confined stdio tools, bounded summaries, seed | Optional extra, absolute executable/workspace, client permissions, spec review | Откажется при непрозрачном Tool execution failed и сложной настройке. Вернётся при стабильных schemas и полезной автоматизации существующей задачи |

Это гипотезы task fit из выполненных сценариев. Ни retention, ни willingness to
recommend, ни преимущество над существующими инструментами ими не доказаны.

### Подтверждённые места трения и безопасные изменения

| Наблюдение до изменений | Последствие | Минимальная корректировка |
| --- | --- | --- |
| EN/RU pilot guide говорит, что DDL вообще не CLI input | Пользователь не находит уже работающую функцию | Разделить stable 1.8.2 и bounded RC3 import; ORM оставить неподдержанным |
| README маркирует JSON Schema RC1, DDL отсутствует в starting points | Неясно, какой кандидат установить и где начать | Ссылка на exact RC3 evaluation и bounded routes, без смены stable pin |
| Main docs entry перегружен несколькими кандидатами и старыми статусами | Первый полезный маршрут ниже служебной истории | Оставить текущий RC3, сохранить старые свидетельства по History link |
| Banking доступен из roadmap, не из user entry | Готовый полезный сценарий трудно обнаружить | Ссылка на существующий пример, без новой команды |
| MCP direct workflow не показывает saved effective spec | Воспроизводимый generic отказ после overrides | EN/RU четыре tool examples и безопасный matching-manifest recovery hint |
| RU installation содержит оговорку старого аудита wheel 1.6 как текущую | Неясно, проверялись ли актуальные публичные пакеты | Явно пометить historical audit и дать текущие release-status links; старый quality-report не менять |
| First CSV tutorial требует checkout; JSON Schema требует авторского input | Лишняя настройка вне self-contained demo | Объяснять условия до команд; готовый JSON fixture предложить отдельно после спроса |
| Точное число human document jumps не измерялось | Нельзя заявить простоту navigation цифрами | Внешний pilot с наблюдением, не выдуманный показатель |

В отдельной продуктовой ветке локально исправлены первые шесть пунктов в восьми README/
EN/RU user doc files. Runtime, зависимости, lockfiles, baseline safety contracts,
release evidence и исторические отчёты не изменены. README остаётся в своём
существующем focused-entry contract; numeric code reduction не является целью.
Independent review и GitHub publication этих исправлений — отдельное независимое ревью и PR gate.

### Программа 3–5 настоящих внешних пилотов

#### Кого пригласить после разрешения владельца

Предложить 3–5 независимых участников с реальной повторяющейся задачей:
backend/QA (1–2), ETL/database integration (1), BI/analytics (до 1), MCP integration
(до 1). Это варианты набора, не участники. При малом числе людей совмещать роли,
но считать уникальных участников и не делать статистических выводов о рынке.
Владелец отдельно разрешает контакты, выбирает участников и согласует хранение
анонимизированной обратной связи. Никого не зарегистрировано и не приглашено.

#### Короткая инструкция участника

1. Выберите одну текущую тестовую задачу и запишите, как решаете её сейчас.
2. Начните с опубликованной проверяемой версии в новой venv. Оставьте исходные
   protected data в своей среде; первая сессия — только fictional fixture.
3. Выполните README demo и найдите manifest/validation. Для целевой задачи
   выберите DDL/JSON, e-commerce, banking или MCP recipe; ограничения прочитайте
   до начала, не ищите недокументированные обходы в исходниках.
4. Проверьте specification, seed и инварианты. Зафиксируйте каждую помощь,
   ручную правку, ошибку и переход документации; не передавайте реальные строки
   или секреты AI/организатору. При safety refusal не выключайте проверку.
5. Загрузите результат в свой локальный test target. Сверьте инварианты независимо
   от summary APA. Оцените, заменяет ли это текущий workaround.
6. Ответьте на вопросы; через 30 дней отдельно отметьте фактический повторный
   запуск для полезной задачи. Намерение вернуться не равно повторному использованию.

#### Воспроизводимые задания

| Направление | Безопасная первая задача | Проверка успеха |
| --- | --- | --- |
| Backend/QA | README demo, затем import fictional DDL → two-table CSV | Самостоятельная установка; PK/FK; пригодная загрузка в local test fixture |
| ETL/database testing | `examples/relational_csv/run.sh`, затем `check_etl.py` | Три таблицы загружены, exact totals, 4 invalid mutations отвергнуты; затем собственная независимая ETL задача |
| BI/analytics | Тот же e-commerce dataset в локальном отчёте | Обновление модели и групповых сумм корректно; участник понимает, что source statistical fidelity не обещана |
| Banking QA | `examples/banking/run.py` и `--verify-only` | 4/24, exact account reconciliation; не выдавать за double-entry bank system |
| MCP | Установить `[mcp]`, настроить один stdio server, discovery, four direct tools либо review-first flow с настоящим review | Пути остаются в workspace, summaries без rows, effective spec matches manifest; реальный client/task outcome записан |

#### Что и когда измерять

Одна 30–60-минутная наблюдаемая сессия: t0 до venv/install, t_install, t_first
useful CSV, t_valid_bundle, t_target_task. Отдельно network wait, docs reading,
review и command time. Считать команды, документы/переходы, ручные правки и
подсказки наблюдателя; фиксировать fail и прекращённые попытки, а не исключать их.
Записать package/client/Python/platform, safe task dimensions, seed и spec hash,
но не participant identity/source content в публичном отчёте.

Начальные **предлагаемые**, согласуемые до сессии ориентиры: demo ≤3 мин;
полезный валидный набор ≤15 мин; самостоятельная установка и целевая задача
успешны; обязательные PK/FK/money/business checks без нерешённых ошибок.
Внешняя ETL success ≥80% и repeat use ≥50% через 30 дней — гипотезы программы,
не принятые gates и не результаты этого аудита. Всегда публиковать numerator/
denominator и помощь. При 3–5 людях это качественный discovery, не market proof.
При выходе raw PII/secrets/source rows или обходе approval остановить сценарий,
сохранить только безопасную диагностику и передать подтверждённый дефект владельцу.

#### Анкета после задачи

1. Какую задачу пытались решить и чем пользовались до APA? Сколько это занимало?
2. Где впервые не знали следующего действия? Какая подсказка потребовалась?
3. Какие отношения/правила пришлось исправить и было ли понятно, почему?
4. Получилось ли применить данные в целевом тесте/ETL/отчёте? Как проверили?
5. Чего ожидали от похожести данных, что APA намеренно не обещает?
6. Что заняло больше всего ручной работы? Что убрать из workflow?
7. Насколько пригоден результат, 1–5, и какое конкретное несоответствие осталось?
8. Стали бы рекомендовать для такой задачи? Чем заменили бы APA?
9. Что должно произойти, чтобы запустить снова? На D+30: был ли реальный повтор,
   для какой безопасно описанной задачи, и что помешало, если не было?

#### Форма проблемы и таблица результатов

Issue template: anonymous participant id; role/task; date; exact version/client/
platform; safe fixture and command; expected/actual result; exit/fixed error;
required rule/target impact; reproducibility; hints/manual edits; workaround;
severity; redacted artifact references. Не прикладывать raw production CSV,
схемы с секретами, credentials, PII или содержимое provider response.

[пустой шаблон результатов](evidence/product-stabilization-2027-pilot-results-template.csv) содержит только заголовки, **0 строк результатов**. Поля:
participant_id, role, task, date, package_version, platform, install_seconds,
first_useful_result_seconds, commands, manual_edits, doc_transitions, hints,
install_success, task_success, required_rules_valid, target_load_success,
quality_1_to_5, would_recommend, reused_at_day_30, issues, limitations.
Не заполнять таблицу автоматическими репетициями из этого отчёта.

### Доказательства и повторение

В одной папке сохранены `environment.json`, `commands.jsonl`, stdout/stderr
каждой команды, [метрики сценариев](evidence/product-stabilization-2027-user-scenarios.json), `independent-checks.json`, `reproducibility.json`,
wheel, safe input/output artifacts, `mcp_rehearsal.py`, все requests/responses и
`independent_checks.py`. Генерация повторена в новых папках; старые outputs не
перезаписывались. Для повторения создать новую venv/output root, установить
точный wheel, выбрать команды из `commands.jsonl` с новыми destination paths,
использовать `mcp-requests-corrected.json` для успешного MCP route. Исходный
`mcp-requests.json` намеренно сохраняет наблюдённый отказ.

Полнота: базовые six scenarios, реальные MCP SDK calls, independent invariants и
same-environment bytes проверены. Не проверены Windows/Linux новичком, desktop
MCP UI, чтение инструкций человеком, cold package index на другой сети,
реальное использование/retention, arbitrary DDL/JSON input, capacity или source
statistical fidelity. Новые runtime/command abstractions на основании аудита
не добавлены.

### Проверка локальных doc-исправлений

На итоговых восьми file hashes: 169 focused documentation/release-artifact tests
PASS, strict MkDocs PASS, git diff --check PASS. Отдельная проверка entrypoint
и release documentation contract: 62 PASS. Начальные два ограничения entrypoint
исправлены без изменения тестов; временные отсутствующие coordinator report link
и устаревший active OpenSpec inventory исправлены координатором. Все начальные
логи сохранены. Before/after SHA256 и команды — documentation-verification.json.
Ни commit, ни push не выполнены; независимое ревью остаётся отдельным gate root.


## Приложение 3. Конкуренты и предлагаемый продуктовый roadmap

Проверено **2027-01-02 UTC** по официальной документации, репозиториям и свежему read-only GitHub API. APA: `03f1929a36f67fbd02fb3e4f041724054d8040e6`; проверенный кандидат — `1.9.0rc3`, рекомендуемая stable — `1.8.2`. Это кабинетное исследование: конкуренты не устанавливались, платные кабинеты не открывались, сравнительные бенчмарки и пользовательские пилоты не выполнялись. Даты обращения и ограничения источников находятся в [реестре официальных источников](evidence/product-stabilization-2027-competitor-sources.json); свежие признаки `archived` и `pushed_at` — в [срезе репозиториев](evidence/product-stabilization-2027-competitor-repositories.json).

### Решение для владельца

Предлагаемая ниша APA — **повторяемый локальный набор связанных тестовых данных с исполняемыми правилами и отдельной валидацией**, который можно одинаково получать через CLI, Python и MCP, не передавая исходные строки модели. Это проверяемая техническая комбинация, а её востребованность и экономия времени относительно скриптов ещё требуют внешних пилотов. Свойства APA описаны в [матрице источников/выходов](https://github.com/wa-pis/agent-paranoid-android/blob/03f1929a36f67fbd02fb3e4f041724054d8040e6/docs/reference/source-output-matrix.md) и [README](https://github.com/wa-pis/agent-paranoid-android/blob/03f1929a36f67fbd02fb3e4f041724054d8040e6/README.md).

Уникальность отдельных возможностей утверждать нельзя. Mimesis уже документирует связанные схемы и FK; Tonic Fabricate и mostlyai-mock имеют MCP; json-schema-faker имеет JSON Schema и seeded CLI. Выбор APA должен подтверждаться завершённой пользовательской задачей и меньшими затратами сопровождения, а не наличием одного чекбокса. [Mimesis](https://mimesis.name/latest/relational.html), [Fabricate](https://www.tonic.ai/pricing), [mostlyai-mock](https://mostly-ai.github.io/mostlyai-mock/), [json-schema-faker](https://github.com/json-schema-faker/json-schema-faker).

Новые направления не нужны для продвижения RC3 в stable. После stable: 3–5 разрешённых владельцем пилотов, исправление наблюдаемых препятствий, затем решение о содержании 1.10.0. Web UI, REST API, Plugin SDK, распределённая генерация и новые интеграции остаются вне предлагаемого объёма.

### Как читать матрицы

**Д** — документированная возможность, прочитанная в официальном источнике; это не наш runtime-тест. **К** — требуется код/сериализатор/обвязка пользователя. **НП** — в просмотренных источниках не подтверждено; не означает «невозможно» или «отсутствует». **И** — историческая возможность архивированного продукта; текущая доступность сервиса не подтверждена. **П** — заявленный поставщиком результат, который здесь независимо не проверялся. Каждая строка имеет источник; все относятся к дате среза выше. Экосистемы и редакции разделены: SDV Community и Enterprise, Tonic Fabricate и Structural, MOSTLY SDK и mostlyai-mock имеют разные контракты.

### Доступность, установка, локальность, стоимость

| Решение | Назначение и доступность | Старт и локальность | Лицензия / опубликованная цена |
| --- | --- | --- | --- |
| Faker (Python) | Провайдеры значений для Python-тестов; repo не архивирован | `pip install Faker`; локальные вызовы, без обязательной модели | MIT; отдельной платы за библиотеку нет. [Документация](https://faker.readthedocs.io/en/stable/) |
| Mimesis | Python-провайдеры, структурированные и связанные схемы; repo не архивирован | `pip install mimesis`; Python 3.10+; локальная библиотека без обязательных зависимостей | MIT. [Установка](https://mimesis.name/latest/installation.html), [repo](https://github.com/lk-geimfari/mimesis) |
| SDV | Обучение табличной модели на данных, single/multi-table; repo не архивирован | `pip install sdv`; локальные CPU; Enterprise — лицензируемый Python SDK/on-prem | Community BSL 1.1 с ограничениями Synthetic Data Service, переходом конкретной версии к MIT через 4 года; Enterprise — запрос цены. [Обзор](https://docs.sdv.dev/sdv), [точный LICENSE](https://github.com/sdv-dev/SDV/blob/main/LICENSE), [Enterprise](https://docs.sdv.dev/sdv/explore/sdv-enterprise) |
| Datafaker | JVM-провайдеры, Java/Kotlin/Groovy; repo не архивирован | Maven/Gradle; Java 17+ для 2.x/3.x; локально | Apache-2.0. [Repo](https://github.com/datafaker-net/datafaker) |
| Mockaroo | Веб-конструктор и API тестовых данных | Browser/API; Enterprise Docker для собственного cloud/datacenter; offline-лицензирование отдельно не проверялось | Free: 1k строк/файл, 200 API-запросов/день; Silver $60/год; Gold $500/год; Enterprise $7,500/год, USD. [Тарифы](https://www.mockaroo.com/pricing) |
| Tonic Fabricate | AI-проектирование и генерация с нуля, Enterprise masking | Cloud; Enterprise self-hosted; полностью offline-конфигурация НП | Free $10 credits/месяц; Plus $29/месяц с $25 credits и доплатой за использование; Enterprise — запрос цены. [Тарифы](https://www.tonic.ai/pricing) |
| Tonic Structural | Коммерческое маскирование/подмножества существующих БД | Cloud или Enterprise self-hosted; это отдельный продукт | Professional/Enterprise — запрос цены; лицензия сервиса, не лицензия Faker-подобной библиотеки. [Тарифы](https://www.tonic.ai/pricing) |
| Gretel (исторический SDK) | Python CLI/API, локальные Docker jobs; SDK и gretel-synthetics архивированы | Старая установка `gretel-client` описана; работоспособность API/ключей сегодня НП | SDK Apache-2.0; старую цену сервиса не переносим в 2027. [SDK](https://github.com/gretelai/gretel-python-client), [организация](https://github.com/gretelai) |
| NVIDIA NeMo Data Designer | Актуальное соседнее решение для LLM/multimodal SDG; repo не архивирован | `pip install data-designer`; library + свой LLM endpoint или NeMo service; локальная библиотека не равна offline-модели | Apache-2.0 для library; отдельные лицензии моделей и стоимость inference/service. [Repo](https://github.com/NVIDIA-NeMo/DataDesigner), [deployment](https://docs.nvidia.com/nemo/datadesigner/latest/concepts/deployment-options) |
| MOSTLY AI SDK | Обучаемая табличная/языковая генерация; repo не архивирован | `mostlyai[local]`, Python 3.11+; локальные CPU/GPU; air-gap требует wheels и применимых model files | Apache-2.0 SDK; стоимость compute своя, актуальный Enterprise тариф НП. [Repo](https://github.com/mostly-ai/mostlyai) |
| mostlyai-mock | Отдельный prompt-based табличный Python/MCP продукт | `pip install mostlyai-mock`; нужен выбранный LLM endpoint/key; offline НП | Apache-2.0; inference оплачивается отдельно. [Repo](https://github.com/mostly-ai/mostlyai-mock), [документация](https://mostly-ai.github.io/mostlyai-mock/) |
| Neosync | Исторические anonymize/sync/synthetic pipelines; repo архивирован 2025-08-30, README сообщает приобретение Grow Therapy | Сохранён self-hosted код; текущие cloud/support/security maintenance НП | MIT вне `ee/`, отдельные условия `ee/` и third-party компонентов. [README](https://github.com/nucleuscloud/neosync/blob/main/README.md), [LICENSE](https://github.com/nucleuscloud/neosync/blob/main/LICENSE.md) |
| json-schema-faker | JSON-документы по JSON Schema; repo не архивирован | Node/npm или готовый CLI binary; локально | MIT. [README](https://github.com/json-schema-faker/json-schema-faker), [LICENSE](https://github.com/json-schema-faker/json-schema-faker/blob/master/LICENSE) |

На 2027-01-02 GitHub API подтвердил архивирование обоих проверенных Gretel repos и Neosync, а также отсутствие архивирования у остальных перечисленных repos. Это не сертификат качества или SLA. Gretel.ai перенаправляет на [NVIDIA SDG](https://www.nvidia.com/en-us/use-cases/synthetic-data-generation-for-agentic-ai/); старые обещания Gretel не выдаём за доступные возможности нового продукта. Причину приобретения Gretel и юридическую преемственность API это исследование не устанавливает. У Neosync первичный README называет **Grow Therapy**, а не Supabase. [Gretel URL](https://gretel.ai/), [Neosync README](https://github.com/nucleuscloud/neosync/blob/main/README.md).

Цены — публичный снимок, не коммерческое предложение. Бесплатная библиотека также требует разработки, CI, памяти, диска и поддержки. Нельзя сравнивать стоимость SaaS и нулевую лицензионную цену как полную стоимость задачи.

### Управление данными и проверками

| Решение | Детерминизм | Связанные таблицы | Бизнес-правила и валидация |
| --- | --- | --- | --- |
| Faker | Д: seed; та же последовательность вызовов и версия; патч-версии могут менять значения | К: связь и жизненный цикл PK/FK в приложении | К: тесты/проверки домена пользователя. [Документация](https://faker.readthedocs.io/en/stable/) |
| Mimesis | Д: seed, версия/порядок вызовов существенны | Д: `SchemaBuilder`, `ref`, автоматическое разрешение зависимостей, с 20.0.0 | Д: Python callbacks/transformations; эквивалент универсального rule-validator НП. [Relational](https://mimesis.name/latest/relational.html), [seed](https://mimesis.name/latest/random_and_seed.html) |
| SDV | Д: механизм reset sampling в коде; универсальная byte identity across training/hardware НП | Д: HMA; документация ориентирует на небольшую схему около 5 таблиц/один уровень; Enterprise HSA отдельно | Д: constraints; сложные multi-table CAG — Enterprise bundle. [HMA](https://docs.sdv.dev/sdv/modeling/multi-table-synthesizers/hmasynthesizer.md), [CAG](https://docs.sdv.dev/sdv/explore/sdv-bundles/cag), [код reset](https://github.com/sdv-dev/SDV/blob/main/sdv/single_table/base.py) |
| Datafaker | Д: seeded `Random` | К: межтабличная сборка; полный relational engine НП | Д: схемы/выражения; независимая доменная проверка — К. [Сайт](https://www.datafaker.net/), [usage](https://www.datafaker.net/documentation/usage/) |
| Mockaroo | НП: seed-контракт не найден в прочитанном API | НП в доступной без sign-in странице Scenarios; не делаем вывод об отсутствии | Д: formula field; доказательство точных финансовых инвариантов НП. [API](https://www.mockaroo.com/docs), [Scenarios](https://www.mockaroo.com/scenarios) |
| Tonic Fabricate | НП: повторяемость AI generation не доказана | Д: multi-table/rule-based databases в документации; конфигурация по редакции | Д: rule-based enterprise; validation agent в Plus; результаты проверки — П. [Guide](https://docs.tonic.ai/fabricate), [тарифы](https://www.tonic.ai/pricing) |
| Tonic Structural | Д: statistics seed даёт consistency; не общий deterministic SDG contract | Д: FK synchronization, virtual FK, subsetting | Д: конфигурируемые generators; формальные денежные правила НП. [Consistency](https://docs.tonic.ai/app/generation/generators/generator-characteristics/consistency), [FK](https://docs.tonic.ai/app/generation/foreign-keys) |
| Gretel | И; текущий контракт не квалифицирован | И; актуальный end-to-end сервис НП | И; не распространяем старые claims на NVIDIA. [SDK](https://github.com/gretelai/gretel-python-client) |
| NeMo Data Designer | НП: deterministic sampler не доказывает deterministic LLM | Д: dependency-aware поля; PK/FK multi-table contract НП | Д: Python/SQL/custom validators и LLM judges; последние — не доказательство корректности. [Repo](https://github.com/NVIDIA-NeMo/DataDesigner) |
| MOSTLY AI SDK | НП: `seed` в примерах — **условные входные строки**, не RNG seed | Д: multi-table, primary/foreign-key config | Д: conditioning, rebalance/imputation/fairness; строгие произвольные правила НП. [Domain API](https://mostly-ai.github.io/mostlyai/api_domain/), [SDK](https://github.com/mostly-ai/mostlyai) |
| mostlyai-mock | НП: temperature не означает воспроизводимые bytes | Д: PK/FK, self-reference в примерах | Д: prompts/rules; независимое соблюдение каждого правила НП. [Guide](https://mostly-ai.github.io/mostlyai-mock/) |
| Neosync | И; не квалифицирован в этом срезе | И: sync/anonymization workflow | И; требуется собственное сопровождение fork. [Repo](https://github.com/nucleuscloud/neosync) |
| json-schema-faker | Д: CLI `--seed` | НП: JSON refs не равны реляционным FK | Д: JSON Schema subset/генераторы; отдельная проверка бизнес-инвариантов — К. [README](https://github.com/json-schema-faker/json-schema-faker) |

Нельзя смешивать три разных значения «seed»: состояние RNG, набор строк для conditioning и стартовые записи subsetting. Нельзя также приравнять заявленное соблюдение правил LLM к детерминированной проверке. Для каждой библиотеки сохраняются ограничения версии, порядка вызовов, модели и окружения.

### Входы и форматы

SQL **вывод INSERT** не означает **импорт CREATE TABLE**; пользовательская JSON-конфигурация не означает стандарт JSON Schema; наличие pandas DataFrame не означает готовый bundle-reader с сохранённой семантикой null/decimal.

| Решение | SQL DDL на входе | JSON Schema на входе | CSV / Parquet |
| --- | --- | --- | --- |
| Faker | НП; К: собственный parser | НП; К: свой adapter | CSV/другие сериализаторы — К; pipeline Parquet НП. [Docs](https://faker.readthedocs.io/en/stable/) |
| Mimesis | НП | НП; Python SchemaBuilder — отдельный API | Python collections — Д; сериализация/Parquet — К. [SchemaBuilder](https://mimesis.name/latest/relational.html) |
| SDV | Enterprise DB connectors документированы; generic DDL file import НП | НП; SDV Metadata не равна JSON Schema | DataFrame workflow — Д; CSV/Parquet сериализация pandas — К. [Overview](https://docs.sdv.dev/sdv), [bundles](https://docs.sdv.dev/sdv/explore/sdv-bundles) |
| Datafaker | НП; Д: SQL INSERT export | НП; Java Schema не равна JSON Schema | Д: CSV/JSON/SQL/YAML/XML; Parquet НП. [Сайт](https://www.datafaker.net/) |
| Mockaroo | НП; Д: SQL INSERT output | НП; saved schema — формат Mockaroo | Д: CSV; Parquet НП в прочитанном API. [API](https://www.mockaroo.com/docs) |
| Tonic Fabricate | DB schema handling — Д; универсальный DDL file import НП | НП в прочитанных источниках | Д: basic exports; Parquet указан в тарифной матрице, редакцию проверять перед покупкой. [Pricing](https://www.tonic.ai/pricing) |
| Tonic Structural | DB metadata — Д; универсальный DDL file import НП | НП | Д: file connector CSV/Parquet с ограничениями типов/encoding/compression; отдельный Spark SDK. [File types](https://docs.tonic.ai/app/setting-up-your-database/file-connector/file-connector-file-content-types), [Spark](https://docs.tonic.ai/app/setting-up-your-database/spark-sdk/using-spark-to-run-de-identification-of-the-data) |
| Gretel | И/НП | И/НП | И; текущая работоспособность отдельно НП. [SDK](https://github.com/gretelai/gretel-python-client) |
| NeMo Data Designer | НП | Д: JSON Schema output field annotations; полный schema-to-relational importer НП | Д: local CSV/Parquet/JSON seed sources; CSV и Parquet storage/encoding документированы. [Columns](https://docs.nvidia.com/nemo/datadesigner/latest/concepts/columns), [Seed datasets v0.9.5](https://docs.nvidia.com/nemo/datadesigner/v0.9.5/concepts/seed-datasets) |
| MOSTLY AI SDK | DB connectors — Д; generic DDL import НП | НП | Д: CSV/Parquet input, CSV/Parquet/JSON dataset download. [Client API](https://mostly-ai.github.io/mostlyai/api_client/), [Domain API](https://mostly-ai.github.io/mostlyai/api_domain/) |
| mostlyai-mock | НП | НП; prompt/config не JSON Schema | Д: DataFrames; файл/Parquet через обвязку — К. [Guide](https://mostly-ai.github.io/mostlyai-mock/) |
| Neosync | И: DB connectors; DDL file import НП | НП | И: sync connections, не подтверждён generic CSV/Parquet pipeline. [Historical CLI](https://github.com/nucleuscloud/neosync/blob/main/docs/docs/cli/sync.md) |
| json-schema-faker | НП | Д, поддерживаемые keywords/расширения проверять по версии | Д: JSON; CSV/Parquet — К. [README](https://github.com/json-schema-faker/json-schema-faker) |

Эта таблица ограничена прочитанными источниками; НП не должно превращаться в маркетинговый красный крест. Если пилот выбирает между двумя инструментами, уточнять конкретный пробел по его версии и редакции до решения.

### API, CLI, MCP, AI и приватность

| Решение | Python / CLI / MCP / AI | Граница приватности |
| --- | --- | --- |
| Faker | Python Д; CLI Д; MCP НП; LLM не обязателен | Генерация provider values не требует исходной БД; проверки утечек/анонимности приложения не заменяет. [Docs](https://faker.readthedocs.io/en/stable/) |
| Mimesis | Python Д; CLI/MCP НП; LLM не обязателен | Аналогично, локальная генерация без обязательных source rows; callbacks пользователя имеют собственный риск. [Docs](https://mimesis.name/latest/quickstart.html) |
| SDV | Python Д; generation CLI/MCP НП; documentation MCP — **только поиск документации**, не generation endpoint | Обучение на исходных данных; on-prem документирован; DP — отдельный Enterprise bundle, не общая гарантия любой SDV модели. [Overview](https://docs.sdv.dev/sdv), [bundles](https://docs.sdv.dev/sdv/explore/sdv-bundles), [HMA](https://docs.sdv.dev/sdv/modeling/multi-table-synthesizers/hmasynthesizer.md) |
| Datafaker | JVM Д; Python/native CLI/MCP НП; LLM не обязателен | Локальные provider values; безопасность вставки/выгрузки остаётся у приложения. [Repo](https://github.com/datafaker-net/datafaker) |
| Mockaroo | REST/Node client Д; curl automation Д; Python через HTTP — К; MCP НП; AI field suggestions на сайте | Hosted-конфигурацию/загружаемые reference datasets видит сервис; Enterprise Docker отдельно. [Сайт](https://www.mockaroo.com/), [API](https://www.mockaroo.com/docs) |
| Tonic Fabricate | API/MCP Д; AI Data Agent Д; Python/native CLI в этом срезе НП | Приватность и обучение на prompts зависят от редакции/условий; pricing описывает использование prompts/feedback и Enterprise training opt-out. Это не source-free contract APA. [Тарифы](https://www.tonic.ai/pricing) |
| Tonic Structural | REST Д; SDK integrations Д; AI assistant Д; MCP НП для Structural отдельно | Маскирует/подмножает реальные данные; FK consistency не означает отсутствие re-identification risk. [Тарифы](https://www.tonic.ai/pricing), [consistency](https://docs.tonic.ai/app/generation/generators/generator-characteristics/consistency) |
| Gretel | И: Python/CLI/API; текущий MCP НП | Старые SDK/DP описания не дают действующих гарантий сервиса. [SDK](https://github.com/gretelai/gretel-python-client) |
| NeMo Data Designer | Python Д; local/remote MCP **consumer/tools** Д; это не автоматически MCP server для генерации; LLM integration Д | Seed datasets/provider context могут включать входные данные; политика конкретного endpoint обязательна. [Repo](https://github.com/NVIDIA-NeMo/DataDesigner), [deployment](https://docs.nvidia.com/nemo/datadesigner/latest/concepts/deployment-options) |
| MOSTLY AI SDK | Python Д; native CLI/generation MCP НП; ML/optional language models Д | Локальное обучение/DP config документированы; conditioned values/extra seed columns могут сохраняться: не source-free замена APA. [SDK](https://github.com/mostly-ai/mostlyai), [Client API](https://mostly-ai.github.io/mostlyai/api_client/) |
| mostlyai-mock | Python/MCP server Д; AI Д; general CLI НП | Prompts и existing_data могут идти выбранному LLM endpoint; сам open-source клиент не делает чужую модель локальной. [Guide](https://mostly-ai.github.io/mostlyai-mock/) |
| Neosync | И: CLI и service APIs; Python/MCP НП | Трансформация/синхронизация реальных данных; архивирование повышает стоимость самостоятельного сопровождения. [README](https://github.com/nucleuscloud/neosync/blob/main/README.md), [CLI](https://github.com/nucleuscloud/neosync/blob/main/docs/docs/cli/sync.md) |
| json-schema-faker | JS API/CLI Д; Python/MCP НП; faker/chance extensions Д | Schema defaults/examples способны содержать source literals; лицензия библиотеки не гарантирует безопасность переданных схем. [README](https://github.com/json-schema-faker/json-schema-faker) |

Это сравнение границ данных, а не заключение о сертификации конкурентов. Ни один результат исследования не доказывает статистическую анонимность APA. Его source-free генерация и отдельно gated transformation имеют разные контракты; transformation нельзя продавать как чисто синтетическую генерацию.

### Производительность: ранжирования нет

В этом задании не проведён ни один сопоставимый эксперимент APA vs конкурент. Результат для всех пар — **нет сопоставимого измерения**. Vendor-фразы «100x», «orders of magnitude», «millions in minutes» и множители платных планов не переводятся в относительный speedup APA. Официальные [SDV HMA](https://docs.sdv.dev/sdv/modeling/multi-table-synthesizers/hmasynthesizer.md) и [MOSTLY SDK](https://github.com/mostly-ai/mostlyai) сами привязывают производительность к структуре, моделям и ресурсам.

Исторические [APA performance evidence](https://github.com/wa-pis/agent-paranoid-android/blob/03f1929a36f67fbd02fb3e4f041724054d8040e6/docs/operations/performance.md) не переписываются и не становятся автоматически benchmark RC3. Если пилот упирается в latency/RSS, будущий отдельный эксперимент должен сравнить одинаковые поля/таблицы/инварианты, объём, формат, оборудование, версии, холодный/тёплый старт, time-to-validated-artifact, RSS, все попытки и диск. Стоимость fit/training и независимой проверки включать. Порог «демо до 3 минут» — продуктовый ориентир пользователя, не уже доказанный benchmark.

### Почему выбирать APA, если знакомы Faker, Python и SQL

**Разумный аргумент:** вместо сопровождения нескольких скриптов генерации, связывания таблиц, проверки денег/FK, сериализации и запуска через агента — один проверяемый DatasetSpec и повторяемый lifecycle с сохранёнными артефактами/диагностикой. Возможная выгода находится в завершении и повторном использовании конкретной задачи. Технические предпосылки есть в публичном [контракте](https://github.com/wa-pis/agent-paranoid-android/blob/03f1929a36f67fbd02fb3e4f041724054d8040e6/docs/reference/source-output-matrix.md); меньшая общая стоимость пока **гипотеза**.

**Когда не убеждать переходить:** несколько простых provider values в уже работающем fixture factory; небольшой SQL seed-script с понятными правилами; нужен Java-native provider (Datafaker), JSON-only schema fixtures (json-schema-faker), GUI без Python (Mockaroo), statistical fidelity/обучение модели (SDV/MOSTLY) или enterprise masking/subsetting (Tonic). Эти задачи могут лучше соответствовать уже используемому инструменту. Не предлагать заменить его ради абстрактной «унификации».

**Самый полезный пилотный эксперимент:** один и тот же вымышленный customers/orders/order_items либо accounts/transactions task выполнить существующим привычным способом и APA. Заранее зафиксировать входы, PK/FK, суммы, expected invalids, время до независимо валидного результата, подсказки, ручные исправления и повтор через 30 дней. Не задавать победителя заранее. Возможный критерий ценности APA: не меньше 80% участников самостоятельно решают задачу ≤15 минут и не меньше половины возвращаются к нему в течение 30 дней; это предложенный порог, не результаты и не статистическая оценка рынка.

### Предлагаемый roadmap 1.10.0: решение после пилотов

Приоритеты — P0 блокеры/безопасность, P1 подтверждённые пользовательские препятствия, P2 подтверждённый спрос на функции, P3 измеримый техдолг, P4 исследование. Таблица — предложения для решения владельца, **не разрешение на реализацию**. Оценки относительные: S — один ограниченный участок; M — несколько интерфейсов/доков; L — новый поддерживаемый runtime-контракт. Они не являются календарными обещаниями.

| Приоритет и предложение | Проблема / спрос / аудитория | Разработка / сопровождение | Безопасность и альтернатива | Измеримый критерий и условие включения |
| --- | --- | --- | --- | --- |
| P0: подтверждённые blockers/security stable | Только воспроизведённые дефекты, не заранее придуманный список; все роли | S–L по дефекту; обязательная regression | Сохранить read-only/PII/budgets/approval; альтернатива — NO-GO/документированное ограничение | Закрытые воспроизводимые P0, точный SHA и release gates; root определяет актуальный список |
| P1: исправления onboarding и EN/RU противоречий | Наблюдаемые провалы six-scenario audit; спрос пока owner-driven, не внешний | S–M / S; существующие команды | Docs-only где достаточно; альтернатива — один исправленный how-to | 6 воспроизводимых сценариев без необъяснённых manual fixes; первое демо ≤3мин и useful validated task ≤15мин в заданном окружении |
| P1: согласованный путь «схема → spec → данные → независимая проверка» | Для backend/QA/DE, если пилоты теряются в навигации | S–M / S–M | Использовать существующие входы/ограничения; альтернатива — task chooser/examples | ≥3/5 целевых пилотов завершают нужный сценарий без чтения src и ≤1 содержательной подсказки |
| P2: переносимые fictional recipes e-commerce/banking через существующий DatasetSpec | Кандидат на пользу backend/QA/ETL; внешнего спроса пока нет | S–M / M (примеры и повторная проверка) | Точные деньги/PK/FK, никакой production выгрузки; альтернатива — существующие examples | Включать после ≥2 независимых pilot requests/повторных использований; каждая recipe даёт независимую проверку и reproducible reset |
| P2: улучшить диагностику частых spec/import ошибок | Только конкретные сообщения, заблокировавшие пилоты; QA/agent users | S–M / M при public error contract | Никаких исходных значений/SQL/секретов в error; альтернатива — troubleshooting entry | Сократить число ручных исправлений на воспроизводимой ошибке; существующие CLI/Python/MCP contracts и focused regressions |
| P3: ускорить подтверждённый медленный task | Измеренный critical path, а не CC; DE/CI users | M / M; риск ресурсов | Те же budgets/checks и within-environment reproducibility; альтернатива — smaller workload/explicit supported mode | Сопоставимый before/after time-to-valid-artifact и RSS; заранее согласованный эффект, отсутствие регрессии инвариантов |
| P3: сократить дорогие дубли тестов/процесса | Измеренная повторная CI/support стоимость; сопровождающий | S–M / S–M | Сохранить security oracles и historical proof; альтернатива — freeze низкополезных PR | Меньше runner-minutes/повторного кода при том же проверяемом behavior/coverage contract; LOC/CC только вспомогательные |
| P4: один сопоставимый APA vs привычный скрипт эксперимент | Нет доказательства общего преимущества; владелец/пилоты | S–M / S при фиксации сценария | Только synthetic inputs и bounded budgets; альтернатива — качественная обратная связь | Протокол с ошибками/всеми попытками, без cherry-pick; реализовывать после стабилизации, не release gate |

Предлагаемый состав 1.10.0: P1 corrections и только подтверждённые небольшие P2 recipes/diagnostics; при отсутствии спроса — не раздувать minor ради списка функций. Любая новая функциональность получает отдельную проблему, контракт и приёмку. Состав и старт реализации требуют отдельного решения владельца. Технические доработки, нужные для исправления дефекта, остаются разрешёнными; механическая программа LOC/CC/числа F/E-функций прекращается.

Планировочный ориентир усилий: **35% пилоты/обратная связь, 25% полезная функциональность, 20% надёжность/безопасность, 10% измеренная производительность, 10% обоснованный рефакторинг**. Это бюджет внимания, не квоты, не release gate и не причина начинать ненужную работу. Если нет внешнего спроса, функциональный бюджет идёт на проверку гипотез и улучшение существующих workflows после решения владельца.

### Риски и решения владельца

1. **Востребованность не доказана.** Технический gate, AI-ревью и собственная автоматизация не заменяют внешних участников. Нужны разрешение на контакты, 3–5 целевых участников и критерий прекращения/сужения программы.
2. **Завышенные обещания.** Не заявлять уникальность MCP/relational/seed или превосходство по скорости. Сравнение должно быть по завершённой задаче; зафиксированные источники со временем устареют.
3. **Смешение классов продукта.** Source-free test fixtures, model-fitted statistical synthesis и masking — разные цели. Не добавлять fit/production access в APA для заполнения конкурентной таблицы.
4. **Стоимость сопровождения.** Большой каталог интеграций увеличит policy/testing burden. Не брать Web UI/REST/distributed/plugins без отдельного спроса, владельца сопровождения и решения об изменении scope.
5. **Актуальность поставщиков.** Архивированные Gretel/Neosync требуют отдельной оценки fork/support; это не повод считать текущий NVIDIA Data Designer архивированным.
6. **Лицензии/тарифы.** Это прочитанные тексты/публичные планы, не юридическое заключение и не проверка платного доступа. При закупке/встраивании нужна проверка выбранной версии и условий.
7. **Решения владельца:** отдельно разрешить stable publication после GO; определить merge/close спорных PR; разрешить контакты пилотам; принять критерий продукта и содержание/старт 1.10.0. Новых public tags/releases/packages/images этот анализ не создаёт.

### Проверки и пробелы исследования

- Прочитаны официальные docs/repos минимум девяти запрошенных экосистем; добавлены текущие NeMo Data Designer, mostlyai-mock и json-schema-faker как непосредственно релевантные alternatives.
- Свежий GitHub API для 11 repos сохранён отдельно; это подтверждает состояние `archived` на время среза. SaaS availability/support/invoice не проверялись.
- Просмотр без логина не раскрыл смысл Mockaroo Scenarios/Functions; seed, JSON Schema и некоторые входы оставлены НП. Не подменять отсутствие прочитанной страницы выводом об отсутствии функции.
- `docs.gretel.ai`, некоторые угаданные deep-links SDV/Mimesis и `mostly.ai/pricing` не открылись через инструмент. Использованы доступные официальные страницы; невыясненные тарифы/интерфейсы оставлены НП.
- Runtime конкурентов, reproducibility experiments, security certification, comparative performance, market size, реальные пилоты и готовность пользователей платить здесь не проверялись.

Этот отчёт не меняет исторические evidence/thresholds, runtime, зависимости, release policy или безопасность APA.


## Процесс APA: сохранить gates, сократить ненужные изменения и повторную отчётность

Срез 2027-01-02. Независимый ограниченный stage-10 audit для проекта с одним
сопровождающим и AI-агентами. Workflows, triggers, permissions, retry policy,
тесты и release policy **не изменены**. Прочитаны процессная секция PR inventory,
`docs/release.md`, `scripts/check_release.sh` и девять применимых workflow.
Release script и девять workflow побайтово совпадают между принятым RC3
`2059d8a58045b148a0f4d2fc82295ffc83e44974` и свежим main
`03f1929a36f67fbd02fb3e4f041724054d8040e6`. Одиннадцатый вход, `docs/release.md`,
обновил фактический статус RC3 после публикации; diff не меняет правила gates.

### Измеренная стоимость, без повторных запусков

Свежие ограниченные GitHub REST API ответы: run metadata и все latest-attempt
jobs пяти существующих workflow, без загрузки больших logs. Полные timestamps,
steps, identities, durations и source hashes — [измерения процесса](evidence/product-stabilization-2027-process-evidence.json).

| Workflow RC3 | Run | Started UTC 2027-01-01 | Последний job completed UTC | Интервал | Сумма job time |
| --- | --- | --- | --- | ---: | ---: |
| Ubuntu no-publish preflight | [53163965930](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163965930) | 16:11:37 | 16:22:26 | 10:49 | 10:28 |
| Release | [53179763981](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179763981) | 18:21:15 | 18:31:49 | 10:34 | 10:26 |
| Containers | [53179764052](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179764052) | 18:21:15 | 18:40:37 | 19:22 | 28:36 |
| Publish PyPI | [53181071151](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53181071151) | 18:31:48 | 18:33:35 | 1:47 | 1:20 |
| Full public verifier | [53184695911](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53184695911) | 19:01:50 | 19:03:09 | 1:19 | 5:48 |

Все пять — success, attempt 1, source `2059d8a5…`. Run-интервал определён как
`run_started_at → max(job.completed_at)`; отдельно сохранён `updated_at`, который
в четырёх случаях отличается от последнего job на секунду. Это не billing API.
Сумма job intervals — **56:38**, с перекрывающимися параллельными jobs; не wall
time и не стоимость в деньгах. От tag publication старта до завершения всех
из этих publisher jobs прошло 19:22; нельзя складывать параллельные Release и
Containers как последовательное ожидание. Промежуток от начала preflight до
конца full verifier включает отдельные решения/подготовку docs, а не только CI.

Три выполнения полного release script видны отдельно: Ubuntu preflight 577 с,
Release 558 с, Containers tag gate 766 с — вместе **31:41 step time**. Это
кандидат для будущего согласованного общего publisher gate, а не разрешение
пропустить один из существующих gates сейчас. Container gate job занял 804 с
из timeout 900 с; одно наблюдение не доказывает флак или необходимость повысить
timeout. Сам wheel/sdist build занял 1–2 с, поэтому оптимизация сборки не адресует
основной измеренный расход этих трёх jobs.

Отдельный [PR queue audit](#pr-triage) на 24 открытых
heads насчитал 1356 distinct check contexts / 2218.8 job-min (36.98 job-hour).
Это его дедуплицированный срез существующих contexts, **не** полная история CI,
billing или сумма повторных attempts. Не выдавать его за потенциальную экономию
после изменений без baseline/after measurement. #866 включает десять extraction
PR ради 31 production line net reduction при +3333 test lines; у этой программы
11 отдельных PR/интеграционных checkpoints, но нет подтверждённой текущей
пользовательской задачи, требующей их все слить.

### Карта gates: какой риск действительно проверяется

Ниже — семейства обязательных проверок, а не объявление, что каждый повтор
уникален. PR head, synthetic merge, final main, installed distributions и
публичные assets имеют разные identities и разные доказательства.

| Gate / observable | Риск и граница доказательства | Где повторяется / допустимый reuse сейчас |
| --- | --- | --- |
| Ruff, mypy, compile | Синтаксис, типовые/статические ошибки; не correctness или privacy proof | PR/main Python matrix, local release script, Ubuntu, оба tag gates. Reuse уже достаточного результата только для того же SHA/env/scope; не заменять matrix одним Python |
| Full pytest + ≥85% coverage | Поведенческие регрессии, property/contract cases, незатронутые пути | PR/main 3.11–3.15, local exact-source, Ubuntu и tag gates. Версии/OS — отдельные риски; повтор того же неизменного qualification ради нового narrative не нужен |
| Direct safety/API/SQL checks перед suite | Обход transport guards через прямой API, allowlist/read-only/privacy/resource boundaries | Явный pre-step release script плюс случаи внутри общего suite. Не удалять как «дубликат покрытия» без доказательства независимой security role и согласованной policy |
| License / dependency compatibility / frozen lock / pip-audit | Непроверенные лицензии, range reopening, graph/hash drift, известные advisories | PR/main matrices, doc env, release script; advisory database меняется во времени. Старый результат не бессрочная security clearance |
| Operational budgets + schema freshness + seeded smoke | Allocation/work limits, stale DatasetSpec/business schema, broken first workflow/manifest safety flags | Local/Ubuntu/tag script; часть отдельно покрыта tests. Новый SHA/metadata/artifacts не наследуют RC результаты автоматически |
| Python/extras/minimum deps / PostgreSQL/Trino integration | Installed extras/SDK/interpreter compatibility, SQL adapter service integration | CI matrix и installed artifact acceptance. Source pytest не заменяет проверку установленного wheel, а macOS не доказывает Ubuntu или ARM/AMD parity |
| Strict MkDocs/OpenSpec + docs contracts | Битые ссылки/навигация, противоречивые pins, несогласованные public contracts/baselines | Local acceptance; docs workflow builds, targeted tests и собственная публикация. Docs-only classifier уже сокращает heavy CI штатно; не объявлять skips runtime acceptance |
| CodeQL, Gitleaks, dependency review, Scorecard | Статический security анализ, секреты в истории, supply-chain/repository posture | Security PR/main/scheduled + Scorecard. Не эквивалентны unit suite; статус observable не доказывает недоступные private PyPI/admin controls |
| Independent exact-SHA diff/source/policy review | Неправильная composition, недопустимые stable hunks, неверные claims/authority | Feature/release head и final-main binding. AI review честно называется AI; оно не закрывает human audit или dataset/preservation approval |
| Ubuntu no-publish build + epoch + retained hashes | macOS/Linux artifact differences, missing payload, build/source mismatch | Рождает wheel/sdist до irreversible publication. Старые RC hashes не квалифицируют stable bytes. Retained actual artifacts можно инспектировать повторно без повторной сборки того же exact SHA |
| Clean install/upgrade 1.8.2/CLI/Python/MCP/reproducibility | Packaged resources/entrypoints, SDK stdio, upgrade и supported profiles | Source tests, built wheel и later public wheel — разные поверхности; нельзя выдать SDK stub за реальный client или автоматический rehearsal за человека |
| Signed annotated manifest + accepted-source control + tag/version checks | Непринятый SHA/tree/tag, открытые blockers, неверные artifact hashes или owner authority | Проверяют Release/Containers/PyPI независимо перед effect. Обязательные 18 finding dispositions и scoped HTTPS proofs сохранить; одно общее narrative может ссылаться на них без переписывания |
| Tag rebuild/hash equality + SBOM + source-bound attestations | Подмена байтов после preflight, неверный signer/workflow/source, неизвестный состав | Tag Release строит и сравнивает bytes, PyPI повторно скачивает проверенные GitHub distributions. Это transport/provenance граница, не лишний pytest |
| Container build/health/workload + Trivy + multiarch + Cosign/provenance | OS/runtime CVEs, wrong target/architecture, failed hardened workload, registry/source substitution | Три target × AMD64/ARM64 до публикации; затем public indices/signatures/AMD64 runtime. Public ARM64 execution этим не заявляется. Python wheels не покрывают OS images |
| Public PyPI/GitHub/image verifier + versioned docs retention | Получены ли действительно опубликованные bytes; правильные EN/RU/export/native-mike identities и stable aliases | Artifacts checkpoint до docs, full после отдельной doc revision. Два scope не тождественны; прежний receipt нельзя молча назвать новым full run |

Источники карты: [release policy](https://github.com/wa-pis/agent-paranoid-android/blob/03f1929a36f67fbd02fb3e4f041724054d8040e6/docs/release.md),
[release script](https://github.com/wa-pis/agent-paranoid-android/blob/2059d8a58045b148a0f4d2fc82295ffc83e44974/scripts/check_release.sh),
[workflows](https://github.com/wa-pis/agent-paranoid-android/tree/2059d8a58045b148a0f4d2fc82295ffc83e44974/.github/workflows).
Ничего в карте не выдаёт нового права на production data, unrestricted SQL,
transformation activation, local preservation consent или stable publication.

### Упрощённый повседневный цикл — можно применять сейчас

1. **Одна подтверждённая задача → один тематический PR.** До кода записать
   пользовательскую проблему/дефект, scope, acceptance и owner решения. Не
   заводить PR только ради LOC/CC/extraction thresholds; при отсутствии проблемы
   остановить очередь и сохранить historical measurements. Не смешивать
   frozen stable promotion, onboarding docs и будущую functionality.
2. **Один scope ledger + machine receipts.** На задачу одна компактная запись
   current status/remaining blocker/next step; evidence содержит exact source,
   tree, workflow/attempt, environment/lock, artifact hashes и result. Release
   status/manifest сохраняют собственный обязательный формат, но не нужен новый
   длинный report для каждого helper или каждой успешной повторной проверки.
3. **Сначала минимальные проверки, затем один frozen qualification.** Во время
   реализации — relevant tests; перед review заморозить SHA, запустить
   предусмотренные полные gates один раз. Не менять source для вставки его же
   финального SHA и не запускать всё снова ради такой вставки. Failed attempts
   сохранить, причину установить; `rerun until green` не стратегия.
4. **Reuse по ключу, а не по цвету badge.** Проверять применимость receipt к
   `(SHA/tree, artifact digests, lock/env, tool/policy version, surface, scope)`.
   Наличие уже достаточного immutable результата этого же шага прекращает
   повторную дорогую работу. Head не подменяет final main, source не подменяет
   distribution, RC3 не подменяет stable, doc SHA не подменяет package SHA.
5. **Независимый reviewer до merge.** Он проверяет финальный diff и адресные
   риска/доказательства, а не переписывает весь путь автора. После merge
   подтвердить identity и штатный current-main CI. Публикация остаётся отдельным
   owner decision после всех применимых gates; никаких blanket approvals.
6. **После результата — остановка.** Когда acceptance выполнен, не выбирать
   следующую extraction автоматически. Новые задачи берутся из P0 defects/P1
   подтверждённого friction/согласованного roadmap. CI, Dependabot, security,
   independent monitoring и release checks остаются включёнными.

На release удобно вести пять коротких состояний одного ledger:
`selected RC → prepared exact stable head → reviewed final main → published
verified artifacts → verified documentation checkpoint`. Состояния не сливают
разные identities и не означают, что последующие стадии уже разрешены.

### Отдельные решения по policy / workflow, не реализованные этим аудитом

| Предложение | Подтверждённая причина | Что требуется до изменения |
| --- | --- | --- |
| Общий trusted tag qualification для Python и container publishers | Два tag release-script steps 558+766 с; Ubuntu ещё 577 с | Явный design/review: один exact-tag source-bound immutable success receipt, проверяемый каждым publisher; сохранить accepted SHA/signature/artifact checks и независимые permissions. Не просто удалить container gate или заменить его latest-green badge |
| Исключить повторные Python/registry tests full verifier при уже принятом artifacts receipt, оставив fresh identity/doc checks | Artifacts и full — разные checkpoints; immutable package bytes обычно те же | Изменить и проверить explicit verifier contract: SHA/digests/signer/run identity, time/scope applicability, fail-closed invalidation, new docs SHA. До решения full остаётся существующими 13 jobs |
| Уменьшить одинаковую статическую работу внутри Python matrix | Ruff/mypy/license/advisory commands выполняются на нескольких versions | Сначала измерить per-step unique coverage и runner cost; successor policy/tests/CI review. Поддерживаемые Python/extras/minimum/service checks не выкидывать и supply-chain scan не отключать |
| Заменить полные legacy differential copies компактными independent expected cases | PR audit: в #866 девять новых test-модулей на3425строк, из них551строка полных old functions/expressions; остальное harness/fixtures/checks | Mapping unique safety/behavior cases, independent review, сохранить original oracle/hash/qualification evidence. Это отдельная future development задача; никаких test-scenario changes в frozen stable |
| Иная schema acceptance manifest / число повторных reports/gates | Исторические finding IDs и четыре named gate keys обязательны текущей schema | Только явное решение/документированный successor contract с миграцией и executable tests; этот audit ничего не объявляет необязательным |
| Удаление накопленных worktrees / новый retention lifecycle | PR audit нашёл 174 worktrees и высокий lifecycle overhead | Определить owner/активность, durable refs/evidence; согласовать удаление. Чужие/неопубликованные checkout не reset/stash/delete автоматически |

Не оценивать предполагаемую экономию деньгами без GitHub billing/runner data.
Сначала снижать число ненужных изменений и повторных narrations; уже затем
обсуждать workflow-оптимизацию на измеренных step durations. Само наличие
нескольких gates не доказывает избыточность их границ доверия.
