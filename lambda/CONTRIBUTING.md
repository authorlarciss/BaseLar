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
