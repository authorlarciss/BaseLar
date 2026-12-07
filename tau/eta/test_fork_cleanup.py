"""Чистка ссылок на примеры после prune-examples (eta/fork_cleanup.py)."""

from __future__ import annotations

from pathlib import Path

from eta.fork_cleanup import BOOTSTRAP_STUB, MAIN_STUB, clean_reexports


def project(tmp_path: Path) -> Path:
    facade = tmp_path / "nu" / "beta" / "public" / "__init__.py"
    facade.parent.mkdir(parents=True)
    facade.write_text(
        '"""beta."""\n\n'
        "from nu.beta.public.interfaces import IEventBus as IEventBus\n"
        "from nu.beta.public.resolver import BetaResolver as BetaResolver\n"
        "from nu.beta.public.other import Keep as Keep\n\n"
        '__all__ = ["IEventBus", "BetaResolver", "Keep"]\n',
        encoding="utf-8",
    )
    bootstrap = tmp_path / "nu" / "psi" / "bootstrap" / "__init__.py"
    bootstrap.parent.mkdir(parents=True)
    bootstrap.write_text(
        '"""bootstrap."""\nfrom nu.psi.application import Application\n\n\n'
        "def build_application() -> Application:\n    return Application()\n",
        encoding="utf-8",
    )
    main = tmp_path / "nu" / "main.py"
    main.write_text(
        '"""main."""\nfrom nu.psi.bootstrap import build_application\n\n\n'
        "def main() -> None:\n    build_application()\n",
        encoding="utf-8",
    )
    return tmp_path


def test_facade_reexports_are_removed(tmp_path: Path) -> None:
    """Строки удалённых примеров уходят, чужие реэкспорты остаются."""
    root = project(tmp_path)
    changed = clean_reexports(root)
    facade = (root / "nu" / "beta" / "public" / "__init__.py").read_text(encoding="utf-8")
    assert "IEventBus" not in facade
    assert "BetaResolver" not in facade
    assert "Keep" in facade
    assert any("beta/public/__init__.py" in item for item in changed)


def test_bootstrap_and_main_become_stubs(tmp_path: Path) -> None:
    """Вместо Application — заготовка build_context, main зовёт её."""
    root = project(tmp_path)
    clean_reexports(root)
    assert (root / "nu" / "psi" / "bootstrap" / "__init__.py").read_text() == BOOTSTRAP_STUB
    assert (root / "nu" / "main.py").read_text(encoding="utf-8") == MAIN_STUB


def test_dry_run_changes_nothing(tmp_path: Path) -> None:
    """dry-run только сообщает, какие файлы были бы изменены."""
    root = project(tmp_path)
    before = (root / "nu" / "main.py").read_text(encoding="utf-8")
    changed = clean_reexports(root, dry_run=True)
    assert changed
    assert (root / "nu" / "main.py").read_text(encoding="utf-8") == before


def test_empty_all_and_plain_imports(tmp_path: Path) -> None:
    """Пустой `__all__` становится аннотированным, обычный `import` — уходит."""
    facade = tmp_path / "nu" / "alpha" / "public" / "__init__.py"
    facade.parent.mkdir(parents=True)
    facade.write_text(
        '"""alpha."""\n\nimport nu.alpha.public.events\nfrom nu.alpha.public.events import IEvent as IEvent\n\n'
        '__all__ = ["IEvent"]\n',
        encoding="utf-8",
    )
    clean_reexports(tmp_path)
    text = facade.read_text(encoding="utf-8")
    assert "IEvent" not in text
    assert "__all__: list[str] = []" in text


def test_second_run_is_noop(tmp_path: Path) -> None:
    """Повторный прогон ничего не меняет: скрипт идемпотентен."""
    root = project(tmp_path)
    assert clean_reexports(root)
    assert clean_reexports(root) == []
