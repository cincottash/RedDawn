"""photo_counts.db: how many photos each camera folder of each sol holds, with the folder's change time.

The Photos page shows these counts at once when it opens, instead of counting a whole library again at every start
(on a hard disk, about a million files took many minutes). A background pass then checks each camera folder's
change time and counts only the folders that changed. A folder's change time moves when a file is added, removed
or renamed in it, on NTFS and on Linux file systems. (FAT and exFAT don't keep it for folders: there a count can
stay old until the sol is opened or a download adds to it, which both count it again.)
"""
from __future__ import annotations

import os
import sqlite3
import threading

from photo_details import folder_key
from photo_library import _photo_entries

COUNTS_FILE = "photo_counts.db"

# camera -> (change time in ns, photos); the change time is None for a count that can't be checked (not saved)
Cams = dict[str, tuple[int | None, int]]


def read_sol(folder: str, rover: str, sol: int, known: Cams | None = None) -> Cams | None:
    """The sol's camera folders with their change times and photo counts. A folder whose change time matches
    `known` keeps its known count without being listed. None if the sol folder can't be read."""
    sol_path = os.path.join(folder, rover, str(sol))
    out: Cams = {}
    try:
        with os.scandir(sol_path) as it:
            cams = [e for e in it if e.is_dir()]
    except OSError:
        return None
    for e in cams:
        try:
            mtime = os.stat(e.path).st_mtime_ns         # the folder's own time (a listing's copy can be old)
        except OSError:
            continue
        old = (known or {}).get(e.name)
        if old is not None and old[0] == mtime:
            out[e.name] = old
        else:
            out[e.name] = (mtime, len(_photo_entries(e.path)))
    return out


def total(cams: Cams) -> int:
    return sum(n for _, n in cams.values())


class CountCache:
    """Safe to use from several threads. path None: nothing is kept (tests, or no data folder)."""

    def __init__(self, path: str | None):
        self.path = path
        self._lock = threading.Lock()
        self.db = None
        if not path:
            return
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            self.db = sqlite3.connect(path, check_same_thread=False, timeout=30)
            with self._lock:
                self.db.execute("CREATE TABLE IF NOT EXISTS counts (folder TEXT NOT NULL, rover TEXT NOT NULL, "
                                "sol INTEGER NOT NULL, camera TEXT NOT NULL, mtime_ns INTEGER, photos INTEGER "
                                "NOT NULL, PRIMARY KEY (folder, rover, sol, camera))")
                self.db.commit()
        except sqlite3.Error:
            self.db = None          # a damaged or locked file: count as before, without keeping anything

    def rover(self, folder: str, rover: str) -> dict[int, Cams]:
        """Every saved sol of one rover: sol -> its cameras."""
        out: dict[int, Cams] = {}
        try:
            with self._lock:
                if self.db is None:
                    return out
                rows = self.db.execute("SELECT sol, camera, mtime_ns, photos FROM counts WHERE folder=? AND rover=?",
                                       (folder_key(folder), rover)).fetchall()
        except sqlite3.Error:
            return out
        for sol, cam, mtime, n in rows:
            out.setdefault(sol, {})[cam] = (mtime, n)
        return out

    def put(self, folder: str, rover: str, sols: dict[int, Cams]) -> None:
        """Replace these sols' saved cameras (a batch, in one write)."""
        if not sols:
            return
        key = folder_key(folder)
        rows = [(key, rover, sol, cam, mtime, n) for sol, cams in sols.items() for cam, (mtime, n) in cams.items()]
        try:
            with self._lock:
                if self.db is None:        # closed while a background count was finishing
                    return
                self.db.executemany("DELETE FROM counts WHERE folder=? AND rover=? AND sol=?",
                                    [(key, rover, sol) for sol in sols])
                self.db.executemany("INSERT INTO counts VALUES (?,?,?,?,?,?)", rows)
                self.db.commit()
        except sqlite3.Error:
            pass                    # the counts are shown anyway; they're counted again next time

    def forget(self, folder: str, rover: str, sols: list[int]) -> None:
        """Sol folders that are gone."""
        if not sols:
            return
        try:
            with self._lock:
                if self.db is None:
                    return
                self.db.executemany("DELETE FROM counts WHERE folder=? AND rover=? AND sol=?",
                                    [(folder_key(folder), rover, sol) for sol in sols])
                self.db.commit()
        except sqlite3.Error:
            pass

    def close(self) -> None:
        with self._lock:
            if self.db is not None:
                self.db.close()
                self.db = None
