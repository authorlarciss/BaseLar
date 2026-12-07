# BaseLar

Инвариантный шаблон греческих проектов экосистемы LAR.

## Назначение

BaseLar — пустой модульный каркас:

- греческая структура модулей (alpha, beta, gamma, delta, epsilon, zeta, iota, sigma, mu, psi);
- композиционный корень (psi) и метаданные (mu);
- конфигурация Python-проекта (pyproject, pre-commit, Makefile);
- базовый CI;
- документация по архитектуре и версионированию в `lambda/`.

BaseLar **не содержит бизнес-логики** — только структуру, контракты и
конфиги. Исключение — примеры инфраструктурных паттернов:
`PipelineWorkflow` в `beta/_internal/`, `BetaResolver`, `SigmaResolver`,
`LoggingSetup`. Их назначение — показать паттерн, а не реализовать
конкретную логику; в проекте они заменяются.

## Требования

- Python 3.13 (или 3.14 после готовности экосистемы)
- [uv](https://github.com/astral-sh/uv) — настоятельно рекомендуется
- git, make

## Быстрый старт

```bash
# Установить зависимости (uv — рекомендуется)
make install

# Или, если uv не установлен
make install-pip

# Проверить
make test
make run
```

## Форк за десять минут

1. Форк одной командой: `make fork TARGET=my_pkg` (или
   `scripts/fork.sh --to my_pkg`). Она прогоняет шаги в фиксированном
   порядке — `strip_template` → `prune_examples` → `rename_package` —
   затем `ruff format`/`--fix` и `sync_contracts`, и печатает чек-лист.
   Посмотреть без изменений: `make fork TARGET=my_pkg FORK_ARGS=--dry-run`.
   `--check` в конце прогоняет `make check`: первый раз он, скорее всего,
   красный — `prune_examples` намеренно оставляет ручные правки
   (реэкспорты в фасадах, `psi/bootstrap`, `psi/__init__`, `main`).
2. `pyproject.toml`: `name`, `description`, `[project.urls]`, при
   необходимости `license`; `nu/mu/public/__init__.py` — версия и
   `CONTRACT_VERSION`.
3. `CHANGELOG.md` — с чистого листа, первая запись `## [0.1.0]`;
   `lambda/PLAN.md` и `lambda/DELIVERY.md` — под свой продукт.
4. Проверить упаковку: `uv build --wheel` — колесо должно содержать
   `py.typed`, `License-Expression: MIT` и `license-files` (это же делает
   CI на теге, без публикации).
5. Проверить, что ритуалы живы: `scripts/agent.sh status`, `make gate`,
   `make state`.

### Публикация: образец в CI

Сам BaseLar в PyPI не публикуется — его клонируют, а не ставят
зависимостью. Но в `.github/workflows/ci.yml` лежит job `publish` —
**готовый алгоритм** для продукта из шаблона:

- публикация только из тега, только по OIDC (`id-token: write`,
  environment `release`), токенов в секретах нет;
- «уже опубликовано» проверяется по **simple-индексу** (JSON-эндпоинт
  PyPI отстаёт, а pip ставит с simple);
- `File already exists` при живом файле — успех: пересозданный тег не
  роняет CI;
- `dist/*` берётся из артефакта job'а `dist`, а не собирается заново.

По умолчанию job **выключен**: `if: vars.PUBLISH_ENABLED == 'true'`.
Чтобы включить в форке: Settings → Secrets and variables → Actions →
Variables → `PUBLISH_ENABLED=true`, и настроить Trusted Publisher на PyPI
(репозиторий + `ci.yml` + environment `release`).

## Использование шаблона

1. На GitHub — «Use this template» → «Create a new repository».
2. Клонировать локально:
   ```bash
   cd ~/projects/Greek/<category>
   git clone git@github.com:<user>/<ProjectName>.git
   cd <ProjectName>
   ```
3. Настроить окружение:
   ```bash
   make install
   ```
4. Создать ветку `omicron` для разработки до первого релиза:
   ```bash
   git checkout -b omicron
   git push -u origin omicron
   ```
 5. Снять template-обвязку и примеры:
    ```bash
    make strip-template
    make prune-examples     # удалит примеры паттернов; дальше — чек-лист в выводе
    ```
 6. Обновить идентичность:
    - `nu/mu/public/__init__.py`: `__version__ = "0.0.0"`
    - `pyproject.toml`: `name`, `description`
    - `README.md`
    - `CHANGELOG.md`
    - `lambda/PLAN.md`
6. Первая ADR: `lambda/adr/0001-...md`
7. Первый коммит в `omicron`:
   ```bash
   git add .
   git commit -m "chore: initialize <ProjectName> from BaseLar template"
   git push
   ```

## Структура

- `nu/` — код (аналог `src/`).
  - `alpha/` — фундаментальные типы (алфавит).
  - `beta/` — бизнес-логика (процессоры, workflow).
  - `gamma/` — представление (UI, CLI).
  - `delta/` — адаптеры.
  - `epsilon/` — независимые сервисы.
  - `zeta/` — эксперименты и легаси.
  - `iota/` — утилиты.
  - `sigma/` — логирование.
  - `mu/` — метаданные (версия).
  - `psi/` — композиционный корень (contracts, bootstrap, Application).
  - Каждый модуль: `public/` (API) + `_internal/` (реализация).
- `tau/` — тесты: `tau/<module>/` по модулям, плюс общие каталоги
  `contract/`, `e2e/`, `template/`, `eta/`, `support/` (ADR-0008).
- `eta/` — инструменты разработки, в дистрибутив не входят:
  `sync_contracts.py` (генерация белых списков import-linter, ADR-0007),
  `strip_template.py` (снос template-обвязки при форке).
- `lambda/` — документация (ADR, архитектура, версионирование).
- `omega/` — сборка и релиз: `docker/`, операционные скрипты
  (`omega/scripts/` — запуск, миграции, деплой). Не путать с `eta/`:
  там инструменты разработки, здесь — артефакты выката.

Полное описание — в `lambda/ARCHITECTURE.md`.

## Версионирование

Модель ветвления и правила релизов — в `lambda/VERSIONING.md`.

## Асинхронность и логирование

Все интерфейсы — async (`asyncio.run` в `main.py`). Логирование
централизовано через `sigma`: `get_logger(__name__)` в каждом модуле,
настройка в `psi/bootstrap` первой. Контекст (`request_id`, `user_id`)
— через `ContextVar`, автоматически добавляется в записи.

Подробности — в `lambda/CONTRIBUTING.md`.

## Документация

- `lambda/ARCHITECTURE.md` — архитектура
- `lambda/VERSIONING.md` — Hellenic Git Flow
- `lambda/PLAN.md` — план проекта (заполняется в конкретном проекте)
- `lambda/CONTRIBUTING.md` — правила разработки
- `lambda/adr/` — Architecture Decision Records
- `CHANGELOG.md` — история версий (Keep a Changelog 1.1.0). При
  клонировании шаблона — заменить с чистого листа, первую запись
  начать с `## [0.1.0]`.

## Окружение

**Рекомендуется uv:**

```bash
make install
```

**Fallback через venv+pip:**

```bash
make install-pip
```

**PyCharm / Zed:** открыть корень проекта как папку, указать `.venv/bin/python` как интерпретатор.

## Лицензия

MIT — см. `LICENSE`. Шаблон публичный: форк может менять лицензию под свои
нужды, но уведомление об авторских правах и текст разрешения должны
сохраниться, а в README форка принято указывать, что проект сделан на
BaseLar.

Метаданные пакета (`license`, `classifiers`, `[project.urls]`) и `py.typed`
в колесе уже настроены: шаблон устанавливается как типизированный пакет.
