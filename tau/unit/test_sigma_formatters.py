"""Тесты форматтеров (внутренняя реализация sigma)."""

import json
import logging

# noinspection PyProtectedMember
from nu.sigma._internal.formatters import JsonFormatter, TextFormatter


def _make_record(
    msg: str = "test message",
    level: int = logging.INFO,
    request_id: str | None = None,
    user_id: int | None = None,
) -> logging.LogRecord:
    record = logging.LogRecord(
        name="nu.test",
        level=level,
        pathname="test.py",
        lineno=1,
        msg=msg,
        args=(),
        exc_info=None,
    )
    if request_id is not None:
        record.request_id = request_id  # type: ignore[attr-defined]
    if user_id is not None:
        record.user_id = user_id  # type: ignore[attr-defined]
    return record


def test_text_formatter_basic() -> None:
    formatter = TextFormatter(include_context=False)
    record = _make_record("hello")
    output = formatter.format(record)
    assert "INFO" in output
    assert "nu.test" in output
    assert "hello" in output


def test_text_formatter_with_context() -> None:
    formatter = TextFormatter(include_context=True)
    record = _make_record("hello", request_id="abc", user_id=42)
    output = formatter.format(record)
    assert "[req=abc user=42]" in output


def test_json_formatter_basic() -> None:
    formatter = JsonFormatter(include_context=False)
    record = _make_record("hello")
    output = formatter.format(record)
    payload = json.loads(output)
    assert payload["level"] == "INFO"
    assert payload["logger"] == "nu.test"
    assert payload["message"] == "hello"


def test_json_formatter_with_context() -> None:
    formatter = JsonFormatter(include_context=True)
    record = _make_record("hello", request_id="abc", user_id=42)
    output = formatter.format(record)
    payload = json.loads(output)
    assert payload["request_id"] == "abc"
    assert payload["user_id"] == 42
