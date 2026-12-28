"""Tema visual inspirado en PoB Redux y render de tooltips de objetos."""

from __future__ import annotations

import html
import re
from typing import Any

# Paleta basada en PoB Redux: fondos casi negros, paneles gris azulado y dorado.
COLORS = {
    "bg": "#0b0d11",
    "panel": "#12151b",
    "panel_alt": "#0f1217",
    "border": "#252a34",
    "border_soft": "#1c2129",
    "text": "#e6e8ee",
    "muted": "#8b93a1",
    "accent": "#d4b06a",
    "accent_bright": "#f0c674",
    "blue": "#8f9dff",
    "green": "#6fd08c",
    "red": "#e06c65",
}

RARITY_LABELS_ES = {
    "Normal": "Normal",
    "Magic": "Mágico",
    "Rare": "Raro",
    "Unique": "Único",
    "Currency": "Moneda",
    "Gem": "Gema",
    "Divination Card": "Carta adiv.",
    "Quest Item": "Misión",
}

PROPERTY_LABELS_ES = {
    "quality": "Calidad",
    "physical damage": "Daño físico",
    "elemental damage": "Daño elemental",
    "chaos damage": "Daño de caos",
    "critical strike chance": "Probabilidad de golpe crítico",
    "critical strike multiplier": "Multiplicador de golpe crítico",
    "attacks per second": "Ataques por segundo",
    "weapon range": "Alcance del arma",
    "armour": "Armadura",
    "evasion rating": "Índice de evasión",
    "energy shield": "Escudo de energía",
    "ward": "Guarda",
    "block chance": "Probabilidad de bloqueo",
    "spirit": "Espíritu",
    "stun threshold": "Umbral de aturdimiento",
    "reload time": "Tiempo de recarga",
    "level": "Nivel",
    "reservation": "Reserva",
    "cooldown": "Tiempo de reutilización",
    "cast time": "Tiempo de lanzamiento",
    "mana": "Maná",
    "life": "Vida",
    "item level": "Nivel de objeto",
    "stun threshold": "Umbral de aturdimiento",
    "reload": "Recarga",
    "attack time": "Tiempo de ataque",
    "increased attack speed": "Velocidad de ataque aumentada",
    "reduced attack speed": "Velocidad de ataque reducida",
    "area of effect radius": "Radio de efecto de área",
    "damage effectiveness": "Efectividad del daño",
    "duration": "Duración",
    "cost": "Coste",
    "radius": "Radio",
    "limit": "Límite",
    "experience": "Experiencia",
    "requires": "Requiere",
}

REQUIREMENT_LABELS = (
    ("level", "Nivel"),
    ("str", "Fuerza"),
    ("dex", "Destreza"),
    ("int", "Inteligencia"),
    ("omni", "Omnisciencia"),
)

DISPLAY_REPLACEMENTS = (
    (re.compile(r"\(augmented\)", re.IGNORECASE), "(aumentado)"),
    (re.compile(r"\(rune\)", re.IGNORECASE), "(runa)"),
    (re.compile(r"\(unscalable\)", re.IGNORECASE), "(no escalable)"),
    (re.compile(r"\(enchant\)", re.IGNORECASE), "(encantamiento)"),
    (re.compile(r"\(implicit\)", re.IGNORECASE), "(implícito)"),
    (re.compile(r"\(fractured\)", re.IGNORECASE), "(fracturado)"),
    (re.compile(r"\(crafted\)", re.IGNORECASE), "(artesanal)"),
    (re.compile(r"\(desecrated\)", re.IGNORECASE), "(desecrado)"),
    (re.compile(r"\(sanctified\)", re.IGNORECASE), "(santificado)"),
)


def rarity_label(rarity: str | None) -> str:
    return RARITY_LABELS_ES.get((rarity or "").strip(), rarity or "?")


RARITY_COLORS = {
    "normal": "#c7ccd6",
    "magic": "#8c9eff",
    "rare": "#f2d06b",
    "unique": "#e0913f",
    "currency": "#d6b36a",
    "gem": "#5fd0c8",
    "divination card": "#9ad7e8",
    "quest item": "#6fb3ff",
    "?" : "#c7ccd6",
}

GROUP_LABELS = {
    "implicit modifiers": "IMPLÍCITOS",
    "implicit": "IMPLÍCITOS",
    "rune modifiers": "RUNAS",
    "rune": "RUNAS",
    "enchant modifiers": "ENCANTAMIENTO",
    "enchant": "ENCANTAMIENTO",
    "desecrated modifiers": "DESECRADOS",
    "desecrated": "DESECRADOS",
    "fractured modifiers": "FRACTURADOS",
    "fractured": "FRACTURADOS",
    "sanctified modifiers": "SANTIFICADOS",
    "sanctified": "SANTIFICADOS",
    "bonded modifiers": "VINCULADOS",
    "bonded": "VINCULADOS",
    "crafted modifiers": "ARTESANALES",
    "crafted": "ARTESANALES",
}

GROUP_COLORS = {
    "IMPLÍCITOS": "#d4b06a",
    "RUNAS": "#c792ea",
    "ENCANTAMIENTO": "#7fd6c2",
    "DESECRADOS": "#e07a7a",
    "FRACTURADOS": "#e0913f",
    "SANTIFICADOS": "#c792ea",
    "VINCULADOS": "#7fb6ff",
    "ARTESANALES": "#a5b3ff",
    "EXPLÍCITOS": "#9aa8ff",
}

FLAG_LABELS = {
    "Corrupted": "CORRUPTO",
    "Unidentified": "SIN IDENTIFICAR",
    "Mirrored": "REFLEJADO",
    "Split": "DIVIDIDO",
    "Sanctified": "SANTIFICADO",
    "Fractured": "FRACTURADO",
    "Bloodbound": "VÍNCULO DE SANGRE",
    "Mutated": "MUTADO",
    "Desecrated": "DESECRADO",
    "Forgemarked": "MARCADO POR LA FORJA",
}


def rarity_color(rarity: str | None) -> str:
    return RARITY_COLORS.get((rarity or "?").strip().lower(), COLORS["text"])


def _esc(value: Any) -> str:
    return html.escape(str(value or ""))


def display_text(value: Any) -> str:
    """Normaliza solo para mostrar: espacios en rangos y etiquetas en español."""
    text = str(value or "")
    text = re.sub(r"\{(?:range|variant)[^}]*\}", "", text)
    # "28(25-30)" -> "28 (25-30)", "14(13-15)%" -> "14 (13-15)%"
    text = re.sub(r"(?<=[0-9%])\((?=[+\-0-9])", " (", text)
    for pattern, replacement in DISPLAY_REPLACEMENTS:
        text = pattern.sub(replacement, text)
    return text.strip()


def _fmt(value: Any) -> str:
    return html.escape(display_text(value))


def _separator() -> str:
    return '<hr color="#252a34" size="1" width="100%">'


def _section_title(title: str) -> str:
    return (
        f'<div style="color:{COLORS["muted"]}; font-size:9pt; font-weight:700; '
        f'margin-bottom:4px;">{title}</div>'
    )


def _rows_table(rows: list[tuple[str, str, str]]) -> str:
    if not rows:
        return ""
    body = []
    for label, value, color in rows:
        body.append(
            '<tr>'
            f'<td width="56%" valign="top" style="color:#9aa3b2; font-size:10pt; '
            f'padding:2px 8px 2px 0;">{_esc(label)}:</td>'
            f'<td valign="top" style="color:{color}; font-size:10pt; '
            f'padding:2px 0;">{value}</td>'
            '</tr>'
        )
    return (
        '<table width="100%" cellspacing="0" cellpadding="0">'
        + "".join(body)
        + "</table>"
    )


def item_html(item: dict[str, Any]) -> str:
    """Detalle del objeto con la organización del rediseño (presentación)."""
    rarity = item.get("rarity") or "Normal"
    color = rarity_color(rarity)
    name = _esc(item.get("name") or "?")
    base = _esc(item.get("base_type") or "")
    item_class = _esc((item.get("item_class") or "").upper())

    blocks: list[str] = []

    # 01 · Identificación
    ident = [
        f'<div style="color:{color}; font-size:19pt; font-weight:700;">{name}</div>'
    ]
    if base and base.lower() != name.lower():
        ident.append(
            f'<div style="color:{color}; font-size:11.5pt;">{base}</div>'
        )
    if item_class:
        ident.append(
            f'<div style="color:{COLORS["muted"]}; font-size:8.5pt; '
            f'font-weight:600; margin-top:2px;">{item_class}</div>'
        )
    for warning in item.get("warnings") or []:
        ident.append(
            f'<div style="color:{COLORS["red"]}; font-size:9pt; font-weight:600; '
            f'margin-top:5px;">{_esc(warning)}</div>'
        )
    blocks.append("".join(ident))

    # 02 · Datos del objeto
    data_rows: list[tuple[str, str, str]] = []
    if item.get("stack_size") is not None:
        mx = item.get("max_stack_size")
        value = str(item["stack_size"]) + (f" / {mx}" if mx else "")
        data_rows.append(("Cantidad", _esc(value), "#9fb4ff"))
    for prop in item.get("properties") or []:
        pname_raw = str(prop.get("name") or "")
        pkey = str(prop.get("key") or pname_raw.strip().lower())
        if pkey in ("item level", "sockets"):
            continue
        label = PROPERTY_LABELS_ES.get(pkey, pname_raw)
        data_rows.append((label, _fmt(prop.get("value") or ""), "#9fb4ff"))
    sockets = item.get("sockets") or []
    if sockets:
        count = int(item.get("socket_count") or len(sockets))
        label = "Hueco" if count == 1 else "Huecos"
        value = str(count)
        if any(str(tok).upper() != "S" for tok in sockets):
            value += " (" + " ".join(str(tok) for tok in sockets) + ")"
        data_rows.append((label, _esc(value), "#e6e8ee"))
    if item.get("item_level") is not None and not any(
        str(p.get("key") or "").lower() == "item level"
        for p in item.get("properties") or []
    ):
        data_rows.append(("Nivel de objeto", _esc(item["item_level"]), "#e6e8ee"))
    if data_rows:
        blocks.append(_section_title("DATOS DEL OBJETO") + _rows_table(data_rows))

    # 03 · Requisitos
    req = item.get("requirements") or {}
    req_rows: list[tuple[str, str, str]] = []
    for key, label in REQUIREMENT_LABELS:
        value = req.get(key)
        if value not in (None, 0):
            req_rows.append((label, _esc(value), "#e6e8ee"))
    if req_rows:
        blocks.append(_section_title("REQUISITOS") + _rows_table(req_rows))

    # 04 · Modificadores
    groups = item.get("mod_groups") or []
    if not groups and item.get("mods"):
        groups = [{"name": "Explicit", "mods": item["mods"]}]
    mod_html_parts: list[str] = []
    for group in groups:
        mod_list = [m for m in (group.get("mods") or []) if str(m).strip()]
        if not mod_list:
            continue
        gname_raw = str(group.get("name") or "Explicit")
        gkey = gname_raw.strip().lower()
        glabel = GROUP_LABELS.get(gkey)
        no_heading = False
        if gkey in ("explicit", "explicit modifiers", "granted skill", "granted skill modifiers"):
            glabel = "EXPLÍCITOS"
            no_heading = True
        elif glabel is None:
            glabel = gname_raw.upper()
        gcolor = GROUP_COLORS.get(glabel, COLORS["blue"])
        if not no_heading and glabel:
            mod_html_parts.append(
                f'<div style="color:{COLORS["muted"]}; font-size:8pt; '
                f'font-weight:600; margin-top:4px; margin-bottom:2px;">{_esc(glabel)}</div>'
            )
        rows = []
        for mod in mod_list:
            rows.append(
                '<tr>'
                '<td width="14" valign="top" style="color:#7f8798; font-size:9pt; '
                'padding:2px 4px 2px 0;">▪</td>'
                f'<td valign="top" style="color:{gcolor}; font-size:10pt; '
                f'padding:2px 0;">{_fmt(mod)}</td>'
                '</tr>'
            )
        mod_html_parts.append(
            '<table width="100%" cellspacing="0" cellpadding="0">'
            + "".join(rows)
            + "</table>"
        )
    if mod_html_parts:
        blocks.append(_section_title("MODIFICADORES") + "".join(mod_html_parts))

    # Texto de ambientación (no son modificadores)
    if item.get("flavor_text"):
        flavor = html.escape(str(item["flavor_text"])).replace("\n", "<br>")
        blocks.append(
            f'<div style="color:{COLORS["muted"]}; font-size:9pt; '
            f'font-style:italic;">{flavor}</div>'
        )

    # Descripción (monedas, runas, cartas...)
    if item.get("description"):
        desc = html.escape(str(item["description"])).replace("\n", "<br>")
        blocks.append(
            f'<div style="color:{COLORS["muted"]}; font-size:9pt; '
            f'font-style:italic;">{desc}</div>'
        )

    # Flags (Corrupto, sin identificar...)
    flags = item.get("flags") or []
    if flags:
        flag_html = []
        for flag in flags:
            label = FLAG_LABELS.get(flag, str(flag).upper())
            fcolor = COLORS["red"] if flag == "Corrupted" else "#e0913f"
            flag_html.append(
                f'<div style="color:{fcolor}; font-size:9pt; font-weight:700; '
                f'margin-top:3px;">{_esc(label)}</div>'
            )
        blocks.append("".join(flag_html))

    if item.get("note"):
        blocks.append(
            f'<div style="color:{COLORS["accent"]}; font-size:9pt;">'
            f'Nota: {_esc(item["note"])}</div>'
        )

    body = _separator().join(blocks)
    return (
        "<div style=\"font-family: 'Noto Sans', sans-serif;\">"
        + body
        + "</div>"
    )


PLACEHOLDER_HTML = (
    f'<div align="center" style="color:{COLORS["muted"]}; margin-top:60px; '
    f'font-size:10pt;">Selecciona un objeto del alijo<br>para ver sus características.</div>'
)


STYLESHEET = f"""
QMainWindow {{ background-color: {COLORS['bg']}; }}
QWidget#Root {{ background-color: {COLORS['bg']}; }}
QWidget {{ color: {COLORS['text']}; font-family: "Noto Sans", "DejaVu Sans", sans-serif; font-size: 13px; }}
QFrame#HeaderBar {{ background-color: #0d0f14; border-bottom: 1px solid #1f242d; }}
QLabel#AppTitle {{ color: {COLORS['accent_bright']}; font-size: 16px; font-weight: 700; }}
QLabel#AppSubtitle {{ color: {COLORS['muted']}; font-size: 11px; }}
QLabel#Pill {{ background-color: #151a22; border: 1px solid #252c37; border-radius: 12px; padding: 4px 11px; color: #aeb6c4; font-size: 11px; }}
QLabel#Pill[state="on"] {{ background-color: #10231a; border-color: #2e5c42; color: #8fe3a8; }}
QLabel#PanelTitle {{ color: #cfd4dd; font-size: 11px; font-weight: 700; }}
QLabel#Muted {{ color: {COLORS['muted']}; }}
QLabel#StatLabel {{ color: {COLORS['muted']}; font-size: 10px; font-weight: 700; }}
QLabel#StatValue {{ color: #f2f4f7; font-size: 22px; font-weight: 600; }}
QLabel#CountBadge {{ background-color: #1a202a; color: #aeb6c4; border-radius: 9px; padding: 1px 7px; font-size: 11px; }}
QLabel#CaptureStatus {{ background-color: #0f1217; border: 1px solid #262c36; border-radius: 8px; padding: 9px; color: #b9c1cf; font-size: 12px; }}
QLabel#EmptyLabel {{ color: {COLORS['muted']}; font-size: 11px; }}

QFrame#Panel {{ background-color: {COLORS['panel']}; border: 1px solid {COLORS['border']}; border-radius: 10px; }}
QFrame#StatCard {{ background-color: #11141a; border: 1px solid {COLORS['border_soft']}; border-radius: 9px; }}
QFrame#Separator {{ background-color: {COLORS['border_soft']}; max-height: 1px; border: none; }}

QListWidget {{ background-color: transparent; border: none; outline: 0; }}
QListWidget::item {{ border-radius: 7px; margin: 2px 0; padding: 0; color: #c9ced8; }}
QListWidget::item:hover {{ background-color: #171c25; }}
QListWidget::item:selected {{ background-color: #222b39; color: #ffffff; }}

QLineEdit, QComboBox {{
    background-color: #0e1116; border: 1px solid #2a303b; border-radius: 7px;
    padding: 7px 10px; color: #e6e8ee; selection-background-color: #33445c;
    min-height: 18px;
}}
QLineEdit:focus, QComboBox:focus {{ border-color: {COLORS['accent']}; }}
QComboBox {{ padding-right: 24px; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{
    background-color: #151a22; border: 1px solid #2a303b; color: #e6e8ee;
    selection-background-color: #273142; outline: 0;
}}

QPushButton {{
    background-color: #181d26; border: 1px solid #2b3340; border-radius: 7px;
    padding: 7px 12px; color: #dfe3ea; font-weight: 500;
}}
QPushButton:hover {{ background-color: #202734; border-color: #3a4455; }}
QPushButton:pressed {{ background-color: #141820; }}
QPushButton:disabled {{ color: #5d6572; border-color: #20252e; background-color: #14171d; }}
QPushButton#SmallButton {{ padding: 5px 8px; font-size: 12px; }}
QPushButton#DangerButton {{ color: #e08a85; border-color: #40282a; background-color: #1c1416; }}
QPushButton#DangerButton:hover {{ background-color: #261a1c; border-color: #5a3436; }}
QPushButton#LinkButton {{ background-color: transparent; border: none; color: {COLORS['muted']}; padding: 4px 2px; text-align: left; }}
QPushButton#LinkButton:hover {{ color: {COLORS['accent_bright']}; }}
QPushButton#CaptureButton {{
    background-color: #181d26; border: 1px solid #2b3340; border-radius: 8px;
    padding: 11px 10px; color: #e6e8ee; font-weight: 600; font-size: 13px;
}}
QPushButton#CaptureButton:hover {{ background-color: #202734; border-color: #3d4758; }}
QPushButton#CaptureButton[active="true"] {{
    background-color: #1e6b44; border-color: #37b877; color: #ffffff;
}}
QPushButton#CaptureButton[active="true"]:hover {{ background-color: #237a4e; }}

QTableWidget {{
    background-color: {COLORS['panel_alt']}; alternate-background-color: #11151c;
    border: none; gridline-color: transparent; outline: 0; font-size: 12px;
    selection-background-color: #222b39; selection-color: #ffffff;
}}
QTableWidget::item {{ padding: 6px 8px; border-bottom: 1px solid #191e26; }}
QTableWidget::item:selected {{ background-color: #222b39; }}
QHeaderView::section {{
    background-color: #0e1116; color: {COLORS['muted']}; border: none;
    border-bottom: 1px solid {COLORS['border']}; padding: 8px; font-weight: 600; font-size: 11px;
}}
QTableCornerButton::section {{ background-color: #0e1116; border: none; }}

QTextBrowser#ItemTooltip {{
    background-color: #0c0e13; border: 1px solid #2a303b; border-radius: 8px;
    padding: 10px; color: #e6e8ee;
}}
QPlainTextEdit {{
    background-color: #0c0e13; border: 1px solid #2a303b; border-radius: 8px;
    padding: 8px; color: #c9d1de; selection-background-color: #33445c;
}}
QCheckBox {{ color: {COLORS['muted']}; spacing: 6px; }}

QScrollBar:vertical {{ background: transparent; width: 9px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #2b323e; border-radius: 4px; min-height: 24px; }}
QScrollBar::handle:vertical:hover {{ background: #3b4555; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 9px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: #2b323e; border-radius: 4px; min-width: 24px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: transparent; }}
QToolTip {{ background-color: #151a22; color: #e6e8ee; border: 1px solid #2b3340; padding: 4px; }}
"""
