"""Application — точка входа проекта."""

from nu.mu.version import __version__
from nu.psi.context import Context


class Application:
    """Оркестратор: собирает модули и запускает проект."""

    def __init__(self, context: Context) -> None:
        self.context = context

    def run(self) -> None:
        """Запуск проекта. В шаблоне — заглушка."""
        print(f"BaseLar nu v{__version__} — шаблон готов к использованию.")
