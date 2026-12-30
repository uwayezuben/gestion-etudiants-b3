"""Point d'entrée de l'application Desktop GestÉtudiants B3 (interface Flet)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import flet as ft

from application.ui.app import launch_app


def main() -> None:
    ft.run(launch_app)


if __name__ == "__main__":
    main()
