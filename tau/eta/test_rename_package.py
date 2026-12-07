"""Деплой-переименование пакета (eta/rename_package.py)."""

from __future__ import annotations

from pathlib import Path

import pytest

from eta.rename_package import (
    RenameError,
    copy_tree,
    leftover_imports,
    main,
    rename_package,
    rewrite_text,
    validate_target,
)


def project(root: Path) -> Path:
    """Минимальный проект с пакетом `nu`."""
    module = root / "nu" / "alpha" / "mod.py"
    module.parent.mkdir(parents=True)
    module.write_text("from nu.alpha.mod import X\n", encoding="utf-8")
    (root / "nu" / "__init__.py").write_text('"""Pkg."""\n', encoding="utf-8")
    (root / "tau").mkdir()
    (root / "tau" / "test_x.py").write_text("import nu\n", encoding="utf-8")
    (root / "pyproject.toml").write_text(
        '[project]\nname = "demo"\n\n[tool.setuptools.packages.find]\ninclude = ["nu*"]\n',
        encoding="utf-8",
    )
    (root / "Makefile").write_text("lint:\n\truff check nu tau\n", encoding="utf-8")
    return root


def test_rewrite_keeps_foreign_words() -> None:
    assert rewrite_text("import nu\nmenu = 'nuance'", "core") == "import core\nmenu = 'nuance'"
    assert rewrite_text("ruff check nu tau", "core") == "ruff check core tau"
    assert rewrite_text("-m nu.main", "core") == "-m core.main"


def test_validate_target_rejects_bad_names() -> None:
    for bad in ("nu", "1core", "core-x", "_core"):
        with pytest.raises(RenameError):
            validate_target(bad)


def test_rename_updates_tree(tmp_path: Path) -> None:
    root = project(tmp_path)
    changed = rename_package(root, "demo_core")

    assert (root / "demo_core" / "alpha" / "mod.py").is_file()
    assert not (root / "nu").exists()
    assert (root / "demo_core" / "alpha" / "mod.py").read_text(encoding="utf-8") == (
        "from demo_core.alpha.mod import X\n"
    )
    assert "import demo_core" in (root / "tau" / "test_x.py").read_text(encoding="utf-8")
    assert 'include = ["demo_core*"]' in (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "check demo_core" in (root / "Makefile").read_text(encoding="utf-8")
    assert changed
    assert leftover_imports(root) == []


def test_dry_run_changes_nothing(tmp_path: Path) -> None:
    root = project(tmp_path)
    rename_package(root, "demo_core", dry_run=True)
    assert (root / "nu" / "alpha" / "mod.py").is_file()
    assert not (root / "demo_core").exists()


def test_copy_tree_skips_service_dirs(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / ".venv").mkdir()
    (root / ".venv" / "marker").write_text("x", encoding="utf-8")
    target = tmp_path / "deploy"
    copy_tree(root, target)

    assert (target / "nu" / "alpha" / "mod.py").is_file()
    assert not (target / ".venv").exists()


def test_main_reports_conflict(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / "demo_core").mkdir()
    assert main(["--root", str(root), "--to", "demo_core"]) == 2


def test_main_dry_run(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    assert main(["--root", str(root), "--to", "demo_core", "--dry-run"]) == 0
    assert "would rename" in capsys.readouterr().out


def test_iter_files_skips_dirs_and_unknown_suffixes(tmp_path: Path) -> None:
    """iter_files: пропускает кэши и бинарные файлы, оставляет текст."""
    from eta.rename_package import iter_files

    (tmp_path / "nu").mkdir()
    (tmp_path / "nu" / "mod.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "nu" / "__pycache__").mkdir()
    (tmp_path / "nu" / "__pycache__" / "mod.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "logo.png").write_bytes(b"\x89PNG")
    (tmp_path / "Makefile").write_text("all:\n", encoding="utf-8")

    files = {path.name for path in iter_files(tmp_path)}
    assert files == {"mod.py", "Makefile"}


def test_rename_package_reports_missing_and_existing(tmp_path: Path) -> None:
    """Ошибки переименования говорят, чего не хватает, а не падают трейсбеком."""
    from eta.rename_package import RenameError, rename_package

    with pytest.raises(RenameError, match="cannot detect source package"):
        rename_package(tmp_path, "demo_core")

    for part in ("psi", "mu", "alpha"):
        (tmp_path / "nu" / part).mkdir(parents=True)
    (tmp_path / "demo_core").mkdir()
    with pytest.raises(RenameError, match="target already exists"):
        rename_package(tmp_path, "demo_core")


def test_second_rename_detects_current_name(tmp_path: Path) -> None:
    """После форка пакет уже не `nu`: инструмент работает с фактическим именем."""
    from eta.rename_package import detect_package, rename_package

    for part in ("psi", "mu", "alpha"):
        (tmp_path / "nu" / part).mkdir(parents=True)
    (tmp_path / "nu" / "__init__.py").write_text('"""pkg."""\n', encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text(
        '[tool.setuptools.packages.find]\ninclude = ["nu*"]\n', encoding="utf-8"
    )

    rename_package(tmp_path, "demo_core")
    assert detect_package(tmp_path) == "demo_core"

    rename_package(tmp_path, "next_core")
    assert detect_package(tmp_path) == "next_core"
    assert not (tmp_path / "demo_core").exists()
