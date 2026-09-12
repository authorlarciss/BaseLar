"""Smoke-тест: проверяет, что пакет nu импортируется."""

import nu


def test_nu_importable() -> None:
    """Пакет nu должен импортироваться без ошибок."""
    assert nu is not None
