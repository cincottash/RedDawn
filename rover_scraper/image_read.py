"""Reading photos from disk without freezing the window.

Qt's QImageReader, given a file name, opens and reads the file while holding Python's lock (the GIL). On a hard
disk a cold file takes a seek or several, and for all that time no other Python code runs, the window's included:
with thumbnails loading on background threads the window stopped answering for seconds at a time (measured
2026-12-07 on a 4 TB hard disk: 27 s frozen in 30 s of clicking through sols not read before; 0 s with this
module). So the bytes are read here with Python's own file reading, which lets other threads run while it waits
for the disk, and Qt only decodes them from memory (which also lets other threads run).
"""
from __future__ import annotations

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QSize, Qt
from PySide6.QtGui import QImage, QImageReader

FULL_SIZE = "full-size"           # image text: the photo's own size, "<width>x<height>", before any shrinking
HEADER_BYTES = 128 * 1024         # enough for a JPEG's size in nearly every file (EXIF is at most 64 KB)


def _reader(data: bytes) -> tuple[QImageReader, QBuffer]:
    buf = QBuffer()
    buf.setData(QByteArray(data))
    buf.open(QIODevice.OpenModeFlag.ReadOnly)
    return QImageReader(buf), buf          # the buffer must live as long as the reader


def read_bytes(path: str, limit: int | None = None) -> bytes | None:
    try:
        with open(path, "rb") as f:
            return f.read() if limit is None else f.read(limit)
    except OSError:
        return None


def read_image(path: str, size: int | None) -> QImage:
    """The image at path, shrunk while decoding so its longer side is at most size (None: full size). Its own size
    is kept in the image's FULL_SIZE text. A missing or unreadable file gives a null image."""
    data = read_bytes(path)
    if not data:
        return QImage()
    reader, _buf = _reader(data)
    reader.setAutoTransform(True)
    s = reader.size()
    if size and s.isValid() and (s.width() > size or s.height() > size):
        reader.setScaledSize(s.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio))
    img = reader.read()
    if not img.isNull() and s.isValid():
        img.setText(FULL_SIZE, f"{s.width()}x{s.height()}")
    return img


def image_size(path: str) -> QSize:
    """The image's size from its file header (the whole file is read only if the header is longer than usual).
    Invalid if the file is missing or not an image."""
    data = read_bytes(path, HEADER_BYTES)
    if not data:
        return QSize()
    reader, _buf = _reader(data)
    s = reader.size()
    if not s.isValid() and len(data) == HEADER_BYTES:
        data = read_bytes(path)
        if data:
            reader, _buf = _reader(data)
            s = reader.size()
    return s
