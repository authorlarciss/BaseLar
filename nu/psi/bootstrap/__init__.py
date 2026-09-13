"""Сборка приложения: создание контекста и регистрация модулей."""

from nu.psi.application import Application
from nu.psi.context import Context


def build_application() -> Application:
    """Создать Application со всеми зарегистрированными модулями."""
    context = Context()

    return Application(context)
