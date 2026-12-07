#!/usr/bin/env python3
"""Чистка ссылок на примеры после `prune_examples`.

Удалить файлы мало: фасады `*/public/__init__.py`, `psi/contracts/*`,
`psi/bootstrap` и `main` продолжают ссылаться на снятые модули, и форк
получает красный `make check`. Здесь эти ссылки убираются механически;
архитектурные решения (что вместо примера) остаются человеку.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

#: Имена примеров, исчезающих вместе с файлами.
REMOVED_NAMES: Final[frozenset[str]] = frozenset(
    {
        "Application",
        "BetaResolver",
        "IApplication",
        "IEvent",
        "IEventBus",
        "IProcessor",
        "IWorkflow",
        "build_application",
    }
)

#: import-пути модулей-примеров.
REMOVED_MODULES: Final[frozenset[str]] = frozenset(
    {
        "nu.alpha.public.events",
        "nu.beta._internal.workflow",
        "nu.beta.public.interfaces",
        "nu.beta.public.resolver",
        "nu.psi.application",
        "nu.psi.interfaces",
    }
)

BOOTSTRAP_STUB: Final[str] = (
    '"""Сборка контекста проекта.\n\nПример `Application` удалён при форке: здесь своя сборка.\n"""\n\nfrom nu.psi.context import Context\n\n\ndef build_context() -> Context:\n    """Создать контекст и зарегистрировать модули проекта."""\n    return Context()\n\n\n__all__ = ["build_context"]\n'
)

MAIN_STUB: Final[str] = (
    '"""Точка входа проекта."""\n\nfrom nu.psi.bootstrap import build_context\n\n\ndef main() -> None:\n    """Запуск проекта: создаём контекст (дальше — своя логика)."""\n    build_context()\n\n\nif __name__ == "__main__":\n    main()\n'
)


def _rewrite(path: Path) -> bool:
    """Убрать импорты и `__all__` удалённых примеров. True — файл изменён."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    kept: list[str] = []
    changed = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("from ", "import ")):
            parts = stripped.split()
            module = parts[1].rstrip(".") if stripped.startswith("from ") else ""
            tail = stripped.split(" import ", 1)[-1]
            imported = {part.split(" as ")[0].strip() for part in tail.split(",")}
            if module in REMOVED_MODULES or (imported & REMOVED_NAMES):
                changed = True
                continue
        if stripped.startswith("__all__") and "[" in stripped:
            raw = stripped.split("[", 1)[1].rstrip("]")
            names = [part.strip().strip('"').strip("'") for part in raw.split(",") if part.strip()]
            remaining = [name for name in names if name not in REMOVED_NAMES]
            if len(remaining) != len(names):
                changed = True
                if not remaining:
                    kept.append("__all__: list[str] = []\n")
                else:
                    body = ", ".join(f'"{name}"' for name in remaining)
                    kept.append(f"__all__ = [{body}]\n")
                continue
        kept.append(line)
    if changed:
        path.write_text("".join(kept), encoding="utf-8")
    return changed


def clean_tests(root: Path, *, dry_run: bool = False) -> list[str]:
    """Удалить тесты, которые проверяют только примеры.

    Файл тестов, который импортирует снятые имена (`Application`,
    `build_application`), проверяет поведение примера, а не проекта: в форке
    его нужно убрать, иначе `make check` красный по чужой причине.
    """
    removed: list[str] = []
    tests = root / "tau"
    if not tests.is_dir():
        return removed
    for path in sorted(tests.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        if not text:
            continue
        hit = any(module in text for module in REMOVED_MODULES) or any(
            f"import {name}" in text or f"import {name} as" in text for name in REMOVED_NAMES
        )
        if not hit:
            continue
        if not dry_run:
            path.unlink()
        removed.append(str(path.relative_to(root)))
    return removed


def clean_reexports(root: Path, *, dry_run: bool = False) -> list[str]:
    """Почистить фасады и сборку. Вернуть список изменённых файлов."""
    changed: list[str] = []
    for path in sorted((root / "nu").rglob("*.py")):
        if not path.is_file():
            continue
        if dry_run:
            original = path.read_text(encoding="utf-8")
            _rewrite(path)
            touched = path.read_text(encoding="utf-8") != original
            path.write_text(original, encoding="utf-8")
            if touched:
                changed.append(str(path.relative_to(root)))
        elif _rewrite(path):
            changed.append(str(path.relative_to(root)))
    bootstrap = root / "nu" / "psi" / "bootstrap" / "__init__.py"
    if bootstrap.is_file() and "build_application" in bootstrap.read_text(encoding="utf-8"):
        if not dry_run:
            bootstrap.write_text(BOOTSTRAP_STUB, encoding="utf-8")
        changed.append(str(bootstrap.relative_to(root)))
    entry = root / "nu" / "main.py"
    if entry.is_file() and "build_application" in entry.read_text(encoding="utf-8"):
        if not dry_run:
            entry.write_text(MAIN_STUB, encoding="utf-8")
        changed.append(str(entry.relative_to(root)))
    return changed
