"""Entry point for the epml_da package."""

from epml_da import __version__
from epml_da.foo import hello_world


def main() -> None:
    """Main entry point for the application."""
    print(f"EPML_DA v{__version__}")
    print(hello_world())
    print("\nThis is a Data Science project for ITMO AI Talent Hub.")
    print("Run tests with: pytest")
    print("Check code quality with: ruff check")


if __name__ == "__main__":
    main()
