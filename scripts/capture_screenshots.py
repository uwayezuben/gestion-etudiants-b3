"""Lance l'application réelle et capture des images PNG de chaque vue via l'API Windows."""

import ctypes
from ctypes import wintypes
from pathlib import Path
import sys
import time

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from application.views.main_window import MainWindow

OUT_DIR = ROOT / "diagrammes" / "captures"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def capture_window_windows(hwnd: int, out_path: Path) -> bool:
    """Capture une fenêtre Windows via PrintWindow (fonctionne même sans focus)."""
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = max(rect.right - rect.left, 1)
    height = max(rect.bottom - rect.top, 1)

    hwnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = gdi32.CreateCompatibleBitmap(hwnd_dc, width, height)
    old_bmp = gdi32.SelectObject(mem_dc, bmp)

    # PW_RENDERFULLCONTENT = 2
    ok = user32.PrintWindow(hwnd, mem_dc, 2)
    if not ok:
        ok = user32.PrintWindow(hwnd, mem_dc, 0)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD),
            ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD),
            ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD),
            ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = width
    bmi.biHeight = -height  # top-down
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0  # BI_RGB

    buf = ctypes.create_string_buffer(width * height * 4)
    gdi32.GetDIBits(mem_dc, bmp, 0, height, buf, ctypes.byref(bmi), 0)

    gdi32.SelectObject(mem_dc, old_bmp)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem_dc)
    user32.ReleaseDC(hwnd, hwnd_dc)

    img = Image.frombuffer("RGBA", (width, height), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(out_path, "PNG")
    return True


def main() -> None:
    app = MainWindow(load_demo_if_empty=True)
    app.geometry("1240x800+30+20")
    app.update()
    time.sleep(0.4)
    hwnd = ctypes.windll.user32.GetParent(app.winfo_id()) or app.winfo_id()

    views = [
        ("dashboard", "01_tableau_de_bord.png"),
        ("etudiants", "02_gestion_etudiants.png"),
        ("filieres", "03_gestion_filieres.png"),
        ("ues", "04_gestion_ues.png"),
        ("notes", "05_gestion_notes_etudiant.png"),
        ("resultats", "06_resultats_classement.png"),
        ("sauvegarde", "07_sauvegarde_restauration.png"),
    ]

    for key, filename in views:
        app.show_view(key)
        app.update_idletasks()
        app.update()
        time.sleep(0.25)
        out = OUT_DIR / filename
        capture_window_windows(hwnd, out)
        print("CAPTURED:", out)

    # Capture aussi l'onglet Bulletin individuel
    app.show_view("resultats")
    res_view = app.views["resultats"]
    res_view.nb.select(res_view.tab_bulletin)
    app.update_idletasks()
    app.update()
    time.sleep(0.25)
    out_bul = OUT_DIR / "06b_bulletin_individuel.png"
    capture_window_windows(hwnd, out_bul)
    print("CAPTURED:", out_bul)

    app.destroy()


if __name__ == "__main__":
    main()
