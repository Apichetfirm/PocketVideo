"""Small, native-style icon system for a readable PocketVideo desktop UI.

All action icons are outline glyphs drawn with QPainter in one visual family,
so they stay crisp at any DPI, follow the theme colour, and need no emoji
font, icon font or third-party icon pack. The program mark is an original geometric drawing.
"""
from __future__ import annotations

import weakref

from PySide6 import QtCore, QtGui, QtWidgets


# Semantic name -> glyph drawn below. Kept as a public map so callers and tests
# can enumerate the supported names.
ICON_MAP: dict[str, str] = {
    "dashboard": "grid", "convert": "compress", "queue": "list",
    "history": "clock", "settings": "sliders", "file": "file",
    "add": "file_plus", "folder": "folder", "remove": "trash",
    "preview": "play", "play": "play", "pause": "pause", "resume": "play",
    "cancel": "stop", "retry": "retry", "save": "save", "columns": "columns",
    "theme": "moon", "compare": "compare", "more": "dots",
}

_ICON_COLOR = "#A1A1AA"
_ASSIGNED: "weakref.WeakKeyDictionary[QtWidgets.QAbstractButton, tuple[str, int]]" = weakref.WeakKeyDictionary()


def set_icon_color(color: str) -> None:
    """Set the stroke colour used for every line icon (theme-aware)."""
    global _ICON_COLOR
    _ICON_COLOR = color


def _pen(color: QtGui.QColor, width: float = 1.7) -> QtGui.QPen:
    pen = QtGui.QPen(color, width)
    pen.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(QtCore.Qt.PenJoinStyle.RoundJoin)
    return pen


def _draw_glyph(p: QtGui.QPainter, glyph: str, color: QtGui.QColor) -> None:
    """Draw a 24x24 outline glyph (1.7px stroke, rounded) — one visual family."""
    P = QtCore.QPointF
    R = QtCore.QRectF
    p.setPen(_pen(color))
    p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
    path = QtGui.QPainterPath()
    if glyph == "grid":
        for x, y in ((4, 4), (13.5, 4), (4, 13.5), (13.5, 13.5)):
            p.drawRoundedRect(R(x, y, 6.5, 6.5), 1.8, 1.8)
    elif glyph == "list":
        for y in (6.5, 12, 17.5):
            p.drawLine(P(9, y), P(20, y))
            p.drawPoint(P(4.8, y))
    elif glyph == "clock":
        p.drawEllipse(R(3.5, 3.5, 17, 17))
        p.drawPolyline([P(12, 7.5), P(12, 12), P(15, 14)])
    elif glyph == "sliders":
        for y, k in ((7, 15), (12, 8), (17, 13)):
            p.drawLine(P(4, y), P(20, y))
            p.setBrush(color); p.drawEllipse(P(k, y), 1.9, 1.9); p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
    elif glyph in ("file", "file_plus"):
        path.moveTo(6, 3.5); path.lineTo(14, 3.5); path.lineTo(18.5, 8); path.lineTo(18.5, 20.5)
        path.lineTo(6, 20.5); path.closeSubpath(); p.drawPath(path)
        p.drawPolyline([P(13.5, 3.8), P(13.5, 8.5), P(18.2, 8.5)])
        if glyph == "file_plus":
            p.drawLine(P(12.2, 11.5), P(12.2, 17)); p.drawLine(P(9.5, 14.2), P(15, 14.2))
    elif glyph == "folder":
        path.moveTo(3.5, 7); path.quadTo(3.5, 5, 5.5, 5); path.lineTo(9.5, 5); path.lineTo(11.5, 7.5)
        path.lineTo(18.5, 7.5); path.quadTo(20.5, 7.5, 20.5, 9.5); path.lineTo(20.5, 17.5)
        path.quadTo(20.5, 19.5, 18.5, 19.5); path.lineTo(5.5, 19.5); path.quadTo(3.5, 19.5, 3.5, 17.5)
        path.closeSubpath(); p.drawPath(path)
    elif glyph == "trash":
        p.drawLine(P(4.5, 7), P(19.5, 7)); p.drawPolyline([P(9.5, 7), P(10, 4.5), P(14, 4.5), P(14.5, 7)])
        path.moveTo(6.5, 7); path.lineTo(7.5, 20); path.lineTo(16.5, 20); path.lineTo(17.5, 7); p.drawPath(path)
        p.drawLine(P(10.5, 10.5), P(10.5, 16.5)); p.drawLine(P(13.5, 10.5), P(13.5, 16.5))
    elif glyph == "play":
        path.moveTo(8, 5.5); path.lineTo(18.5, 12); path.lineTo(8, 18.5); path.closeSubpath(); p.drawPath(path)
    elif glyph == "pause":
        p.drawRoundedRect(R(7, 5.5, 3.2, 13), 1, 1); p.drawRoundedRect(R(13.8, 5.5, 3.2, 13), 1, 1)
    elif glyph == "stop":
        p.drawRoundedRect(R(6, 6, 12, 12), 2.5, 2.5)
    elif glyph == "retry":
        p.drawArc(R(4.5, 4.5, 15, 15), 60 * 16, 290 * 16)
        p.drawPolyline([P(16.5, 3.8), P(16.2, 7.6), P(12.4, 7.4)])
    elif glyph == "save":
        path.moveTo(5, 4.5); path.lineTo(16, 4.5); path.lineTo(19.5, 8); path.lineTo(19.5, 19.5)
        path.lineTo(5, 19.5); path.closeSubpath(); p.drawPath(path)
        p.drawRect(R(8.5, 13, 7, 6.5)); p.drawLine(P(8.5, 4.8), P(8.5, 8.5)); p.drawLine(P(8.5, 8.5), P(14, 8.5))
    elif glyph == "columns":
        p.drawRoundedRect(R(3.5, 5, 17, 14), 2, 2); p.drawLine(P(9.3, 5), P(9.3, 19)); p.drawLine(P(14.7, 5), P(14.7, 19))
    elif glyph == "moon":
        path.moveTo(19, 14.5); path.arcTo(R(4, 4, 16, 16), -20, -250)
        path.quadTo(10, 12, 19, 14.5); p.drawPath(path)
    elif glyph == "compare":
        p.drawRoundedRect(R(3.5, 5, 17, 14), 2, 2); p.drawLine(P(12, 3.5), P(12, 20.5))
        p.drawPolyline([P(7, 10), P(9, 12), P(7, 14)]); p.drawPolyline([P(17, 10), P(15, 12), P(17, 14)])
    elif glyph == "compress":
        p.drawPolyline([P(4, 9), P(9, 9), P(9, 4)]); p.drawPolyline([P(20, 15), P(15, 15), P(15, 20)])
        p.drawLine(P(4, 4), P(9, 9)); p.drawLine(P(20, 20), P(15, 15))
    elif glyph == "dots":
        p.setBrush(color)
        for x in (6, 12, 18):
            p.drawEllipse(P(x, 12), 1.5, 1.5)
    else:
        p.drawRoundedRect(R(5, 5, 14, 14), 3, 3)


def line_icon(name: str, color: str | None = None, size: int = 24) -> QtGui.QIcon:
    """Render a crisp outline icon for a semantic name at 1x/2x/3x DPI."""
    glyph = ICON_MAP.get(name, name)
    qcolor = QtGui.QColor(color or _ICON_COLOR)
    result = QtGui.QIcon()
    for scale in (1, 2, 3):
        pm = QtGui.QPixmap(size * scale, size * scale)
        pm.fill(QtCore.Qt.GlobalColor.transparent)
        pm.setDevicePixelRatio(scale)
        painter = QtGui.QPainter(pm)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        painter.scale(size / 24.0, size / 24.0)
        _draw_glyph(painter, glyph, qcolor)
        painter.end()
        result.addPixmap(pm)
    return result


def icon(name: str, widget: QtWidgets.QWidget | None = None) -> QtGui.QIcon:
    """Semantic outline icon in the current theme colour (no fonts/plugins/network)."""
    return line_icon(name)


def assign(
    widget: QtWidgets.QAbstractButton,
    name: str,
    *,
    tooltip: str | None = None,
    size: int = 18,
) -> None:
    widget.setIcon(line_icon(name, size=size))
    widget.setIconSize(QtCore.QSize(size, size))
    _ASSIGNED[widget] = (name, size)
    if tooltip:
        widget.setToolTip(tooltip)


def refresh_icons(color: str) -> None:
    """Re-tint every assigned icon after a theme change."""
    set_icon_color(color)
    for widget, (name, size) in list(_ASSIGNED.items()):
        try:
            widget.setIcon(line_icon(name, size=size))
        except RuntimeError:  # underlying C++ object already deleted
            pass


def app_icon(size: int = 256) -> QtGui.QIcon:
    """Draw an original pocket/play mark directly with Qt (no SVG plugin)."""
    size = max(24, int(size))
    image = QtGui.QPixmap(size, size)
    image.fill(QtCore.Qt.GlobalColor.transparent)
    p = QtGui.QPainter(image)
    p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
    p.scale(size / 100.0, size / 100.0)
    # Graphite Gold mark (same geometry as packaging/generate_icons.py):
    # graphite tile, solid gold screen, play triangle cut out of the screen.
    bg = QtGui.QLinearGradient(0, 4, 0, 96)
    bg.setColorAt(0, QtGui.QColor("#26262A"))
    bg.setColorAt(1, QtGui.QColor("#0E0E10"))
    p.setPen(QtCore.Qt.PenStyle.NoPen)
    p.setBrush(bg)
    p.drawRoundedRect(QtCore.QRectF(4, 4, 92, 92), 24, 24)
    screen = QtGui.QPainterPath()
    screen.addRoundedRect(QtCore.QRectF(20, 24, 60, 52), 12, 12)
    play = QtGui.QPainterPath()
    play.addPolygon(QtGui.QPolygonF([
        QtCore.QPointF(43, 35), QtCore.QPointF(43, 65), QtCore.QPointF(67, 50),
    ]))
    play.closeSubpath()
    gold = QtGui.QLinearGradient(0, 24, 0, 76)
    gold.setColorAt(0, QtGui.QColor("#E2C078"))
    gold.setColorAt(1, QtGui.QColor("#B0843E"))
    p.setBrush(gold)
    p.drawPath(screen.subtracted(play))
    p.end()
    return QtGui.QIcon(image)


def decorate_main_window(window: QtWidgets.QMainWindow) -> None:
    """Apply meaningful, small icons without changing button text or signals."""
    window.setWindowIcon(app_icon())
    groups = {
        "dashboard": ("btn_nav_dashboard",),
        "convert": ("btn_nav_convert",),
        "queue": ("btn_nav_queue",),
        "history": ("btn_nav_history",),
        "settings": ("btn_nav_settings",),
        "file": ("btn_add_files",),
        "folder": ("btn_add_folder", "btn_browse_out"),
        "remove": ("btn_clear", "btn_cancel_all"),
        "preview": ("btn_inspect", "btn_start_convert"),
        "play": ("btn_start_compress",),
        "pause": ("btn_pause_job",),
        "resume": ("btn_resume_job",),
        "cancel": ("btn_cancel_job",),
        "retry": ("btn_retry_failed",),
        "save": ("btn_save_out_default",),
        "columns": ("queue_columns_btn",),
        "theme": ("theme_btn",),
        "compare": ("btn_toggle_advanced",),
    }
    if getattr(window, "queue_columns_btn", None):
        window.queue_columns_btn.setToolButtonStyle(
            QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
    for semantic, attrs in groups.items():
        for attr in attrs:
            widget = getattr(window, attr, None)
            if widget is not None and isinstance(widget, QtWidgets.QAbstractButton):
                assign(widget, semantic)
    for attr, semantic in (
        ("btn_add_files", "add"),
        ("btn_add_folder", "folder"),
        ("btn_clear", "remove"),
        ("btn_inspect", "compare"),
    ):
        widget = getattr(getattr(window, "drop_zone", None), attr, None)
        if widget is not None:
            assign(widget, semantic)
