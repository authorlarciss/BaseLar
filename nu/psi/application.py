"""Application — точка входа проекта."""

from nu.psi.context import Context
from nu.psi.contracts.mu import __version__ as __version__


class Application:
    """Оркестратор: собирает модули и запускает проект."""

    def __init__(self, context: Context) -> None:
        self.context = context

    def run(self) -> None:
        """Запуск проекта. В шаблоне — заглушка."""
        print(f"BaseLar nu v{__version__} — шаблон готов к использованию.")


__all__ = ["Application"]
