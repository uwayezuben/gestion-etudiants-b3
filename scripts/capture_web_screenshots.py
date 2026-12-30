"""Génère des captures réelles PNG de l'interface HTML/CSS via Chrome headless."""

from pathlib import Path
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from application.web_server import create_server

CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
BROWSER = CHROME if CHROME.exists() else EDGE

OUT_DIR = ROOT / "diagrammes" / "captures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def capture(url: str, out_path: Path, window_size: str = "1320,860") -> None:
    cmd = [
        str(BROWSER),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        f"--window-size={window_size}",
        "--virtual-time-budget=2500",
        "--hide-scrollbars",
        f"--screenshot={out_path}",
        url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("CAPTURED:", out_path, out_path.stat().st_size, "bytes")


def main() -> None:
    if not BROWSER.exists():
        raise FileNotFoundError("Chrome ou Edge introuvable pour les captures.")

    srv = create_server(host="127.0.0.1", port=0)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    time.sleep(0.3)

    base = f"http://127.0.0.1:{port}"
    pages = [
        ("?page=dashboard", "01_tableau_de_bord.png", "1320,960"),
        ("?page=etudiants", "02_gestion_etudiants.png", "1320,860"),
        ("?page=filieres", "03_gestion_filieres.png", "1320,760"),
        ("?page=ues", "04_gestion_ues.png", "1320,760"),
        ("?page=notes&tab=etudiant", "05_gestion_notes_etudiant.png", "1320,800"),
        ("?page=notes&tab=ue", "05b_gestion_notes_ue.png", "1320,920"),
        ("?page=notes&tab=classement", "06_resultats_classement.png", "1320,920"),
        ("?page=parametres", "07_parametres_sauvegardes.png", "1320,840"),
    ]
    try:
        for query, filename, size in pages:
            capture(base + "/" + query, OUT_DIR / filename, window_size=size)
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
