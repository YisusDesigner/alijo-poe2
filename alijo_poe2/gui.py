"""Interfaz gráfica de Alijo PoE2 (PySide6) con estética PoB Redux."""

from __future__ import annotations

import html
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, QLockFile, QSize, QTimer
from PySide6.QtGui import QColor, QFont, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from .parser import parse_item
from .storage import StashStore, data_path
from .theme import COLORS, PLACEHOLDER_HTML, STYLESHEET, item_html, rarity_color, rarity_label
from .util import item_summary, item_title, mods_preview

_ICON_CANDIDATES = [
    Path.home()
    / ".local"
    / "share"
    / "icons"
    / "hicolor"
    / "scalable"
    / "apps"
    / "alijo-poe2.svg",
    Path(__file__).resolve().parent.parent / "assets" / "alijo-poe2.svg",
]
ICON_PATH = next((p for p in _ICON_CANDIDATES if p.exists()), _ICON_CANDIDATES[0])


def _panel(title: str | None = None) -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName("Panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(12, 11, 12, 12)
    layout.setSpacing(8)
    if title:
        label = QLabel(title.upper())
        label.setObjectName("PanelTitle")
        layout.addWidget(label)
    return frame, layout


def _transparent_mouse(widget: QWidget) -> None:
    widget.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
    for child in widget.findChildren(QWidget):
        child.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)


def _repolish(widget: QWidget) -> None:
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
    widget.update()


class MainWindow(QMainWindow):
    def __init__(self, store: StashStore):
        super().__init__()
        self.store = store
        self.current_tab: str | None = None
        self.capture_on = False
        self._ignore_clipboard = False
        self.last_clipboard_text = ""
        self.selected_item: dict[str, Any] | None = None

        self.setWindowTitle("Alijo PoE2")
        self.resize(1340, 850)
        self.setMinimumSize(1100, 680)
        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))

        self.clipboard = QApplication.clipboard()
        self.clipboard.dataChanged.connect(self._on_clipboard_changed)
        self.clip_timer = QTimer(self)
        self.clip_timer.setInterval(400)
        self.clip_timer.timeout.connect(self._poll_clipboard)
        self.clip_timer.start()
        self.last_clipboard_text = self.clipboard.text()

        self._build_ui()

        if not self.store.data["tabs"]:
            self.store.ensure_tab("Sin clasificar")
        self.refresh_tabs()
        self._update_header()

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ================= Cabecera
        header = QFrame()
        header.setObjectName("HeaderBar")
        header.setFixedHeight(60)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(18, 0, 18, 0)
        hl.setSpacing(10)

        icon_label = QLabel()
        icon_label.setStyleSheet("background: transparent;")
        if ICON_PATH.exists() and not QIcon(str(ICON_PATH)).pixmap(32, 32).isNull():
            icon_label.setPixmap(QIcon(str(ICON_PATH)).pixmap(32, 32))
        else:
            icon_label.setText("◆")
            icon_label.setStyleSheet(f"color: {COLORS['accent_bright']}; font-size: 22px;")
        hl.addWidget(icon_label)

        title_col = QVBoxLayout()
        title_col.setContentsMargins(0, 0, 0, 0)
        title_col.setSpacing(0)
        app_title = QLabel("ALIJO POE2")
        app_title.setObjectName("AppTitle")
        app_subtitle = QLabel("Path of Exile 2 · Alijo local")
        app_subtitle.setObjectName("AppSubtitle")
        title_col.addWidget(app_title)
        title_col.addWidget(app_subtitle)
        hl.addLayout(title_col)
        hl.addStretch(1)

        self.header_capture_pill = QLabel("● Captura apagada")
        self.header_capture_pill.setObjectName("Pill")
        self.header_capture_pill.setProperty("state", "off")
        hl.addWidget(self.header_capture_pill)
        self.header_stats_pill = QLabel("0 pestañas · 0 objetos")
        self.header_stats_pill.setObjectName("Pill")
        hl.addWidget(self.header_stats_pill)
        root_layout.addWidget(header)

        # ================= Cuerpo
        body = QWidget()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(14, 14, 14, 14)
        body_layout.setSpacing(0)
        root_layout.addWidget(body, 1)

        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.setChildrenCollapsible(False)
        main_splitter.setHandleWidth(10)
        body_layout.addWidget(main_splitter)

        # ---------------- Barra lateral izquierda
        left = QWidget()
        left.setMinimumWidth(286)
        left.setMaximumWidth(340)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        tabs_panel, tp_layout = _panel("Pestañas")
        tabs_head = QHBoxLayout()
        tabs_head.setSpacing(6)
        self.tabs_count_label = QLabel("0")
        self.tabs_count_label.setObjectName("CountBadge")
        tabs_head.addStretch(1)
        tabs_head.addWidget(self.tabs_count_label)
        tp_layout.addLayout(tabs_head)

        self.tabs_list = QListWidget()
        self.tabs_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tabs_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tabs_list.currentRowChanged.connect(self._on_tab_changed)
        tp_layout.addWidget(self.tabs_list, 1)

        tab_btns = QHBoxLayout()
        tab_btns.setSpacing(6)
        new_btn = QPushButton("+ Nueva")
        new_btn.setObjectName("SmallButton")
        new_btn.clicked.connect(self._new_tab)
        rename_btn = QPushButton("Renombrar")
        rename_btn.setObjectName("SmallButton")
        rename_btn.clicked.connect(self._rename_tab)
        delete_btn = QPushButton("Eliminar")
        delete_btn.setObjectName("SmallButton")
        delete_btn.setProperty("danger", True)
        delete_btn.clicked.connect(self._delete_tab)
        tab_btns.addWidget(new_btn)
        tab_btns.addWidget(rename_btn)
        tab_btns.addWidget(delete_btn)
        tp_layout.addLayout(tab_btns)

        clear_btn = QPushButton("Vaciar pestaña actual")
        clear_btn.setObjectName("LinkButton")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setToolTip(
            "Elimina todos los objetos guardados en la pestaña seleccionada "
            "(pide confirmación)."
        )
        clear_btn.clicked.connect(self._clear_tab)
        tp_layout.addWidget(clear_btn)
        left_layout.addWidget(tabs_panel, 1)

        capture_panel, cp_layout = _panel("Captura")
        self.capture_btn = QPushButton("▶  Iniciar captura")
        self.capture_btn.setObjectName("CaptureButton")
        self.capture_btn.setCheckable(True)
        self.capture_btn.setMinimumHeight(44)
        self.capture_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.capture_btn.toggled.connect(self._toggle_capture)
        cp_layout.addWidget(self.capture_btn)

        help_label = QLabel(
            "Elige una pestaña, activa la captura y, en el juego, pasa el ratón "
            "por un objeto del alijo y pulsa Ctrl+C."
        )
        help_label.setObjectName("Muted")
        help_label.setWordWrap(True)
        help_label.setStyleSheet("font-size: 11px;")
        cp_layout.addWidget(help_label)

        self.capture_status = QLabel(
            "Captura desactivada. Elige una pestaña y pulsa «Iniciar captura»."
        )
        self.capture_status.setObjectName("CaptureStatus")
        self.capture_status.setWordWrap(True)
        self.capture_status.setTextFormat(Qt.TextFormat.RichText)
        cp_layout.addWidget(self.capture_status)

        add_now_btn = QPushButton("Añadir portapapeles ahora")
        add_now_btn.setObjectName("SmallButton")
        add_now_btn.clicked.connect(self._add_clipboard_now)
        cp_layout.addWidget(add_now_btn)
        left_layout.addWidget(capture_panel)

        path_label = QLabel(f"Datos: {self.store.path}")
        path_label.setObjectName("Muted")
        path_label.setWordWrap(True)
        path_label.setStyleSheet("font-size: 10px; padding: 0 2px;")
        path_label.setToolTip(str(self.store.path))
        left_layout.addWidget(path_label)

        main_splitter.addWidget(left)

        # ---------------- Contenido principal
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)

        # Tarjetas de estadísticas
        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)
        self.stat_values: dict[str, QLabel] = {}
        for key, label in (
            ("total", "OBJETOS"),
            ("rare", "RAROS"),
            ("unique", "ÚNICOS"),
            ("currency", "MONEDAS"),
            ("corrupted", "CORRUPTOS"),
        ):
            card = QFrame()
            card.setObjectName("StatCard")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 9, 14, 10)
            cl.setSpacing(1)
            lab = QLabel(label)
            lab.setObjectName("StatLabel")
            val = QLabel("0")
            val.setObjectName("StatValue")
            cl.addWidget(lab)
            cl.addWidget(val)
            stats_row.addWidget(card, 1)
            self.stat_values[key] = val
        right_layout.addLayout(stats_row)

        # Splitter tabla / detalle
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        content_splitter.setChildrenCollapsible(False)
        content_splitter.setHandleWidth(10)
        right_layout.addWidget(content_splitter, 1)

        table_panel, tl_layout = _panel()
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar en el alijo…")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(lambda _=None: self.refresh_items())
        self.rarity_combo = QComboBox()
        self.rarity_combo.setMinimumWidth(125)
        self.rarity_combo.currentIndexChanged.connect(lambda _=None: self.refresh_items())
        self.class_combo = QComboBox()
        self.class_combo.setMinimumWidth(125)
        self.class_combo.currentIndexChanged.connect(lambda _=None: self.refresh_items())
        clear_filters_btn = QPushButton("Limpiar filtros")
        clear_filters_btn.setObjectName("SmallButton")
        clear_filters_btn.setToolTip(
            "Quita la búsqueda y los filtros de rareza/tipo para mostrar todos "
            "los objetos de la pestaña."
        )
        clear_filters_btn.clicked.connect(self._clear_filters)
        filter_row.addWidget(self.search_edit, 1)
        filter_row.addWidget(self.rarity_combo)
        filter_row.addWidget(self.class_combo)
        filter_row.addWidget(clear_filters_btn)
        tl_layout.addLayout(filter_row)

        self.items_header = QLabel("0 objetos")
        self.items_header.setObjectName("Muted")
        self.items_header.setStyleSheet("font-size: 11px;")
        tl_layout.addWidget(self.items_header)

        self.table_stack = QStackedWidget()
        self.items_table = QTableWidget(0, 6)
        self.items_table.setHorizontalHeaderLabels(
            ["Nombre", "Base", "Tipo", "Rareza", "Nivel", "Mods"]
        )
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.items_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.items_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setShowGrid(False)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.verticalHeader().setDefaultSectionSize(36)
        self.items_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.items_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        header_view = self.items_table.horizontalHeader()
        header_view.setHighlightSections(False)
        header_view.setStretchLastSection(True)
        for col, width in enumerate((150, 120, 128, 84, 42)):
            header_view.setSectionResizeMode(col, QHeaderView.ResizeMode.Interactive)
            self.items_table.setColumnWidth(col, width)
        header_view.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.items_table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table_stack.addWidget(self.items_table)

        self.empty_label = QLabel(
            "No hay objetos en esta pestaña.\n"
            "Pulsa «Iniciar captura» y copia objetos con Ctrl+C."
        )
        self.empty_label.setObjectName("EmptyLabel")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.table_stack.addWidget(self.empty_label)
        tl_layout.addWidget(self.table_stack, 1)
        content_splitter.addWidget(table_panel)

        detail_panel, dl_layout = _panel("Detalle")
        detail_head = QHBoxLayout()
        detail_head.setSpacing(6)
        self.raw_check = QCheckBox("Texto original")
        self.raw_check.toggled.connect(self._update_detail_view)
        detail_head.addStretch(1)
        detail_head.addWidget(self.raw_check)
        dl_layout.addLayout(detail_head)

        self.detail_view = QTextBrowser()
        self.detail_view.setObjectName("ItemTooltip")
        self.detail_view.setOpenExternalLinks(False)
        self.detail_view.setHtml(PLACEHOLDER_HTML)
        self.detail_view.setMinimumWidth(300)
        dl_layout.addWidget(self.detail_view, 1)

        detail_btns = QHBoxLayout()
        detail_btns.setSpacing(6)
        self.copy_item_btn = QPushButton("Copiar texto")
        self.copy_item_btn.setObjectName("SmallButton")
        self.copy_item_btn.setEnabled(False)
        self.copy_item_btn.clicked.connect(self._copy_selected_item)
        self.remove_item_btn = QPushButton("Eliminar")
        self.remove_item_btn.setObjectName("DangerButton")
        self.remove_item_btn.setProperty("danger", True)
        self.remove_item_btn.setEnabled(False)
        self.remove_item_btn.clicked.connect(self._remove_selected_item)
        detail_btns.addWidget(self.copy_item_btn)
        detail_btns.addStretch(1)
        detail_btns.addWidget(self.remove_item_btn)
        dl_layout.addLayout(detail_btns)
        detail_panel.setMinimumWidth(285)
        detail_panel.setMaximumWidth(420)
        content_splitter.addWidget(detail_panel)
        content_splitter.setStretchFactor(0, 3)
        content_splitter.setStretchFactor(1, 2)
        content_splitter.setSizes([690, 300])

        main_splitter.addWidget(right)
        main_splitter.setStretchFactor(0, 0)
        main_splitter.setStretchFactor(1, 1)
        main_splitter.setSizes([310, 1000])

    # ------------------------------------------------------------------ pestañas
    def _make_tab_row(self, name: str, count: int) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(row)
        layout.setContentsMargins(10, 7, 8, 7)
        layout.setSpacing(6)
        name_label = QLabel(name)
        name_label.setStyleSheet("background: transparent; color: #d5dae3; font-weight: 500;")
        count_label = QLabel(str(count))
        count_label.setObjectName("CountBadge")
        count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        count_label.setMinimumWidth(26)
        layout.addWidget(name_label, 1)
        layout.addWidget(count_label)
        _transparent_mouse(row)
        return row

    def refresh_tabs(self, select: str | None = None) -> None:
        if select is None:
            select = self.current_tab
        tabs = self.store.data["tabs"]
        self.tabs_list.blockSignals(True)
        self.tabs_list.clear()
        target_row = 0
        for idx, tab in enumerate(tabs):
            name = tab["name"]
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, name)
            item.setSizeHint(QSize(0, 38))
            self.tabs_list.addItem(item)
            self.tabs_list.setItemWidget(item, self._make_tab_row(name, len(tab.get("items", []))))
            if name == select:
                target_row = idx
        self.tabs_list.blockSignals(False)
        self.tabs_count_label.setText(str(len(tabs)))

        if self.tabs_list.count():
            if select not in [tab["name"] for tab in tabs]:
                target_row = 0
            self.tabs_list.setCurrentRow(target_row)
            self.current_tab = self.tabs_list.item(target_row).data(Qt.ItemDataRole.UserRole)
        else:
            self.current_tab = None
        self._refresh_filters()
        self.refresh_items()
        self._update_stats()

    def _on_tab_changed(self, row: int) -> None:
        if row < 0:
            return
        item = self.tabs_list.item(row)
        if item is None:
            return
        self.current_tab = item.data(Qt.ItemDataRole.UserRole)
        self.selected_item = None
        self._refresh_filters()
        self.refresh_items()
        self._update_stats()

    def _new_tab(self) -> None:
        name, ok = QInputDialog.getText(self, "Nueva pestaña", "Nombre de la pestaña:")
        if not ok or not name.strip():
            return
        try:
            self.store.create_tab(name.strip())
        except ValueError as exc:
            QMessageBox.warning(self, "Alijo PoE2", str(exc))
            return
        self.current_tab = name.strip()
        self.refresh_tabs(select=name.strip())

    def _rename_tab(self) -> None:
        if not self.current_tab:
            return
        new, ok = QInputDialog.getText(
            self, "Renombrar pestaña", "Nuevo nombre:", text=self.current_tab
        )
        if not ok or not new.strip():
            return
        try:
            self.store.rename_tab(self.current_tab, new.strip())
        except (ValueError, KeyError) as exc:
            QMessageBox.warning(self, "Alijo PoE2", str(exc))
            return
        self.current_tab = new.strip()
        self.refresh_tabs(select=self.current_tab)

    def _delete_tab(self) -> None:
        if not self.current_tab:
            return
        reply = QMessageBox.question(
            self,
            "Eliminar pestaña",
            f"¿Eliminar la pestaña '{self.current_tab}' y todos sus objetos?",
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.store.delete_tab(self.current_tab)
        self.current_tab = None
        if not self.store.data["tabs"]:
            self.store.ensure_tab("Sin clasificar")
        self.refresh_tabs(select=self.store.tab_names()[0])
        self._update_header()

    def _clear_tab(self) -> None:
        if not self.current_tab:
            return
        reply = QMessageBox.question(
            self, "Vaciar pestaña", f"¿Vaciar todos los objetos de '{self.current_tab}'?"
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.store.clear_tab(self.current_tab)
        self.refresh_tabs(select=self.current_tab)

    # ------------------------------------------------------------------ filtros / tabla
    def _refresh_filters(self) -> None:
        tab = self.store.get_tab(self.current_tab) if self.current_tab else None
        items = tab["items"] if tab else []
        rarities = sorted({it.get("rarity") or "?" for it in items})
        classes = sorted({it.get("item_class") or "?" for it in items})

        for combo, values, placeholder in (
            (self.rarity_combo, rarities, "Todas las rarezas"),
            (self.class_combo, classes, "Todos los tipos"),
        ):
            current = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            combo.addItem(placeholder, None)
            for v in values:
                label = rarity_label(v) if combo is self.rarity_combo else v
                combo.addItem(label, v)
            if current is not None:
                idx = combo.findData(current)
                combo.setCurrentIndex(idx if idx >= 0 else 0)
            else:
                combo.setCurrentIndex(0)
            combo.blockSignals(False)

    def _clear_filters(self) -> None:
        self.search_edit.blockSignals(True)
        self.search_edit.clear()
        self.search_edit.blockSignals(False)
        for combo in (self.rarity_combo, self.class_combo):
            combo.blockSignals(True)
            combo.setCurrentIndex(0)
            combo.blockSignals(False)
        self.selected_item = None
        self.items_table.blockSignals(True)
        self.items_table.clearSelection()
        self.items_table.blockSignals(False)
        self.copy_item_btn.setEnabled(False)
        self.remove_item_btn.setEnabled(False)
        self.refresh_items()

    def _filtered_items(self) -> list[dict[str, Any]]:
        tab = self.store.get_tab(self.current_tab) if self.current_tab else None
        if tab is None:
            return []
        text = self.search_edit.text().strip().lower()
        rarity = self.rarity_combo.currentData()
        cls = self.class_combo.currentData()
        result = []
        for item in tab["items"]:
            if rarity is not None and (item.get("rarity") or "?") != rarity:
                continue
            if cls is not None and (item.get("item_class") or "?") != cls:
                continue
            if text:
                hay = " ".join(
                    [
                        str(item.get("name") or ""),
                        str(item.get("base_type") or ""),
                        str(item.get("item_class") or ""),
                        str(item.get("rarity") or ""),
                        str(item.get("mods_text") or ""),
                        str(item.get("raw") or ""),
                    ]
                ).lower()
                if text not in hay:
                    continue
            result.append(item)
        return result

    def refresh_items(self, select_uid: str | None = None) -> None:
        previous_uid = select_uid
        if previous_uid is None and self.selected_item is not None:
            previous_uid = self.selected_item.get("uid")

        items = self._filtered_items()
        self.items_table.blockSignals(True)
        self.items_table.setRowCount(0)
        target_row: int | None = None
        for item in items:
            row = self.items_table.rowCount()
            self.items_table.insertRow(row)
            rarity = item.get("rarity") or ""
            color = QColor(rarity_color(rarity))
            vals = [
                item.get("name", ""),
                item.get("base_type", ""),
                item.get("item_class") or "",
                rarity_label(rarity),
                str(item.get("item_level") or ""),
                mods_preview(item, 3),
            ]
            for col, val in enumerate(vals):
                cell = QTableWidgetItem(val)
                cell.setToolTip(str(val if col != 5 else item_summary(item, 12)))
                if col == 0:
                    cell.setData(Qt.ItemDataRole.UserRole, item)
                    cell.setForeground(color)
                    cell.setToolTip(item.get("raw", ""))
                elif col == 3:
                    cell.setForeground(color)
                elif col == 4:
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col in (1, 2):
                    cell.setForeground(QColor("#aeb6c4"))
                elif col == 5:
                    cell.setForeground(QColor("#9aa8ff"))
                self.items_table.setItem(row, col, cell)
            if previous_uid and item.get("uid") == previous_uid:
                target_row = row
        self.items_table.blockSignals(False)

        tab = self.store.get_tab(self.current_tab) if self.current_tab else None
        total_tab = len(tab["items"]) if tab else 0
        tab_name = self.current_tab or ""
        if items:
            self.table_stack.setCurrentIndex(0)
            if len(items) == total_tab:
                self.items_header.setText(f"{total_tab} objeto(s) en «{tab_name}»")
            else:
                self.items_header.setText(
                    f"Mostrando {len(items)} de {total_tab} objeto(s) en «{tab_name}»"
                )
        else:
            self.table_stack.setCurrentIndex(1)
            if total_tab == 0:
                self.empty_label.setText(
                    "No hay objetos en esta pestaña.\n"
                    "Pulsa «Iniciar captura» y copia objetos con Ctrl+C."
                )
                self.items_header.setText(f"0 objeto(s) en «{tab_name}»")
            else:
                self.empty_label.setText(
                    "Ningún objeto coincide con los filtros actuales."
                )
                self.items_header.setText(
                    f"Mostrando 0 de {total_tab} objeto(s) en «{tab_name}»"
                )

        if items and target_row is not None:
            self.items_table.blockSignals(True)
            self.items_table.selectRow(target_row)
            self.items_table.blockSignals(False)
            item = self.items_table.item(target_row, 0).data(Qt.ItemDataRole.UserRole)
            self.selected_item = item
            self.copy_item_btn.setEnabled(True)
            self.remove_item_btn.setEnabled(True)
            self._update_detail_view()
        else:
            self.selected_item = None
            self.copy_item_btn.setEnabled(False)
            self.remove_item_btn.setEnabled(False)
            self.detail_view.setHtml(PLACEHOLDER_HTML)

    def _on_selection_changed(self) -> None:
        rows = self.items_table.selectionModel().selectedRows()
        if not rows:
            self.selected_item = None
            self.copy_item_btn.setEnabled(False)
            self.remove_item_btn.setEnabled(False)
            self.detail_view.setHtml(PLACEHOLDER_HTML)
            return
        cell = self.items_table.item(rows[0].row(), 0)
        if cell is None:
            return
        self.selected_item = cell.data(Qt.ItemDataRole.UserRole)
        self.copy_item_btn.setEnabled(True)
        self.remove_item_btn.setEnabled(True)
        self._update_detail_view()

    def _update_detail_view(self) -> None:
        if self.selected_item is None:
            self.detail_view.setHtml(PLACEHOLDER_HTML)
            return
        if self.raw_check.isChecked():
            raw = html.escape(self.selected_item.get("raw", ""))
            self.detail_view.setHtml(
                "<pre style='color:#c9d1de; font-family: monospace; "
                "font-size: 10pt; white-space: pre-wrap;'>" + raw + "</pre>"
            )
        else:
            self.detail_view.setHtml(item_html(self.selected_item))

    def _copy_selected_item(self) -> None:
        if not self.selected_item:
            return
        raw = self.selected_item.get("raw", "")
        self._ignore_clipboard = True
        self.clipboard.setText(raw)
        self.last_clipboard_text = raw
        self._set_capture_status(
            "<span style='color:#6fd08c; font-weight:600;'>Texto copiado</span> "
            "<span style='color:#8b93a1;'>al portapapeles.</span>"
        )

    def _remove_selected_item(self) -> None:
        if not self.selected_item or not self.current_tab:
            return
        reply = QMessageBox.question(
            self,
            "Eliminar objeto",
            f"¿Eliminar «{item_title(self.selected_item)}» de la pestaña "
            f"'{self.current_tab}'?",
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        self.store.remove_item(self.current_tab, self.selected_item.get("uid", ""))
        self.selected_item = None
        self.refresh_tabs(select=self.current_tab)

    # ------------------------------------------------------------------ estadísticas / cabecera
    def _update_stats(self) -> None:
        tab = self.store.get_tab(self.current_tab) if self.current_tab else None
        items = tab["items"] if tab else []
        counts = {
            "total": len(items),
            "rare": sum(1 for it in items if (it.get("rarity") or "").lower() == "rare"),
            "unique": sum(1 for it in items if (it.get("rarity") or "").lower() == "unique"),
            "currency": sum(
                1
                for it in items
                if (it.get("rarity") or "").lower() == "currency"
                or "currency" in (it.get("item_class") or "").lower()
            ),
            "corrupted": sum(1 for it in items if it.get("corrupted")),
        }
        for key, label in self.stat_values.items():
            label.setText(str(counts.get(key, 0)))
        self._update_header()

    def _update_header(self) -> None:
        tabs = len(self.store.data["tabs"])
        total_items = sum(len(t.get("items", [])) for t in self.store.data["tabs"])
        self.header_stats_pill.setText(
            f"{tabs} pestaña{'s' if tabs != 1 else ''} · {total_items} objeto{'s' if total_items != 1 else ''}"
        )

    # ------------------------------------------------------------------ captura
    def _set_capture_status(self, html_text: str) -> None:
        self.capture_status.setText(html_text)

    def _toggle_capture(self, checked: bool) -> None:
        self.capture_on = checked
        self.capture_btn.setProperty("active", "true" if checked else "false")
        _repolish(self.capture_btn)
        if checked:
            self.capture_btn.setText("●  Capturando…  (pulsa para parar)")
            self.last_clipboard_text = self.clipboard.text()
            self._set_capture_status(
                "<span style='color:#6fd08c; font-weight:600;'>Captura activada.</span> "
                "Ve al juego, abre el alijo y pulsa Ctrl+C sobre cada objeto."
            )
            self.header_capture_pill.setText("● Capturando")
            self.header_capture_pill.setProperty("state", "on")
        else:
            self.capture_btn.setText("▶  Iniciar captura")
            self._set_capture_status(
                "Captura desactivada. Elige una pestaña y pulsa «Iniciar captura»."
            )
            self.header_capture_pill.setText("● Captura apagada")
            self.header_capture_pill.setProperty("state", "off")
        _repolish(self.header_capture_pill)

    def _on_clipboard_changed(self) -> None:
        if self._ignore_clipboard:
            self._ignore_clipboard = False
            return
        text = self.clipboard.text()
        self.last_clipboard_text = text
        if self.capture_on:
            self._process_clipboard_text(text)

    def _poll_clipboard(self) -> None:
        text = self.clipboard.text()
        if text != self.last_clipboard_text:
            self.last_clipboard_text = text
            if self.capture_on:
                self._process_clipboard_text(text)

    def _process_clipboard_text(self, text: str) -> None:
        item = parse_item(text)
        if item is None:
            if text.strip():
                self._set_capture_status(
                    "<span style='color:#e0913f;'>El portapapeles no contiene "
                    "un objeto de PoE válido.</span>"
                )
            return
        if not self.current_tab:
            self.current_tab = "Sin clasificar"
            self.store.ensure_tab(self.current_tab)
        try:
            saved, new = self.store.add_item(self.current_tab, item)
        except Exception as exc:  # pragma: no cover - defensivo
            self._set_capture_status(f"<span style='color:#e06c65;'>Error al guardar: {html.escape(str(exc))}</span>")
            return
        tab_name = self.current_tab
        self.selected_item = None
        self.refresh_tabs(select=tab_name)
        self.refresh_items(select_uid=saved.get("uid"))
        try:
            QApplication.beep()
        except Exception:
            pass
        total = len(self.store.get_tab(tab_name)["items"])
        state = (
            "<span style='color:#6fd08c; font-weight:600;'>✓ Capturado</span>"
            if new
            else "<span style='color:#f0c674; font-weight:600;'>Ya estaba (actualizado)</span>"
        )
        rarity = html.escape(rarity_label(str(saved.get("rarity") or "")))
        self._set_capture_status(
            f"{state} <b>{html.escape(item_title(saved))}</b> "
            f"<span style='color:#8b93a1;'>[{rarity}]</span><br>"
            f"<span style='color:#8b93a1;'>Pestaña «{html.escape(tab_name)}» · "
            f"{total} objeto(s).</span>"
        )

    def _add_clipboard_now(self) -> None:
        text = self.clipboard.text()
        item = parse_item(text)
        if item is None:
            self._set_capture_status(
                "<span style='color:#e0913f;'>El portapapeles no contiene "
                "un objeto de PoE válido.</span>"
            )
            return
        self._process_clipboard_text(text)


def run_gui(data: str | None = None) -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    app.setApplicationName("Alijo PoE2")
    app.setDesktopFileName("alijo-poe2")
    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))
    store_path = data_path(data)
    store_path.parent.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(store_path) + ".lock")
    if not lock.tryLock(100):
        QMessageBox.information(
            None,
            "Alijo PoE2",
            "Ya hay una ventana de Alijo PoE2 abierta.\n"
            "Usa esa ventana (o ciérrala antes de abrir otra).",
        )
        return 0
    try:
        store = StashStore(store_path)
        win = MainWindow(store)
        win.show()
        return int(app.exec() or 0)
    finally:
        lock.unlock()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(run_gui())
