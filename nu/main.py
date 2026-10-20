"""Точка входа текущей версии проекта."""

from nu.psi.bootstrap import build_application


def main() -> None:
    """Запуск проекта."""
    app = build_application()
    app.run()


if __name__ == "__main__":
    main()
