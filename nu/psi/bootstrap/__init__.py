"""Сборка приложения: создание контекста и регистрация модулей."""

from nu.psi.application import Application
from nu.psi.context import Context
from nu.psi.contracts.beta import BetaResolver


def build_application() -> Application:
    """Создать Application со всеми зарегистрированными модулями."""
    context = Context()

    beta_resolver = BetaResolver()
    context.register("beta_resolver", beta_resolver)

    return Application(context)


__all__ = ["build_application"]
