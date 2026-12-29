"""Cards that move, lock and resize, as in YT Arch (its CardMover, Cards and PanelEdge, 2026-12-20; the user,
2026-12-20: "all the cards to have the exact same behavior with the same locking mechanism, the same translucency,
the same way they rearrange themselves and resize themselves").

- CardMover: a card is dragged (by its title or any empty part) to another place in its column or into the other
  one. A see-through copy follows the pointer, the card itself shows faint at the place it will land, and the other
  cards slide aside to make room. Letting go outside the columns puts everything back. A column scrolls while the
  card is held near its top or bottom. Only Hide / Show fold a card; a click on the title does nothing.
- Locks: Lock Cards (set_locked) keeps every card still. A card locked on its own (its padlock, CardLock) slides to
  the top of its column, below the ones locked before it, and stays there: it can't be picked up, and no other card
  can land above it. (Locked in the middle of a column it can't hold still: the cards above it get taller, shorter
  or leave. The user, 2026-12-29: "Locking it should mean it cannot change its position".)
- PanelEdge: a panel's edge, dragged to make the panel wider or narrower; double-click or right-click > Reset Panel
  Width for its usual width.

Trap it handles (lessons-learned 14.1): once the dragged card is hidden it no longer gets the mouse on a real
desktop, so a small widget on the window takes the mouse (grabMouse) before the card hides, and lets it go at the
drop. (Not the place where the card lands: it changes column, and a widget given a new parent loses the grab.)
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import QEasingCurve, QEvent, QObject, QPoint, QPointF, QPropertyAnimation, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QAbstractButton, QAbstractScrollArea, QApplication, QFrame, QHBoxLayout, QLabel,
                               QMenu, QSizePolicy, QVBoxLayout, QWidget)

from language import T

SLIDE_MS = 180                     # how long a card takes to slide aside or into its new place
LOCK_SLIDE_MS = 320                # a card just locked, on its way to the top: slower, so it's seen where it goes
GHOST_OPACITY = 0.85               # the copy under the pointer
SPOT_OPACITY = 0.3                 # the card at the place it will land
SCROLL_EDGE = 36                   # a column scrolls while the card is held this near its top or bottom ...
SCROLL_STEP = 14                   # ... by this much every 30 ms


def card_title(frame: QFrame) -> str:
    """A card's key: its title in English capitals (for example "PROGRESS"), whatever language it's shown in. The
    saved card order, folded cards and locked cards use it, so they stay when the language changes."""
    key = frame.property("cardKey")
    if key:
        return key
    t = frame.findChild(QLabel, "cardTitle")
    return t.text() if t is not None else ""


def faded(shot: QPixmap, opacity: float) -> QPixmap:
    """The picture drawn see-through once (an opacity effect would draw it, and what it covers, again at every
    move)."""
    pix = QPixmap(shot.size())
    pix.setDevicePixelRatio(shot.devicePixelRatio())
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setOpacity(opacity)
    painter.drawPixmap(0, 0, shot)
    painter.end()
    return pix


@dataclass
class _Card:
    home: str                      # its usual column
    head: QHBoxLayout              # its title row
    fixed: bool = False            # locked on its own: at the top of its column


class CardMover(QObject):
    """Drags cards between places in two (or more) columns. moved() follows a card let go in another place, and one
    that changed its place by being locked or unlocked."""

    moved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.columns: dict[str, tuple[QVBoxLayout, QWidget, QWidget]] = {}   # name -> (layout, its widget, area)
        self.cards: dict[QFrame, _Card] = {}           # in the order they were added (the built order)
        self.press: tuple[QFrame, QPointF] | None = None
        self.dragging: QFrame | None = None
        self.locked = False                            # Lock Cards: no card can be picked up
        # One plan per column, made when a drag starts: its locked cards (at its top), and the others in order
        self.plans: dict[str, tuple[list[QWidget], list[QWidget]]] = {}
        self.origin_column = ""
        self.origin_slot = 0
        self.origin_stretch = 0
        self.spot_column = ""                          # where the card lands if let go now ("" without a drag)
        self.spot_slot = -1
        self.grab_offset = QPoint()
        self.last_global = QPointF()
        self.ghost: QLabel | None = None               # the see-through copy under the pointer
        # Where the card lands: the card itself, faint (as Biblioglot's and YT Arch's cards)
        self.spot = QFrame()
        self.spot.setObjectName("dropSpot")
        self.spot.hide()
        self.spot_picture = QLabel(self.spot)
        self.spot_picture.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.grabber: QWidget | None = None            # holds the mouse for the whole drag
        self.slides: dict[QWidget, tuple[QPropertyAnimation, QLabel, QSizePolicy]] = {}
        self.scroll_slide: QPropertyAnimation | None = None      # a column scrolling up to a card just locked
        # A mouse can report its position a thousand times a second: only the newest counts, handled about 60 times
        # a second (at once when 16 ms have passed, otherwise by this timer).
        self.pending: QPointF | None = None
        self.last_handled = 0.0
        self.move_timer = QTimer(self)
        self.move_timer.setSingleShot(True)
        self.move_timer.setInterval(16)
        self.move_timer.timeout.connect(self._handle_pending)
        self.scroll_timer = QTimer(self)
        self.scroll_timer.setInterval(30)
        self.scroll_timer.timeout.connect(self._auto_scroll)

    def add_column(self, name: str, layout: QVBoxLayout, widget: QWidget, area: QWidget) -> None:
        """A column: its layout (cards first, then a stretch), the widget that holds it, and the area that counts
        as "inside the column" (its scroll area: it scrolls while a card is held near its top or bottom)."""
        self.columns[name] = (layout, widget, area)

    def add_card(self, column: str, frame: QFrame, head: QHBoxLayout) -> None:
        self.cards[frame] = _Card(column, head)
        frame.installEventFilter(self)
        self._show_draggable(frame)

    # ---- locks -------------------------------------------------------------------------------------------

    def movable(self, frame: QFrame) -> bool:
        return not self.locked and frame in self.cards and not self.cards[frame].fixed

    def _titles_of(self, frame: QFrame) -> list[QLabel]:
        head = self.cards[frame].head
        return [w for w in (head.itemAt(i).widget() for i in range(head.count())) if isinstance(w, QLabel)]

    def _show_draggable(self, frame: QFrame) -> None:
        """The title shows an open hand where the card can be dragged, and says why not where it can't. A card locked
        on its own is outlined in the theme's accent color (the style sheet's QFrame#card[locked="true"])."""
        fixed = self.cards[frame].fixed
        if bool(frame.property("locked")) != fixed:
            frame.setProperty("locked", fixed)
            frame.style().unpolish(frame)                   # the style sheet looks at the property again
            frame.style().polish(frame)
        if self.movable(frame):
            tip = T("Drag this card (by its title or any empty part) to another place, in this column or the other "
                    "one.")
        elif not self.locked:
            tip = T("Locked at the top of its column: its padlock unlocks it.")
        else:
            tip = T("Lock Cards is on: every card stays where it is.")
        for w in self._titles_of(frame):
            w.setCursor(Qt.CursorShape.OpenHandCursor if self.movable(frame) else Qt.CursorShape.ArrowCursor)
            w.setToolTip(tip)

    def set_locked(self, locked: bool) -> None:
        """Lock Cards: no card can be picked up (one being dragged is still let go as usual)."""
        self.locked = locked
        for frame in self.cards:
            self._show_draggable(frame)

    def set_locked_cards(self, titles: list[str]) -> None:
        """Which cards are locked on their own, all at once (the saved ones). apply_orders puts them at the top."""
        for frame, c in self.cards.items():
            c.fixed = card_title(frame) in titles
            self._show_draggable(frame)

    def set_card_locked(self, title: str, locked: bool) -> None:
        """Lock or unlock one card. Locked, it slides to the top of its column, below the ones locked before it (the
        column scrolls up if that is out of sight). Unlocked, it comes right after the ones still locked."""
        frame = self.card_by_title(title)
        if frame is None or self.dragging is not None or self.cards[frame].fixed == locked:
            return
        self.cards[frame].fixed = locked
        self._show_draggable(frame)
        column = self._column_of_widget(frame)
        if column is None:
            return
        was = self.column_cards(column)
        rest = [f for f in was if f is not frame]
        at = sum(self.cards[f].fixed for f in rest)
        order = rest[:at] + [frame] + rest[at:]
        if order == was:
            return
        self.settle()
        layout, widget, area = self.columns[column]
        before = {f: f.pos() for f in rest + [frame]}           # this one last: its picture passes over the others
        self._place(column, order)
        layout.activate()
        if widget.isVisible():
            self._slide_from(before, {frame: LOCK_SLIDE_MS})
            if locked:
                self._scroll_up_to(area, layout.itemAt(layout.indexOf(frame)).geometry().top())
        self.moved.emit()

    def _scroll_up_to(self, area: QWidget, y: int) -> None:
        """The column scrolls up, along with the card just locked, if its new place is above what's in sight."""
        if not isinstance(area, QAbstractScrollArea) or area.verticalScrollBar().value() <= y:
            return
        bar = area.verticalScrollBar()
        if self.scroll_slide is not None:
            self.scroll_slide.stop()
            self.scroll_slide.deleteLater()
        self.scroll_slide = QPropertyAnimation(bar, b"value", self)
        self.scroll_slide.setDuration(LOCK_SLIDE_MS)
        self.scroll_slide.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.scroll_slide.setStartValue(bar.value())
        self.scroll_slide.setEndValue(y)
        self.scroll_slide.start()

    def card_locked(self, title: str) -> bool:
        frame = self.card_by_title(title)
        return frame is not None and self.cards[frame].fixed

    def can_move(self, title: str) -> bool:
        frame = self.card_by_title(title)
        return frame is not None and self.movable(frame)

    # ---- columns and orders ------------------------------------------------------------------------------

    def card_by_title(self, title: str) -> QFrame | None:
        return next((f for f in self.cards if card_title(f) == title), None)

    def _column_of_widget(self, w: QWidget) -> str | None:
        return next((name for name, (layout, _w, _a) in self.columns.items() if layout.indexOf(w) >= 0), None)

    def column_cards(self, column: str) -> list[QFrame]:
        layout = self.columns[column][0]
        items = [layout.itemAt(i).widget() for i in range(layout.count())]
        return [w for w in items if w in self.cards]

    def titles(self, column: str) -> list[str]:
        """The column's cards, top to bottom."""
        return [card_title(c) for c in self.column_cards(column)]

    def column_of(self, title: str) -> str:
        """The column a card is in now ("" for a card it doesn't know)."""
        frame = self.card_by_title(title)
        return (self._column_of_widget(frame) or "") if frame is not None else ""

    def _place(self, column: str, seq: list[QWidget]) -> None:
        """The column's layout gets these, from the top (the stretch and anything after the cards stay below them).
        A card from another column is taken out of that one."""
        layout, widget, _area = self.columns[column]
        for i, w in enumerate(seq):
            if layout.indexOf(w) == i:
                continue
            stretch = 0
            source = self._column_of_widget(w)
            if source is not None:
                other = self.columns[source][0]
                stretch = other.stretch(other.indexOf(w))
                other.removeWidget(w)
            if w.parentWidget() is not widget:
                was_hidden = w.isHidden()
                w.setParent(widget)                 # a widget given a new parent is hidden: shown again unless it was
                if not was_hidden:
                    w.show()
            layout.insertWidget(i, w, stretch)

    def apply_orders(self, orders: dict[str, list[str]]) -> None:
        """Every column's order at once. A card goes to the column whose list names it (its usual column if that
        one does); a card no list names goes to its usual column, at its usual place. Unknown titles are skipped.
        Each column's locked cards come first, whatever its list says (up to v1.6.21 they could be anywhere)."""
        if self.dragging is not None:
            return
        self.settle()
        where: dict[QFrame, str | None] = {}
        for frame, c in self.cards.items():
            title = card_title(frame)
            target = c.home if title in orders.get(c.home, []) else None
            if target is None:
                target = next((name for name in self.columns if title in orders.get(name, [])), None)
            where[frame] = target
        for name in self.columns:
            seq: list[QWidget] = []
            for title in orders.get(name, []):
                frame = self.card_by_title(title)
                if frame is not None and where.get(frame) == name and frame not in seq:
                    seq.append(frame)
            i = 0
            for frame, c in self.cards.items():                 # cards no list names: their usual place
                if c.home != name:
                    continue
                if where[frame] is None:
                    seq.insert(min(i, len(seq)), frame)
                i += 1
            seq.sort(key=lambda f: not self.cards[f].fixed)     # locked ones first, otherwise in the same order
            self._place(name, seq)
        for layout, _w, _a in self.columns.values():
            layout.activate()

    def apply_order(self, column: str, titles: list[str]) -> None:
        """One column's order; the other columns keep theirs."""
        self.apply_orders({name: (list(titles) if name == column else self.titles(name)) for name in self.columns})

    # ---- the mouse ---------------------------------------------------------------------------------------

    def eventFilter(self, obj, event) -> bool:
        t = event.type()
        if obj is self.grabber:                             # during a drag it has the mouse
            if self.press is None or self.dragging is None:
                return False
            if t == QEvent.Type.MouseMove:
                if not event.buttons() & Qt.MouseButton.LeftButton:     # the release was missed: let go here
                    self._release(event.globalPosition())
                else:
                    self._moved(event.globalPosition())
                return True
            if t == QEvent.Type.MouseButtonRelease and event.button() == Qt.MouseButton.LeftButton:
                self._release(event.globalPosition())
                return True
            return t in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonDblClick)
        if obj not in self.cards:
            return False
        if t == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
            # Any press that reaches the card: its title, its empty space or plain text. Buttons, fields, check
            # boxes, lists and the activity log keep their own presses, so they never get here.
            if self.dragging is None:
                self.press = (obj, event.globalPosition())
                return True
        elif t == QEvent.Type.MouseMove and self.press is not None and self.press[0] is obj:
            self._moved(event.globalPosition())
            return True
        elif t == QEvent.Type.MouseButtonRelease and self.press is not None and self.press[0] is obj:
            self._release(event.globalPosition())
            return True
        return False

    def _moved(self, pos: QPointF) -> None:
        self.pending = pos                                  # only the newest one counts
        if time.perf_counter() - self.last_handled >= 0.016:
            self.move_timer.stop()
            self._handle_pending()
        elif not self.move_timer.isActive():
            self.move_timer.start()

    def _release(self, pos: QPointF) -> None:
        self.move_timer.stop()
        self.pending = pos
        if self.dragging is None and self.press is not None:
            # A click: no drag began, nothing happens (only Hide / Show fold a card)
            frame, at = self.press
            if (pos - at).manhattanLength() < QApplication.startDragDistance() or not self.movable(frame):
                self.press = None
                self.pending = None
                return
        self._handle_pending()                              # a quick drag that hasn't started yet: start it now
        self.press = None
        if self.dragging is not None:
            self._finish(pos)

    def _handle_pending(self) -> None:
        pos, self.pending = self.pending, None
        if pos is None or self.press is None:
            return
        self.last_handled = time.perf_counter()
        if self.dragging is None:
            frame, at = self.press
            if not self.movable(frame) or (pos - at).manhattanLength() < QApplication.startDragDistance():
                return
            self._start(frame, at)
            if self.dragging is None:
                return
        self._track(pos)

    # ---- the drag ----------------------------------------------------------------------------------------

    def _start(self, frame: QFrame, press_global: QPointF) -> None:
        """The card leaves its column for the pointer: a see-through copy follows the pointer, and the card itself,
        faint, takes its place."""
        column = self._column_of_widget(frame)
        if column is None:
            return
        self.settle()
        # Each column's plan: its locked cards stay at its top, the others are free to move below them
        self.plans = {}
        for name in self.columns:
            fixed: list[QWidget] = []
            free: list[QWidget] = []
            for f in self.column_cards(name):
                if f is frame:
                    self.origin_slot = len(free)
                elif self.cards[f].fixed:
                    fixed.append(f)
                else:
                    free.append(f)
            self.plans[name] = (fixed, free)
        layout, widget, _area = self.columns[column]
        self.dragging = frame
        self.origin_column = self.spot_column = column
        self.spot_slot = self.origin_slot
        self.grab_offset = frame.mapFromGlobal(press_global.toPoint())
        shot = frame.grab()
        self.spot_picture.setPixmap(faded(shot, SPOT_OPACITY))
        self.spot_picture.setGeometry(0, 0, frame.width(), frame.height())
        window = frame.window()
        ghost = QLabel(window)
        ghost.setPixmap(faded(shot, GHOST_OPACITY))
        ghost.setFixedSize(frame.size())
        ghost.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.ghost = ghost
        at = layout.indexOf(frame)
        self.origin_stretch = layout.stretch(at)
        self.spot.setParent(widget)
        self.spot.setFixedHeight(frame.height())
        layout.removeWidget(frame)
        layout.insertWidget(at, self.spot)
        self.spot.show()
        if self.grabber is None or self.grabber.parentWidget() is not window:
            if self.grabber is not None:
                self.grabber.deleteLater()
            self.grabber = QWidget(window)
            self.grabber.setObjectName("cardGrabber")
            self.grabber.setFixedSize(1, 1)
            self.grabber.setMouseTracking(True)        # moves without the button too: they show a release was missed
            self.grabber.installEventFilter(self)
        self.grabber.move(0, 0)
        self.grabber.show()
        self.grabber.raise_()
        self.grabber.grabMouse()                        # before the card hides: from now on every move and the
        frame.hide()                                    # release come here, wherever the pointer is
        layout.activate()
        ghost.move(window.mapFromGlobal(press_global.toPoint()) - self.grab_offset)
        ghost.show()
        ghost.raise_()
        QApplication.setOverrideCursor(Qt.CursorShape.ClosedHandCursor)
        self.scroll_timer.start()

    def _slot(self, column: str, y: int) -> int:
        """The place among the column's free cards for a pointer at height y of the column: in front of the first
        one whose middle is below y (where the layout has it, not where it is in the middle of sliding)."""
        layout = self.columns[column][0]
        free = self.plans[column][1]
        for i, c in enumerate(free):
            shown = c.isVisible() or c in self.slides               # a sliding card is hidden behind its picture
            if shown and y < layout.itemAt(layout.indexOf(c)).geometry().center().y():
                return i
        return len(free)

    def _track(self, global_pos: QPointF) -> None:
        self.last_global = global_pos
        g = global_pos.toPoint()
        if self.ghost is not None:
            self.ghost.move(self.ghost.parentWidget().mapFromGlobal(g) - self.grab_offset)
        for name, (_layout, widget, area) in self.columns.items():
            if area.isVisible() and area.rect().contains(area.mapFromGlobal(g)):
                self._put_spot(name, self._slot(name, widget.mapFromGlobal(g).y()))
                return
        self._put_spot(self.origin_column, self.origin_slot)        # outside the columns: back where it came from

    def _put_spot(self, column: str, index: int) -> None:
        """Move the place where the card lands; the cards it passes slide up or down to make room."""
        if column == self.spot_column and index == self.spot_slot:
            return
        touched = [self.spot_column] + ([column] if column != self.spot_column else [])
        before = {f: self._shown_at(f) for c in touched for f in self.column_cards(c)}
        self.columns[self.spot_column][0].removeWidget(self.spot)
        self.spot_column, self.spot_slot = column, index
        for c in touched:
            fixed, free = self.plans[c]
            free = list(free)
            if c == column:
                free.insert(index, self.spot)
            self._place(c, fixed + free)
        self.spot.show()
        for c in touched:
            self.columns[c][0].activate()                           # every card gets its new place at once ...
        self._slide_from(before)                                    # ... and is slid there from where it was

    def _slide_from(self, before: dict[QWidget, QPoint], slower: dict[QWidget, int] | None = None) -> None:
        """Slide every card from where it was to where its column has it now, if that changed (in SLIDE_MS, or the
        time given for it)."""
        for card, was in before.items():
            if card.isHidden() and card not in self.slides:
                continue
            c = self._column_of_widget(card)
            if c is None:
                continue
            layout = self.columns[c][0]
            now = layout.itemAt(layout.indexOf(card)).geometry().topLeft()
            if now != was:
                self._slide(card, was, now, (slower or {}).get(card, SLIDE_MS))

    def _shown_at(self, card: QWidget) -> QPoint:
        """Where a card shows: its picture's place while it slides, otherwise its own."""
        running = self.slides.get(card)
        return running[1].pos() if running is not None else card.pos()

    def _slide(self, card: QWidget, start: QPoint, end: QPoint, ms: int = SLIDE_MS) -> None:
        """Slide a picture of the card from start to end; the card itself waits at end, hidden (its room kept), and
        shows again when the picture arrives. Moving the live card would draw everything in it (tables, the
        activity log, styled text) again at every step of the slide."""
        if SLIDE_MS <= 0:
            return
        running = self.slides.get(card)
        if running is not None:                             # already sliding: its picture turns to the new place
            anim, stand_in, _policy = running
            anim.stop()
            anim.setStartValue(stand_in.pos())
            anim.setEndValue(end)
            anim.start()
            return
        stand_in = QLabel(card.parentWidget())
        stand_in.setPixmap(card.grab())
        stand_in.setFixedSize(card.size())
        stand_in.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        stand_in.move(start)
        stand_in.show()
        stand_in.raise_()
        policy = card.sizePolicy()
        keep = QSizePolicy(policy)
        keep.setRetainSizeWhenHidden(True)                  # hidden, it keeps its room in the column
        card.setSizePolicy(keep)
        card.hide()
        anim = QPropertyAnimation(stand_in, b"pos", self)
        anim.setDuration(ms)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.setStartValue(start)
        anim.setEndValue(end)
        anim.finished.connect(lambda c=card: self._end_slide(c))
        self.slides[card] = (anim, stand_in, policy)
        anim.start()

    def _end_slide(self, card: QWidget) -> None:
        running = self.slides.pop(card, None)
        if running is None:
            return
        anim, stand_in, policy = running
        anim.stop()
        anim.deleteLater()
        card.setSizePolicy(policy)
        card.show()
        stand_in.hide()
        stand_in.deleteLater()

    def settle(self) -> None:
        """Every slide ends at once (before the layout is changed some other way)."""
        for card in list(self.slides):
            self._end_slide(card)

    def _finish(self, global_pos: QPointF) -> None:
        """Let go: the card takes its place (where it came from when let go outside the columns), sliding there from
        where its copy was."""
        self._track(global_pos)
        self.scroll_timer.stop()
        frame, self.dragging = self.dragging, None
        column = self.spot_column
        layout, widget, _area = self.columns[column]
        at = layout.indexOf(self.spot)
        from_here = (widget.mapFromGlobal(self.ghost.mapToGlobal(QPoint(0, 0))) if self.ghost is not None
                     else frame.pos())
        if self.grabber is not None:
            self.grabber.releaseMouse()
            self.grabber.hide()
        layout.removeWidget(self.spot)
        self.spot.hide()
        if frame.parentWidget() is not widget:
            frame.setParent(widget)
        # Back in its own column it keeps its share of the spare height; elsewhere the owner shares it out again
        layout.insertWidget(at, frame, self.origin_stretch if column == self.origin_column else 0)
        frame.show()
        layout.activate()
        self._slide(frame, from_here, layout.itemAt(at).geometry().topLeft())
        if self.ghost is not None:
            self.ghost.hide()
            self.ghost.deleteLater()
            self.ghost = None
        QApplication.restoreOverrideCursor()
        moved = column != self.origin_column or self.spot_slot != self.origin_slot
        self.spot_column, self.spot_slot = "", -1
        self.plans = {}
        if moved:
            self.moved.emit()

    def _auto_scroll(self) -> None:
        if self.dragging is None:
            return
        for _layout, _widget, area in self.columns.values():
            if not isinstance(area, QAbstractScrollArea) or not area.isVisible():
                continue
            p = area.mapFromGlobal(self.last_global.toPoint())
            if p.x() < 0 or p.x() >= area.width():
                continue
            step = -SCROLL_STEP if p.y() < SCROLL_EDGE else SCROLL_STEP if p.y() > area.height() - SCROLL_EDGE else 0
            if step == 0:
                continue
            bar = area.verticalScrollBar()
            was = bar.value()
            bar.setValue(was + step)
            if bar.value() != was:
                self._track(self.last_global)


class CardLock(QAbstractButton):
    """A card's padlock, left of its Hide/Show link: open and muted while the card can be dragged, shut and in the
    accent color while it is locked on its own, shut and greyed while Lock Cards keeps every card still. Drawn in
    the theme's colors (from the palette), so a theme change repaints it."""

    OPEN = "<rect x='5' y='11' width='14' height='9.5' rx='2'/><path d='M8 11V8a4 4 0 017.6-1.7'/>"
    SHUT = "<rect x='5' y='11' width='14' height='9.5' rx='2'/><path d='M8 11V8a4 4 0 018 0v3'/>"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("cardLock")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)      # repainted when the pointer comes and goes
        self.setFixedSize(20, 20)
        self.all = False                                    # Lock Cards is on

    def paintEvent(self, _event) -> None:
        shut = self.isChecked() or self.all
        color = self.palette().color(QPalette.ColorRole.PlaceholderText)            # the theme's muted text
        if (self.isChecked() and not self.all) or (self.isEnabled() and self.underMouse()):
            color = self.palette().color(QPalette.ColorRole.Highlight)              # its accent
        svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='2' "
               "stroke-linecap='round' stroke-linejoin='round'>{s}</svg>").format(c=color.name(),
                                                                                    s=self.SHUT if shut else self.OPEN)
        renderer = QSvgRenderer(svg.encode())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(0.7)
        s = 16
        renderer.render(painter, QRectF((self.width() - s) / 2, (self.height() - s) / 2, s, s))
        painter.end()


class PanelEdge(QWidget):
    """A panel's edge, dragged to make the panel wider or narrower: a strip with the resize pointer, drawn as
    nothing, in the gap beside the panel (side "right": its right edge; "left": its left edge), above the
    neighbours. While it's dragged, moving(width) gets the width asked for (at most about 60 times a second, the
    newest one); on release, done(width). A double-click asks for the usual width (reset); so does a right-click's
    Reset Panel Width."""

    def __init__(self, panel: QWidget, width: int, side: str = "right", test_id: str = ""):
        super().__init__(panel.parentWidget())
        self.panel = panel
        self.strip = width
        self.side = side
        self.moving: Callable[[int], None] | None = None
        self.done: Callable[[int], None] | None = None
        self.reset: Callable[[], None] | None = None
        self.setObjectName(test_id or "panelEdge")
        self.setCursor(Qt.CursorShape.SizeHorCursor)
        self.setToolTip(T("Drag to make the panel wider or narrower; double-click for its usual width"))
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.start_x = 0.0
        self.start_width = 0
        self.dragging = False
        self.pending = -1
        self.last_sent = 0.0
        self.move_timer = QTimer(self)
        self.move_timer.setSingleShot(True)
        self.move_timer.setInterval(16)
        self.move_timer.timeout.connect(self._send_pending)
        panel.installEventFilter(self)
        if self.parentWidget() is not None:
            self.parentWidget().installEventFilter(self)
        self.place()

    def place(self) -> None:
        r = self.panel.geometry()
        x = r.right() + 1 if self.side == "right" else r.left() - self.strip
        self.setGeometry(x, r.top(), self.strip, r.height())
        self.setVisible(self.panel.isVisibleTo(self.parentWidget()))
        self.raise_()

    def eventFilter(self, obj, event) -> bool:
        t = event.type()
        if obj is self.panel and t in (QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show, QEvent.Type.Hide):
            self.place()
        elif obj is self.parentWidget() and t == QEvent.Type.ChildAdded:
            self.raise_()                                   # a widget added later goes on top otherwise
        return False

    def width_at(self, x: float) -> int:
        dx = int(x - self.start_x)
        return self.start_width + (dx if self.side == "right" else -dx)

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self.start_x = event.globalPosition().x()
        self.start_width = self.panel.width()
        self.dragging = True

    def mouseMoveEvent(self, event) -> None:
        if not self.dragging:
            return
        # Each width lays the page out again: only the newest counts, about 60 times a second
        self.pending = self.width_at(event.globalPosition().x())
        if time.perf_counter() - self.last_sent >= 0.016:
            self.move_timer.stop()
            self._send_pending()
        elif not self.move_timer.isActive():
            self.move_timer.start()

    def _send_pending(self) -> None:
        if self.pending < 0:
            return
        w, self.pending = self.pending, -1
        self.last_sent = time.perf_counter()
        if self.moving is not None:
            self.moving(w)

    def mouseReleaseEvent(self, event) -> None:
        if not self.dragging or event.button() != Qt.MouseButton.LeftButton:
            return
        self.dragging = False
        self.move_timer.stop()
        self.pending = -1
        if self.done is not None:
            self.done(self.width_at(event.globalPosition().x()))

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self.dragging = False
        self.move_timer.stop()
        self.pending = -1
        if self.reset is not None:
            self.reset()

    def menu(self) -> QMenu:
        """The right-click menu (tests read it without opening it)."""
        m = QMenu(self)
        m.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        act = m.addAction(T("Reset Panel Width"))
        act.setObjectName("panelResetWidth")
        act.triggered.connect(lambda: self.reset() if self.reset is not None else None)
        return m

    def contextMenuEvent(self, event) -> None:
        self.menu().popup(event.globalPos())
