"""Point d'entrée de l'application Desktop GestÉtudiants B3."""

import sys
from pathlib import Path

# Assure l'import du package 'application' quel que soit le répertoire courant
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from application.views.main_window import MainWindow


def main() -> None:
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
