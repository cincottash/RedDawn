"""Layouts that stay readable in a small window: a row that wraps, and a card's content that scrolls."""
from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLayout, QScrollArea, QVBoxLayout, QWidget, QWidgetItem


class WrapRow(QLayout):
    """A row of controls that goes on in another line when it's wider than its place, instead of squeezing the buttons
    until their texts are cut off. In one line, addStretch() takes the free space, as in QHBoxLayout; in several, every
    line starts at the left."""

    BETWEEN = 6                               # between two lines, and inside a group

    def __init__(self, spacing: int = 6):
        super().__init__()
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(spacing)              # between the items of a line
        self.items: list = []
        self.stretches: list[int] = []            # before which item each stretch stands

    def addStretch(self) -> None:
        self.stretches.append(len(self.items))

    def addGroup(self, *widgets: QWidget) -> None:
        """Widgets that stay beside each other: they move to the next line together."""
        group = QWidget()
        lay = QHBoxLayout(group)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(self.BETWEEN)
        for w in widgets:
            lay.addWidget(w)
        self.addWidget(group)

    # What Qt asks of a layout
    def addItem(self, item) -> None:
        self.items.append(item)

    def addWidget(self, widget: QWidget) -> None:
        self.addChildWidget(widget)
        self.addItem(QWidgetItem(widget))
        self.invalidate()

    def count(self) -> int:
        return len(self.items)

    def itemAt(self, index: int):
        return self.items[index] if 0 <= index < len(self.items) else None

    def takeAt(self, index: int):
        if not 0 <= index < len(self.items):
            return None
        self.stretches = [s - (s > index) for s in self.stretches]
        return self.items.pop(index)

    def expandingDirections(self):
        return Qt.Orientation.Horizontal

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        lines = self._lines(width)
        return sum(self._height(line) for line in lines) + self.BETWEEN * max(0, len(lines) - 1)

    def sizeHint(self) -> QSize:
        shown = self._shown()
        return QSize(self._width(shown), self._height(shown))

    def minimumSize(self) -> QSize:
        shown = self._shown()
        return QSize(max((i.sizeHint().width() for _n, i in shown), default=0), self._height(shown))

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        lines = self._lines(rect.width())
        y = rect.y()
        for line in lines:
            height = self._height(line)
            free = rect.width() - self._width(line) if len(lines) == 1 else 0
            x = rect.x()
            for n, item in line:
                before = sum(1 for s in self.stretches if s <= n)
                push = free * before // len(self.stretches) if free > 0 and before else 0
                size = item.sizeHint()
                width = min(size.width(), rect.width())
                item.setGeometry(QRect(QPoint(x + push, y + (height - size.height()) // 2), QSize(width, size.height())))
                x += width + self.spacing()
            y += height + self.BETWEEN

    # The lines
    def _shown(self) -> list:
        return [(n, i) for n, i in enumerate(self.items) if not i.isEmpty()]

    def _width(self, line: list) -> int:
        return sum(i.sizeHint().width() for _n, i in line) + self.spacing() * max(0, len(line) - 1)

    @staticmethod
    def _height(line: list) -> int:
        return max((i.sizeHint().height() for _n, i in line), default=0)

    def _lines(self, width: int) -> list[list]:
        lines: list[list] = []
        for entry in self._shown():
            if lines and self._width(lines[-1] + [entry]) <= width:
                lines[-1].append(entry)
            else:
                lines.append([entry])
        return lines


class SteadyLabel(QLabel):
    """A label that never gets narrower again, so a counter ("Frame 9 of 40", "Frame 10 of 40") doesn't move what
    stands beside it."""

    def setText(self, text: str) -> None:
        super().setText(text)
        self.setMinimumWidth(max(self.minimumWidth(), self.sizeHint().width()))


class CardScroll(QScrollArea):
    """A card's content that scrolls when the window is too low for it (its rows would lie on top of each other
    otherwise). The scroll bar stands in the card's right margin, so the content keeps its width."""

    def __init__(self, margin: int, spacing: int):
        super().__init__()
        self.margin = margin
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)          # the arrow keys stay with the photos
        content = QWidget()
        self.lay = QVBoxLayout(content)
        self.lay.setSpacing(spacing)
        self.setWidget(content)
        self.verticalScrollBar().rangeChanged.connect(lambda _low, high: self._fit(high > 0))
        self._fit(False)

    def _fit(self, scrolls: bool) -> None:
        bar = self.verticalScrollBar().sizeHint().width() if scrolls else 0
        self.lay.setContentsMargins(0, 0, max(0, self.margin - bar), 0)
