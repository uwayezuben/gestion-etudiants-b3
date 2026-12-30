"""Point d'entrée instantané : lance le serveur local et ouvre l'interface HTML/CSS."""

from pathlib import Path
import sys
import threading
import webbrowser

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from application.web_server import create_server


def main() -> None:
    try:
        server = create_server(host="127.0.0.1", port=8765)
    except OSError:
        server = create_server(host="127.0.0.1", port=0)
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"GestEtudiants B3 demarre sur {url} (Ctrl+C pour arreter)")
    threading.Timer(0.35, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArret du serveur.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
