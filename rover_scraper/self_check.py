"""--self-check: tries every bundled part the app needs but wouldn't miss at its start, so a packaged build that
lacks one is found before it's released. Nothing is downloaded, and no saved key, setting or photo is read.

    RedDawn.exe --self-check [FILE]      a line per part, on the command line and in FILE (a Windows .exe without a
                                         console prints nothing by itself); exit code 1 if a part is missing
"""
from __future__ import annotations

import io
import os
import sys
import tempfile


def _spanish() -> str:
    import language
    n = len(language.load_table("es"))
    if n < 100:
        raise RuntimeError(f"only {n} texts")
    return f"{n} texts"


def _qt_spanish() -> str:
    from PySide6.QtCore import QTranslator
    import language
    if not any(QTranslator().load(os.path.join(d, "qtbase_es.qm")) for d in language._qt_translation_dirs()):
        raise RuntimeError("qtbase_es.qm not found")
    return "Qt's own buttons"


def _pictures(drawings: list[str | None]) -> str:
    from PySide6.QtGui import QImage, QImageReader
    for path in drawings:
        if not path or QImage(path).isNull():
            raise RuntimeError(f"can't draw {path}")
    known = {bytes(f).decode() for f in QImageReader.supportedImageFormats()}
    lacking = {"svg", "jpg", "png", "gif"} - known
    if lacking:
        raise RuntimeError(f"Qt can't read {', '.join(sorted(lacking))}")
    return "icon, ticks, JPEG, PNG, GIF"


def _flipbook_export() -> str:
    from PIL import Image
    import flipbook_export
    with tempfile.TemporaryDirectory(prefix="reddawn-check-") as tmp:
        frames = []
        for i, shade in enumerate((40, 200)):
            frames.append(os.path.join(tmp, f"{i}.jpg"))
            Image.new("RGB", (32, 32), (shade, 90, 60)).save(frames[-1])
        for fmt in flipbook_export.FORMATS:
            out = os.path.join(tmp, "check" + flipbook_export.FORMATS[fmt][1])
            flipbook_export.write_animation(frames, out, fmt, (32, 32), 5, True)
            with Image.open(out) as made:
                if made.n_frames != 2:
                    raise RuntimeError(f"{fmt}: {made.n_frames} frames instead of 2")
    return "GIF, WebP"


def _database() -> str:
    import sqlite3
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE t (n INTEGER)")
    db.close()
    return f"SQLite {sqlite3.sqlite_version}"


def _https() -> str:
    import ssl
    import certifi
    import requests  # noqa: F401 - what the downloads use
    if not ssl.create_default_context(cafile=certifi.where()).cert_store_stats()["x509_ca"]:
        raise RuntimeError("no certificate authorities")
    return ssl.OPENSSL_VERSION


def _key_storage() -> str:
    """The part that talks to the system's credential store. Whether a store is running isn't checked: a build
    machine has none."""
    if sys.platform == "win32":
        from keyring.backends import Windows
        Windows.WinVaultKeyring.priority             # raises when its Windows library isn't bundled
        return "Windows Credential Manager"
    if sys.platform == "darwin":
        from keyring.backends import macOS  # noqa: F401
        return "macOS Keychain"
    import secretstorage  # noqa: F401
    from keyring.backends import SecretService  # noqa: F401
    return "Secret Service"


def run(path: str | None, drawings: list[str | None]) -> int:
    """drawings: the app's own SVG files (its icon and the check boxes' ticks)."""
    parts = (("Spanish texts", _spanish), ("Qt in Spanish", _qt_spanish), ("Pictures", lambda: _pictures(drawings)),
             ("Flipbook export", _flipbook_export), ("Database", _database), ("HTTPS", _https),
             ("Key storage", _key_storage))
    from PySide6.QtGui import QGuiApplication
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")          # never a window
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])  # noqa: F841 - Qt's picture readers need it
    out, missing = io.StringIO(), 0
    for name, check in parts:
        try:
            print(f"ok       {name}: {check()}", file=out)
        except Exception as e:  # noqa: BLE001 - whatever is wrong with a part, the others are tried too
            missing += 1
            print(f"MISSING  {name}: {type(e).__name__}: {e}", file=out)
    text = out.getvalue()
    if sys.stdout is not None:
        print(text, end="", flush=True)
    if path:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return 1 if missing else 0
