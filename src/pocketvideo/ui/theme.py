"""Calm, low-contrast QSS design system for PocketVideo ("Graphite Gold").

Warm graphite surfaces with a single champagne-gold accent; the light variant
uses warm paper tones. Chosen by Firm on 2026-12-01 from three candidates.
Palettes live in ``DESIGNS`` so another direction can be added later and
previewed with the ``POCKETVIDEO_DESIGN`` environment variable.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ThemePalette:
    name: str
    bg_primary: str        # page background
    bg_secondary: str      # inputs, secondary buttons, sidebar
    bg_card: str           # cards / panels
    bg_card_selected: str  # selected row / active tab / hover surface
    border_subtle: str
    border_accent: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent_primary: str
    accent_hover: str
    success: str
    warning: str
    danger: str
    on_accent: str = "#FFFFFF"   # text on accent-filled buttons
    icon: str = "#A1A1AA"        # stroke colour of line icons


DESIGNS: dict[str, dict[str, ThemePalette]] = {
    "graphite": {
        "dark": ThemePalette(
            name="dark", bg_primary="#121214", bg_secondary="#1A1A1D",
            bg_card="#18181B", bg_card_selected="#25231F",
            border_subtle="#2A2A2E", border_accent="#C9A35B",
            text_primary="#F4F4F5", text_secondary="#B4B4BB", text_muted="#7A7A83",
            accent_primary="#C9A35B", accent_hover="#D8B573",
            success="#6FBF8E", warning="#D9A441", danger="#E5735F",
            on_accent="#1B1408", icon="#A8A29E",
        ),
        "light": ThemePalette(
            name="light", bg_primary="#F7F6F3", bg_secondary="#EFEDE8",
            bg_card="#FFFFFF", bg_card_selected="#F3EBDD",
            border_subtle="#E4E1DA", border_accent="#9C7A35",
            text_primary="#1C1917", text_secondary="#57534E", text_muted="#8A847C",
            accent_primary="#9C7A35", accent_hover="#86672A",
            success="#2F7D55", warning="#B7791F", danger="#B4432F",
            on_accent="#1B1408", icon="#78716C",
        ),
    },
}

DEFAULT_DESIGN = "graphite"


def active_design() -> str:
    name = os.environ.get("POCKETVIDEO_DESIGN", DEFAULT_DESIGN).strip().lower()
    return name if name in DESIGNS else DEFAULT_DESIGN


def palette(theme_name: str = "dark", design: str | None = None) -> ThemePalette:
    variants = DESIGNS[design or active_design()]
    return variants["light" if theme_name == "light" else "dark"]


# Backwards-compatible names used elsewhere in the UI.
DARK_PALETTE = palette("dark")
LIGHT_PALETTE = palette("light")


def build_stylesheet(theme_name: str = "dark", design: str | None = None) -> str:
    """Generate the Qt Style Sheet (QSS) for a theme ('dark' or 'light')."""
    p = palette(theme_name, design)
    font = '"Leelawadee UI", "Segoe UI Variable Text", "Segoe UI", "Tahoma", sans-serif'
    on_selected = "#71551F" if p.name == "light" else p.accent_primary
    start_hover = "#B18C45" if p.name == "light" else p.accent_hover
    return f"""
    /* Scope opaque surfaces to real page containers. Qt 6 renders every
       QLabel as a tiny opaque rectangle if background-color is assigned to
       all QWidgets. */
    QMainWindow, QWidget#RootContainer, QStackedWidget, QScrollArea,
    QWidget#DashboardPage, QDialog#DashboardOptions, QScrollArea > QWidget > QWidget {{
        background-color: {p.bg_primary};
        color: {p.text_primary};
        font-family: {font};
        font-size: 13px;
    }}
    QLabel {{
        background-color: transparent;
        color: {p.text_primary};
        font-family: {font};
    }}
    QScrollArea {{ border: none; }}
    QScrollBar:vertical {{
        background: transparent; width: 10px; margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {p.border_subtle}; border-radius: 4px; min-height: 32px;
    }}
    QScrollBar::handle:vertical:hover {{ background: {p.text_muted}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    QScrollBar:horizontal {{
        background: transparent; height: 10px; margin: 2px;
    }}
    QScrollBar::handle:horizontal {{
        background: {p.border_subtle}; border-radius: 4px; min-width: 32px;
    }}
    QGraphicsView {{
        background-color: {p.bg_card};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
    }}
    QLabel#SavingsQuote {{
        color: {p.accent_primary};
        font-size: 15px;
        font-weight: 600;
    }}
    QToolTip {{
        background-color: {p.bg_card};
        color: {p.text_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 6px;
        padding: 6px 8px;
    }}

    /* Tabs read as a quiet segmented control, not boxed folder tabs. */
    QTabWidget::pane {{
        border: none;
        border-top: 1px solid {p.border_subtle};
        background-color: transparent;
        top: -1px;
    }}
    QTabBar::tab {{
        background-color: transparent;
        color: {p.text_muted};
        border: none;
        border-bottom: 2px solid transparent;
        padding: 8px 14px;
        margin-right: 6px;
        min-width: 96px;
        font-weight: 600;
    }}
    QTabBar::tab:hover {{ color: {p.text_secondary}; }}
    QTabBar::tab:selected {{
        color: {p.text_primary};
        border-bottom: 2px solid {p.accent_primary};
    }}

    /* Tables: row separators only, no full grid. */
    QTableWidget, QTableView {{
        background-color: {p.bg_card};
        alternate-background-color: {p.bg_card};
        color: {p.text_primary};
        gridline-color: transparent;
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
        selection-background-color: {p.bg_card_selected};
        selection-color: {p.text_primary};
        outline: 0;
    }}
    QTableView::item {{
        padding: 6px 10px;
        border-bottom: 1px solid {p.border_subtle};
    }}
    QTableView::item:selected {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QHeaderView {{ background-color: transparent; }}
    QHeaderView::section {{
        background-color: {p.bg_card};
        color: {p.text_muted};
        border: none;
        border-bottom: 1px solid {p.border_subtle};
        padding: 8px 10px;
        font-size: 12px;
        font-weight: 600;
    }}
    QTableCornerButton::section {{ background: {p.bg_card}; border: none; }}

    QCheckBox {{ color: {p.text_secondary}; spacing: 8px; }}
    QCheckBox::indicator {{
        width: 16px; height: 16px;
        border: 1.5px solid {p.text_muted};
        border-radius: 5px;
        background: transparent;
    }}
    QCheckBox::indicator:hover {{ border-color: {p.accent_primary}; }}
    QCheckBox::indicator:checked {{
        background: {p.accent_primary};
        border-color: {p.accent_primary};
    }}

    QFrame#SidebarFrame {{
        background-color: {p.bg_secondary};
        border: none;
        border-right: 1px solid {p.border_subtle};
    }}
    QFrame#CardFrame {{
        background-color: {p.bg_card};
        border: 1px solid {p.border_subtle};
        border-radius: 14px;
    }}
    QFrame#DashboardCard {{
        background-color: {p.bg_card};
        border: 1px solid {p.border_subtle};
        border-radius: 14px;
    }}
    QFrame#DropZoneFrame, QLabel#DashboardDropStrip {{
        border: 1px dashed {p.text_muted};
        border-radius: 10px;
        color: {p.text_secondary};
        font-size: 12px;
    }}
    QFrame#DashboardSegments {{
        background-color: {p.bg_card};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
    }}
    QPushButton#OperationSegment {{
        background-color: transparent;
        border: 1px solid transparent;
        color: {p.text_secondary};
        border-radius: 7px;
        padding: 6px 14px;
    }}
    QPushButton#CompatibilityChip {{
        background-color: {p.bg_primary};
        color: {p.text_secondary};
        padding: 6px 11px;
    }}
    QPushButton#OperationSegment:hover, QPushButton#CompatibilityChip:hover {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QPushButton#OperationSegment:checked, QPushButton#CompatibilityChip:checked {{
        background-color: {p.bg_card_selected};
        border: 1px solid {p.border_accent};
        color: {on_selected};
    }}
    QFrame#PresetRow {{
        background-color: {p.bg_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
    }}
    QFrame#PresetRow[selected="true"], QFrame#PresetRow:hover {{
        background-color: {p.bg_card_selected};
        border-color: {p.border_accent};
    }}
    QPushButton#PresetChoice {{
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 0;
        min-height: 32px;
    }}
    QLabel#DashboardCaption {{
        color: {p.text_secondary};
        font-size: 12px;
    }}
    QLabel#DashboardCaption[compact="true"] {{ font-size: 11px; }}
    QLabel#PresetRecommendation {{
        color: {on_selected};
        font-size: 11px;
        font-weight: 600;
    }}
    QLabel#FileListTitle, QLabel#FileRowTitle, QLabel#PresetTitle {{
        font-size: 13px;
        font-weight: 700;
    }}
    QLabel#FileListTitle {{ font-size: 14px; }}
    QLabel#FileThumbnail {{
        border-radius: 6px;
        background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {p.border_subtle}, stop:1 {p.bg_secondary});
    }}
    QTableWidget#ImportedFileList {{
        background-color: {p.bg_card};
        border: none;
        border-radius: 0;
    }}
    QTableWidget#ImportedFileList::item {{
        padding: 0;
        border-bottom: 1px solid {p.border_subtle};
    }}
    QScrollArea#DashboardWarnings {{ border: none; }}
    QPushButton#DashboardGhost {{
        background-color: transparent;
        border: 1px solid transparent;
        color: {p.text_secondary};
        padding: 5px 9px;
    }}
    QPushButton#DashboardGhost:hover {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QPushButton#DashboardGhost:disabled {{ color: {p.text_muted}; }}
    QPushButton#OperationSegment:focus, QPushButton#CompatibilityChip:focus,
    QPushButton#PresetChoice:focus, QPushButton#DashboardGhost:focus {{
        border-color: {p.accent_primary};
    }}

    QLabel#HeadingLabel {{
        font-size: 17px;
        font-weight: 700;
        color: {p.text_primary};
    }}
    QLabel#SubheadingLabel {{
        font-size: 13px;
        color: {p.text_secondary};
    }}
    QLabel#MutedLabel {{
        font-size: 12px;
        color: {p.text_muted};
    }}
    QLabel#WarningBanner {{
        background-color: {p.bg_card};
        border: 1px solid {p.border_subtle};
        border-left: 3px solid {p.warning};
        color: {p.text_primary};
        padding: 10px 14px;
        border-radius: 8px;
    }}

    /* Buttons: quiet by default; one filled accent action per screen. */
    QPushButton {{
        background-color: {p.bg_secondary};
        color: {p.text_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 9px;
        padding: 8px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {p.bg_card_selected};
        border-color: {p.border_subtle};
    }}
    QPushButton:pressed {{ background-color: {p.border_subtle}; }}
    QPushButton:disabled, QToolButton:disabled {{
        color: {p.text_muted};
        background-color: {p.bg_secondary};
        border-color: {p.bg_secondary};
    }}
    QPushButton:focus, QToolButton:focus {{
        border: 1px solid {p.accent_primary};
    }}
    QToolButton {{
        background-color: transparent;
        color: {p.text_secondary};
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 5px 8px;
    }}
    QToolButton:hover {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QToolButton::menu-indicator {{ image: none; width: 0px; }}
    QMenu {{
        background-color: {p.bg_card};
        color: {p.text_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
        padding: 6px;
    }}
    QMenu::item {{ padding: 7px 18px 7px 10px; border-radius: 6px; }}
    QMenu::item:selected {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QMenu::separator {{ height: 1px; background: {p.border_subtle}; margin: 4px 6px; }}
    QSplitter::handle {{ background-color: {p.border_subtle}; width: 1px; }}

    QPushButton#PrimaryStartButton {{
        background-color: {p.accent_primary};
        color: {p.on_accent};
        border: none;
        border-radius: 12px;
        padding: 13px 24px;
        font-size: 15px;
        font-weight: 700;
    }}
    QPushButton#PrimaryStartButton:hover {{ background-color: {start_hover}; }}
    QPushButton#PrimaryStartButton:focus {{ border: 1px solid {p.text_primary}; }}
    QPushButton#PrimaryStartButton:disabled {{
        background-color: {p.bg_card_selected};
        color: {p.text_muted};
    }}

    /* Sidebar navigation: active item = soft surface + accent text. */
    QPushButton#NavButton {{
        text-align: left;
        padding: 10px 12px;
        border-radius: 9px;
        border: none;
        background-color: transparent;
        color: {p.text_secondary};
        font-weight: 600;
    }}
    QPushButton#NavButton:hover {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    QPushButton#NavButton[active="true"] {{
        background-color: {p.bg_card_selected};
        color: {on_selected};
    }}

    QComboBox, QLineEdit, QDoubleSpinBox, QSpinBox {{
        background-color: {p.bg_secondary};
        color: {p.text_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 9px;
        padding: 7px 10px;
        selection-background-color: {p.accent_primary};
        selection-color: {p.on_accent};
    }}
    QComboBox:hover, QLineEdit:hover {{ border-color: {p.text_muted}; }}
    QComboBox:focus, QLineEdit:focus {{ border-color: {p.accent_primary}; }}
    QLineEdit#DashboardPath {{ font-size: 12px; padding-left: 8px; padding-right: 8px; }}
    QComboBox QAbstractItemView {{
        background-color: {p.bg_card};
        color: {p.text_primary};
        border: 1px solid {p.border_subtle};
        border-radius: 8px;
        selection-background-color: {p.bg_card_selected};
        selection-color: {p.text_primary};
        padding: 4px;
    }}
    QProgressBar {{
        background-color: {p.bg_secondary};
        border: none;
        border-radius: 6px;
        text-align: center;
        color: {p.text_primary};
        font-weight: 600;
        min-height: 12px;
    }}
    QProgressBar::chunk {{
        background-color: {p.accent_primary};
        border-radius: 6px;
    }}

    QLabel#PageTitle {{
        font-size: 20px;
        font-weight: 700;
        color: {p.text_primary};
        padding-bottom: 2px;
    }}
    QPushButton#GhostButton {{
        background-color: transparent;
        border: 1px solid transparent;
        color: {p.text_secondary};
        font-weight: 600;
        padding: 8px 12px;
    }}
    QPushButton#GhostButton:hover {{
        background-color: {p.bg_card_selected};
        color: {p.text_primary};
    }}
    """
