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

    # nu/beta/scene.py
    from nu.beta.node import Node

**Из другого модуля** — через `psi.contracts`:

    # nu/delta/svg_renderer.py
    from nu.psi.contracts.alpha import Point
    from nu.psi.contracts.beta import Node

**Проверка перед коммитом:**

    make lint-imports

Если правило нарушено — `import-linter` покажет, какой модуль и что
импортирует. Это реальное нарушение архитектуры, а не ложная тревога.

**Когда добавляешь публичное имя в модуль:**

1. Объяви его в `nu/<module>/contract.py`.
2. Реэкспортируй через `nu/psi/contracts/<module>.py`.
3. Используй из других модулей через `nu.psi.contracts.<module>`.

**Исключение для `psi`:** композиционный корень может импортировать
модули напрямую (для сборки в `bootstrap`), но не имеет права трогать
их `_internal/`.

## Окружение

### Рекомендуется uv

```bash
make install       # uv venv + uv pip install
```

`uv` в 10-100 раз быстрее `pip`. Для новых проектов — настоятельно рекомендуется.

### Fallback: venv + pip

```bash
make install-pip   # python -m venv + pip install
```

Если `uv` не установлен — этот вариант работает так же.

### PyCharm / Zed

Открыть корень проекта как папку, указать `.venv/bin/python` как интерпретатор.

## Python 3.13

Проект пинит Python 3.13. Причины:

- Экосистема библиотек (PyCharm, C-расширения, LSP-плагины) готова к 3.13.
- 3.14 вышла, но не все зависимости её поддерживают.
- `ruff` / `black` target — `py313`.

`requires-python = ">=3.13,<3.15"` — диапазон. Обновление до 3.14 — когда экосистема догонит.
