#!/usr/bin/env python3
"""Food Ordering System - CLI entry point."""

from cli.app import FoodOrderingCLI


def main() -> None:
    app = FoodOrderingCLI()
    app.run()


if __name__ == "__main__":
    main()
