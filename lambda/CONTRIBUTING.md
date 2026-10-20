# Правила разработки

## Ветки

См. `VERSIONING.md`.

## Коммиты

Conventional Commits:

- `feat:` — новая функциональность
- `fix:` — исправление
- `refactor:` — рефакторинг
- `docs:` — документация
- `test:` — тесты
- `chore:` — рутина

## Перед коммитом

Запусти:
```bash
make format
make lint
make lint-imports
make test
```

Pre-commit hooks сделают часть этого автоматически.

## Работа с контрактами

**Правило:** между модулями — только через `psi.contracts`.

**Внутри модуля** — прямые импорты:

    # nu/beta/_internal/compiler.py
    from nu.beta.public.interfaces import ICompiler

**Из другого модуля** — через `psi.contracts`:

    # nu/delta/_internal/svg_renderer.py
    from nu.psi.contracts.alpha import Point
    from nu.psi.contracts.beta import ICompiler

**Проверка перед коммитом:**

    make lint-imports

Если правило нарушено — `import-linter` покажет, какой модуль и что
импортирует. Это реальное нарушение архитектуры, а не ложная тревога.

**Когда добавляешь публичное имя в модуль:**

1. Помести реализацию в `nu/<module>/_internal/`.
2. Объяви публичный интерфейс/тип в `nu/<module>/public/`.
3. Реэкспортируй через `nu/<module>/public/__init__.py` (explicit re-export).
4. Реэкспортируй через `nu/psi/contracts/<module>.py`.
5. Используй из других модулей через `nu.psi.contracts.<module>`.

**Исключение для `psi`:** композиционный корень может импортировать
модули напрямую (для сборки в `bootstrap`), но не имеет права трогать
их `_internal/`.

## Explicit re-export

Паттерн для `public/__init__.py` и `psi/contracts/<module>.py`:

    from nu.beta.public.interfaces import ICompiler as ICompiler
    from nu.beta.public.interfaces import IExecutor as IExecutor

    __all__ = ["ICompiler", "IExecutor"]

**Почему `as`:**

- Без `as` — ruff считает импорт неиспользуемым (`F401`), если имени
  нет в `__all__`, или mypy не понимает, что реэкспорт намеренный.
- `TypeAlias` — ruff требует PEP 695 (`UP040`).
- `type X = Y` — создаёт `TypeAliasType`, невызываемый объект.
  Для классов и функций не подходит.

`from X import Y as Y` — единственный паттерн, который работает
с ruff, mypy, pyright и не ломает вызовы.

## Resolver pattern

Каждый модуль может предоставить **публичный резолвер** — фабрику
для создания своих исполнителей. Резолвер используется в `psi.bootstrap`,
чтобы не импортировать `_internal/` напрямую.

**Factory (публичный, в `public/resolver.py`):**

    class BetaResolver:
        def __init__(self, config: BetaConfig | None = None) -> None:
            self._config = config or BetaConfig()

        def make_compiler(self) -> ICompiler:
            from nu.beta._internal.compiler import Compiler
            return Compiler(max_instructions=self._config.max_instructions)

**Normalizer (приватный, в `_internal/normalizers.py`):**

Приводит partial-параметры от других модулей к полным:

    def normalize_run_request(partial: RunRequest) -> FullRunRequest:
        return FullRunRequest(
            program=partial.program,
            step_limit=partial.step_limit if partial.step_limit is not None
                       else DEFAULT_STEP_LIMIT,
        )

**Правило:** `psi.bootstrap` **никогда** не импортирует из `_internal/`
напрямую. Только через `public/resolver.py`. Межмодульные вызовы
передают partial-параметры — модуль сам нормализует.

## Zeta — правила использования

Zeta — модуль для экспериментов и легаси. Не путать с обычными модулями.

### `zeta/public/` — легаси

- **Можно** ссылаться из других модулей через `psi.contracts.zeta`
  для отладки (сравнить новый алгоритм со старым).
- **Нестабильный API.** Может измениться или исчезнуть без
  предупреждения.
- **Временное пристанище.** При рефакторинге — переносите в `beta`,
  `delta` или `epsilon`, либо удаляйте.

### `zeta/_internal/` — эксперименты

- **Никогда** не импортируется другими модулями (включая psi).
- Прототипы, spike, код «в разработке».
- Может сломаться в любой момент.

### Правило

`psi/contracts/zeta.py` реэкспортирует **только** из `zeta.public`.
Никогда из `_internal`. Это проверяется на code review.

## Тестирование frozen dataclass

Если нужно проверить, что frozen dataclass бросает `FrozenInstanceError`:

**Правильно:**

    def test_frozen():
        a = Action()
        with pytest.raises(FrozenInstanceError):
            a.write = Symbol("1")  # noinspection PyDataclass

**Неправильно:**

    def test_frozen():
        a = Action()
        with pytest.raises(FrozenInstanceError):
            setattr(a, "write", Symbol("1"))  # ruff B010 — избыточно

`setattr` эквивалентно прямому присваиванию, но ruff справедливо
требует прямое присваивание. `# noinspection PyDataclass` нужен, чтобы
PyCharm не ругался на присваивание в frozen dataclass.

## Окружение

### Рекомендуется uv

```bash
make install       # uv venv + uv pip install
```

`uv` в 10-100 раз быстрее `pip`. Для новых проектов — настоятельно
рекомендуется.

### Fallback: venv + pip

```bash
make install-pip   # python -m venv + pip install
```

Если `uv` не установлен — этот вариант работает так же.

### PyCharm / Zed

Открыть корень проекта как папку, указать `.venv/bin/python` как
интерпретатор.

## Python 3.13

Проект пинит Python 3.13. Причины:

- Экосистема библиотек (PyCharm, C-расширения, LSP-плагины) готова к 3.13.
- 3.14 вышла, но не все зависимости её поддерживают.
- `ruff` / `black` target — `py313`.

`requires-python = ">=3.13,<3.15"` — диапазон. Обновление до 3.14 —
когда экосистема догонит.
