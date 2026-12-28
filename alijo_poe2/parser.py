"""Parser de texto de objetos de Path of Exile 2 (copiado con Ctrl+C).

Soporta el formato del cliente en inglés y en español.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Any


SEPARATOR_RE = re.compile(r"^\s*-{3,}\s*$")
TAG_PREFIX_RE = re.compile(r"^\{[^}]*\}")


def _strip_accents(text: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)
    )


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", _strip_accents(text).strip().lower()).strip(" :")


# --------------------------------------------------------------------------- alias
KEY_ALIASES: dict[str, str] = {}


def _alias(canonical: str, *names: str) -> None:
    for name in names:
        KEY_ALIASES[_norm(name)] = canonical


_alias("item class", "item class", "clase de objeto", "clase del objeto")
_alias("rarity", "rarity", "rareza")
_alias("item level", "item level", "nivel de objeto", "nivel del objeto")
_alias(
    "stack size",
    "stack size",
    "tamano de la pila",
    "tamano de pila",
    "talla de la pila",
)
_alias("sockets", "sockets", "engarces", "ranuras")
_alias("quality", "quality", "calidad")
_alias("physical damage", "physical damage", "dano fisico")
_alias("elemental damage", "elemental damage", "dano elemental")
_alias("chaos damage", "chaos damage", "dano de caos", "dano caotico")
_alias(
    "critical strike chance",
    "critical strike chance",
    "probabilidad de golpe critico",
    "probabilidad de critico",
    "indice de golpe critico",
)
_alias(
    "critical strike multiplier",
    "critical strike multiplier",
    "multiplicador de golpe critico",
    "multiplicador de critico",
)
_alias("attacks per second", "attacks per second", "ataques por segundo")
_alias("weapon range", "weapon range", "alcance del arma")
_alias("armour", "armour", "armor", "armadura")
_alias("evasion rating", "evasion rating", "indice de evasion", "evasion")
_alias("energy shield", "energy shield", "escudo de energia")
_alias("ward", "ward", "guarda", "proteccion", "resguardo")
_alias("block chance", "block chance", "probabilidad de bloqueo", "bloqueo")
_alias("spirit", "spirit", "espiritu")
_alias("stun threshold", "stun threshold", "umbral de aturdimiento")
_alias("reload time", "reload time", "tiempo de recarga")
_alias("reload", "reload", "recarga")
_alias("levelreq", "levelreq", "level req", "nivel requerido", "nivel req")
_alias("level", "level", "nivel")
_alias("requires", "requires", "requiere", "requisitos", "requisito")
_alias("reservation", "reservation", "reserva", "reservacion")
_alias("cooldown", "cooldown", "tiempo de reutilizacion", "enfriamiento")
_alias("cast time", "cast time", "tiempo de lanzamiento")
_alias("damage effectiveness", "damage effectiveness", "efectividad del dano")
_alias("radius", "radius", "radio")
_alias("limit", "limit", "limite")
_alias("mana", "mana")
_alias("life", "life", "vida")
_alias("experience", "experience", "experiencia")
_alias(
    "grants skill",
    "grants skill",
    "otorga habilidad",
    "otorga la habilidad",
    "concede habilidad",
    "concede la habilidad",
)
_alias("attack time", "attack time", "tiempo de ataque")
_alias("increased attack speed", "increased attack speed", "velocidad de ataque aumentada")
_alias("reduced attack speed", "reduced attack speed", "velocidad de ataque reducida")
_alias("area of effect radius", "area of effect radius", "radio de efecto de area")
_alias("duration", "duration", "duracion")
_alias("cost", "cost", "coste", "costo")
_alias("note", "note", "nota")
_alias("requirements", "requirements", "requisitos", "requisito", "requiere")

REQ_ALIASES: dict[str, str] = {}
for _canon, _names in {
    "level": ("level", "levelreq", "level req", "nivel", "nivel requerido", "nivel req"),
    "str": ("str", "strength", "fuerza", "fue"),
    "dex": ("dex", "dexterity", "destreza", "des"),
    "int": ("int", "intelligence", "inteligencia"),
    "omni": ("omni", "omnisciencia"),
}.items():
    for _n in _names:
        REQ_ALIASES[_norm(_n)] = _canon

RARITY_ALIASES: dict[str, str] = {}
for _canon, _names in {
    "Normal": ("normal", "comun"),
    "Magic": ("magic", "magico", "magica"),
    "Rare": ("rare", "raro", "rara"),
    "Unique": ("unique", "unico", "unica"),
    "Currency": (
        "currency",
        "objetos monetarios",
        "objeto monetario",
        "monedas",
        "moneda",
    ),
    "Gem": ("gem", "gema"),
    "Divination Card": ("divination card", "carta de adivinacion", "carta adivinacion"),
    "Quest Item": (
        "quest item",
        "mision",
        "misiones",
        "objeto de mision",
        "objeto de misiones",
        "objetos de mision",
        "objetos de misiones",
    ),
}.items():
    for _n in _names:
        RARITY_ALIASES[_norm(_n)] = _canon

FLAG_NAMES: dict[str, str] = {}
for _canon, _names in {
    "Corrupted": ("corrupted", "corrupto", "corrupta", "corrompido", "corrompida"),
    "Unidentified": ("unidentified", "sin identificar", "no identificado", "no identificada"),
    "Mirrored": ("mirrored", "reflejado", "reflejada"),
    "Split": ("split", "dividido", "dividida"),
    "Sanctified": ("sanctified", "santificado", "santificada"),
    "Fractured": ("fractured", "fracturado", "fracturada"),
    "Synthesised": ("synthesised", "sintetizado", "sintetizada"),
    "Vestigial": ("vestigial",),
    "Mutated": ("mutated", "mutado", "mutada"),
    "Desecrated": ("desecrated", "desecrado", "desecrada"),
    "Forgemarked": ("forgemarked", "marcado por la forja", "marcada por la forja"),
    "Bloodbound": ("bloodbound", "vinculado a la sangre", "vinculada a la sangre"),
    "Recombinant": ("recombinant", "recombinado"),
    "Foulborn": ("foulborn",),
    "Foil": ("foil",),
}.items():
    for _n in _names:
        FLAG_NAMES[_norm(_n)] = _canon

PROPERTY_KEYS = {
    "quality",
    "physical damage",
    "elemental damage",
    "chaos damage",
    "critical strike chance",
    "critical strike multiplier",
    "attacks per second",
    "weapon range",
    "armour",
    "evasion rating",
    "energy shield",
    "ward",
    "block chance",
    "spirit",
    "stun threshold",
    "reload time",
    "reload",
    "item level",
    "stack size",
    "levelreq",
    "level",
    "requires",
    "reservation",
    "cooldown",
    "cast time",
    "damage effectiveness",
    "radius",
    "limit",
    "mana",
    "life",
    "experience",
    "sockets",
    "grants skill",
    "attack time",
    "increased attack speed",
    "reduced attack speed",
    "area of effect radius",
    "duration",
    "cost",
}

DESCRIPTION_PREFIXES = (
    "right click",
    "left click",
    "shift click",
    "ctrl click",
    "alt click",
    "shift +",
    "ctrl +",
    "alt +",
    "hold ",
    "place ",
    "use ",
    "can be ",
    "removes ",
    "opens ",
    "creates ",
    "adds ",
    "combines ",
    "travel to ",
    "take you ",
    "right-click",
    "left-click",
    "shift-click",
    "haz clic",
    "clic derecho",
    "clic izquierdo",
    "click derecho",
    "click izquierdo",
    "shift + clic",
    "mayus + clic",
    "ctrl + clic",
    "manten ",
    "manten presionado",
    "coloca",
    "coloque",
    "suelta",
    "usa ",
    "usar ",
    "se puede ",
    "puede ",
    "elimina",
    "retira",
    "abre",
    "crea",
    "anade",
    "combina",
    "viaja",
    "te lleva",
    "para usar",
)


def _canon_key(key: str) -> str:
    n = _norm(key)
    return KEY_ALIASES.get(n, n)


def _canon_rarity(raw: str | None) -> str:
    if not raw or not raw.strip():
        return "Normal"
    n = _norm(raw)
    if n in RARITY_ALIASES:
        return RARITY_ALIASES[n]
    return raw.strip().title()


def _is_flag_line(line: str) -> str | None:
    return FLAG_NAMES.get(_norm(line.strip().strip(".")))


def _is_warning_line(line: str) -> bool:
    """Avisos del tooltip del juego (p. ej. objeto que el personaje no puede usar)."""
    n = _norm(line)
    if not n:
        return False
    return (
        "no puedes usar este objeto" in n
        or "no puedes equipar" in n
        or "no se puede usar este objeto" in n
        or "estadisticas seran ignoradas" in n
        or "cannot use this item" in n
        or "you cannot use this item" in n
        or "you can't use this item" in n
        or "cannot equip" in n
        or "stats will be ignored" in n
    )


def _clean_line(line: str) -> str:
    return TAG_PREFIX_RE.sub("", line).strip()


def _split_sections(lines: list[str]) -> list[list[str]]:
    sections: list[list[str]] = [[]]
    for line in lines:
        if SEPARATOR_RE.match(line):
            sections.append([])
        else:
            sections[-1].append(line)
    return [s for s in sections if any(x.strip() for x in s)]


def _parse_int(value: str) -> int | None:
    m = re.search(r"[+-]?\d+", value.replace(",", ""))
    return int(m.group(0)) if m else None


def _parse_requirements_inline(value: str) -> dict[str, int]:
    """Parsea requisitos en una sola línea, p. ej. 'Requiere: Nivel 6'."""
    text = _strip_accents(value).lower()
    req: dict[str, int] = {}
    m = re.search(r"(?:nivel|level)\s*(\d+)", text)
    if m:
        req["level"] = int(m.group(1))
    for pattern, key in (
        (r"(\d+)\s*(?:de\s+)?(?:fuerza|fue|str|strength)\b", "str"),
        (r"(\d+)\s*(?:de\s+)?(?:destreza|des|dex|dexterity)\b", "dex"),
        (r"(\d+)\s*(?:de\s+)?(?:inteligencia|int|intelligence)\b", "int"),
    ):
        mm = re.search(pattern, text)
        if mm:
            req[key] = int(mm.group(1))
    return req


def _parse_stack(value: str) -> tuple[int | None, int | None]:
    nums = re.findall(r"\d+", value)
    if not nums:
        return None, None
    cur = int(nums[0])
    mx = int(nums[1]) if len(nums) > 1 else None
    return cur, mx


def _is_description_start(line: str) -> bool:
    n = _norm(line)
    return any(n.startswith(p) for p in DESCRIPTION_PREFIXES)


def _looks_like_type_line(line: str, name: str, base_type: str) -> bool:
    """Determina si una línea suelta es el tipo/base y no un modificador."""
    raw = line.strip()
    if not raw or ":" in raw or _is_flag_line(raw) or _is_warning_line(raw):
        return False
    norm = _norm(raw)
    if norm in (_norm(name), _norm(base_type)):
        return True
    if any(ch.isdigit() for ch in raw) or "%" in raw:
        return False
    if raw.endswith((".", "!", "?", "…")):
        return False
    words = raw.split()
    if len(words) > 4 or len(raw) > 40:
        return False
    first = _norm(words[0])
    if first in {
        "otorga",
        "concede",
        "gana",
        "ganas",
        "anade",
        "agrega",
        "aumenta",
        "incrementa",
        "reduce",
        "disminuye",
        "tiene",
        "haz",
        "coloca",
        "elimina",
        "grants",
        "gains",
        "adds",
        "increases",
        "reduces",
        "has",
        "cannot",
    }:
        return False
    return True


def _looks_like_flavor_text(lines: list[str]) -> bool:
    """Detecta texto de ambientación (sin números ni claves) de un objeto."""
    if not lines:
        return False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if ":" in stripped or "%" in stripped or any(ch.isdigit() for ch in stripped):
            return False
        if _is_flag_line(stripped) or _is_warning_line(stripped):
            return False
    return any(l.strip().endswith((".", "!", "?", "…")) for l in lines)


HEADING_NAMES = {
    "implicit": "Implicit Modifiers",
    "explicit": "Explicit",
    "rune": "Rune Modifiers",
    "enchant": "Enchant Modifiers",
    "desecrated": "Desecrated Modifiers",
    "bonded": "Bonded Modifiers",
    "crucible": "Crucible Modifiers",
    "scourge": "Scourge Modifiers",
    "fractured": "Fractured Modifiers",
    "sanctified": "Sanctified Modifiers",
    "mutated": "Mutated Modifiers",
    "veiled": "Veiled Modifiers",
    "crafted": "Crafted Modifiers",
    "cosmetic": "Cosmetic Modifiers",
    "utility": "Utility Modifiers",
}

SPANISH_HEADING_NAMES = {
    "implicitos": "Implicit Modifiers",
    "implicito": "Implicit Modifiers",
    "implicitas": "Implicit Modifiers",
    "explicitos": "Explicit",
    "explicito": "Explicit",
    "explicitas": "Explicit",
    "runa": "Rune Modifiers",
    "runas": "Rune Modifiers",
    "encantamiento": "Enchant Modifiers",
    "encantamientos": "Enchant Modifiers",
    "desecrados": "Desecrated Modifiers",
    "desecrado": "Desecrated Modifiers",
    "vinculados": "Bonded Modifiers",
    "fracturados": "Fractured Modifiers",
    "fracturado": "Fractured Modifiers",
    "santificados": "Sanctified Modifiers",
    "santificado": "Sanctified Modifiers",
    "mutados": "Mutated Modifiers",
    "artesanales": "Crafted Modifiers",
    "artesanal": "Crafted Modifiers",
    "velados": "Veiled Modifiers",
}


def _heading_name(line: str) -> str | None:
    raw = line.strip().rstrip(":").strip()
    if not raw:
        return None
    n = _norm(raw)
    m = re.match(
        r"^(implicit|explicit|rune|enchant|desecrated|bonded|crucible|scourge|"
        r"fractured|sanctified|mutated|veiled|crafted|cosmetic|utility)\s+"
        r"(?:modifiers?|mods?)$",
        n,
    )
    if m:
        return HEADING_NAMES[m.group(1)]
    m = re.match(r"^(?:modificadores|mods)\s+(?:de\s+)?(.+)$", n)
    if m:
        rest = m.group(1).strip()
        if rest in SPANISH_HEADING_NAMES:
            return SPANISH_HEADING_NAMES[rest]
    return None


def _canon_req_key(key: str) -> str | None:
    return REQ_ALIASES.get(_norm(key))


def _parse_requirements(lines: list[str]) -> dict[str, int]:
    req: dict[str, int] = {}
    for line in lines:
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        kk = _canon_req_key(k)
        if kk:
            n = _parse_int(v)
            if n is not None:
                req[kk] = n
    return req


def _looks_like_property_section(lines: list[str]) -> bool:
    if not lines:
        return False
    for line in lines:
        if ":" not in line:
            return False
        k, v = line.split(":", 1)
        if not k.strip() or not v.strip():
            return False
        ck = _canon_key(k)
        if ck not in PROPERTY_KEYS and _canon_req_key(k) is None:
            return False
    return True


def _convert_pob_flat(lines: list[str]) -> list[list[str]] | None:
    """Convierte el formato interno plano de Path of Building a secciones."""
    lowered = [l.strip().lower() for l in lines]
    markers = ("implicits:", "levelreq:", "item level:", "quality:", "socket", "stack size:")
    if not any(any(l.startswith(m) for m in markers) for l in lowered):
        return None

    header: list[str] = []
    properties: list[str] = []
    requirements: list[str] = []
    socket_lines: list[str] = []
    ilvl_lines: list[str] = []
    stack_lines: list[str] = []
    implicit_lines: list[str] = []
    other_groups: list[tuple[str, list[str]]] = []
    explicit_lines: list[str] = []

    pending: tuple[str, list[str]] | None = None
    remaining = 0
    started_meta = False

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        low = line.lower()
        if not started_meta and (
            low.startswith("item class:")
            or low.startswith("rarity:")
            or (
                (not header or len(header) < 3)
                and not any(low.startswith(m) for m in markers)
                and ":" not in line
            )
        ):
            if (
                not (low.startswith("item class:") or low.startswith("rarity:"))
                and header
                and any(h.lower().startswith("rarity:") for h in header)
            ):
                name_count = sum(
                    1
                    for h in header
                    if not h.lower().startswith(("item class:", "rarity:"))
                )
                if name_count >= 2:
                    started_meta = True
                else:
                    header.append(line)
                    continue
            else:
                header.append(line)
                continue

        if low.startswith("item level:"):
            ilvl_lines.append(line)
            started_meta = True
            continue
        if low.startswith("quality:"):
            properties.append(line)
            started_meta = True
            continue
        if low.startswith(("levelreq:", "level req:")):
            requirements.append("Level: " + line.split(":", 1)[1].strip())
            started_meta = True
            continue
        if low.startswith("sockets:"):
            socket_lines.append(line)
            started_meta = True
            continue
        if low.startswith("stack size:"):
            stack_lines.append(line)
            started_meta = True
            continue
        if low.startswith("implicits:"):
            remaining = _parse_int(line.split(":", 1)[1]) or 0
            started_meta = True
            pending = None
            continue
        if (
            re.match(r"^[A-Za-z][A-Za-z /()-]*:\s*\d+$", line)
            and _canon_key(line.split(":", 1)[0]) not in PROPERTY_KEYS
            and started_meta
        ):
            count = _parse_int(line.split(":", 1)[1]) or 0
            if count > 0:
                pending = (line.split(":", 1)[0].strip().title(), [])
                other_groups.append(pending)
                remaining = count
                continue
        if ":" in line:
            k, _v = line.split(":", 1)
            if _canon_key(k) in PROPERTY_KEYS:
                properties.append(line)
                continue

        if remaining > 0:
            if pending is not None:
                pending[1].append(line)
            else:
                implicit_lines.append(line)
            remaining -= 1
            if remaining == 0:
                pending = None
            continue
        pending = None
        explicit_lines.append(line)

    if not header:
        return None

    sections: list[list[str]] = [header]
    name_lines = [
        h for h in header if not h.lower().startswith(("item class:", "rarity:"))
    ]
    base = name_lines[-1] if name_lines else ""
    props = ([base] if base else []) + properties
    if props:
        sections.append(props)
    if requirements:
        sections.append(["Requirements:"] + requirements)
    if socket_lines:
        sections.append(socket_lines)
    if ilvl_lines:
        sections.append(ilvl_lines)
    if stack_lines:
        sections.append(stack_lines)
    if implicit_lines:
        sections.append(["Implicit Modifiers:"] + implicit_lines)
    for gname, glines in other_groups:
        if glines:
            sections.append([gname + ":"] + glines)
    if explicit_lines:
        sections.append(explicit_lines)
    return sections


def parse_item(raw: str) -> dict[str, Any] | None:
    """Convierte el texto de un objeto copiado del juego en un diccionario."""
    if not raw or not isinstance(raw, str):
        return None
    text = raw.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if len(text) < 5 or len(text) > 100_000:
        return None

    lines = [line.rstrip() for line in text.split("\n")]
    has_separators = any(SEPARATOR_RE.match(line) for line in lines)
    if has_separators:
        sections = _split_sections(lines)
    else:
        flat_sections = _convert_pob_flat(lines)
        sections = flat_sections if flat_sections is not None else [lines]
    if not sections:
        return None

    header = sections[0]
    item_class: str | None = None
    rarity_raw: str | None = None
    item_level: int | None = None
    names: list[str] = []
    warnings: list[str] = []

    for line in header:
        stripped = line.strip()
        if not stripped:
            continue
        if _is_warning_line(stripped):
            if stripped not in warnings:
                warnings.append(stripped)
            continue
        if ":" in stripped:
            k, v = stripped.split(":", 1)
            ck = _canon_key(k)
            if ck == "item class":
                item_class = v.strip() or None
            elif ck == "rarity":
                rarity_raw = v.strip() or None
            elif ck == "item level":
                item_level = _parse_int(v)
            continue
        names.append(stripped)

    if rarity_raw is None and not item_class:
        return None

    # Algunos objetos (p. ej. no usables) traen el aviso en la cabecera y el
    # nombre/base reales en la sección siguiente.
    consumed_section: int | None = None
    if not names and len(sections) > 1:
        for idx in range(1, len(sections)):
            candidate = [l.strip() for l in sections[idx] if l.strip()]
            if not candidate:
                continue
            if all(
                ":" not in l
                and not _is_flag_line(l)
                and not _is_warning_line(l)
                and not _is_description_start(l)
                and not l.endswith(".")
                for l in candidate
            ):
                names = candidate[:2]
                consumed_section = idx
                break
    if not names:
        names = [rarity_raw or "Objeto"]

    rarity = _canon_rarity(rarity_raw)

    name = names[0]
    base_type = names[1] if len(names) > 1 else names[0]
    m = re.match(r"^(Rare|Unique|Magic|Normal)\s+(.+)$", name, re.IGNORECASE)
    if m:
        if len(names) > 1 and m.group(2).strip().lower() == base_type.lower():
            name = base_type
        elif len(names) == 1:
            name = m.group(2).strip()
            base_type = name

    quality: int | None = None
    stack_size: int | None = None
    max_stack_size: int | None = None
    sockets: list[str] = []
    requirements: dict[str, int] = {}
    properties: list[dict[str, str]] = []
    granted_skills: list[str] = []
    mods: list[str] = []
    mod_groups: list[dict[str, Any]] = []
    flags: list[str] = []
    note: str | None = None
    description_lines: list[str] = []
    flavor_lines: list[str] = []
    type_line: str | None = None
    current_group: dict[str, Any] | None = None
    seen_item_level = item_level is not None
    in_mods = False
    is_currency_like = rarity in ("Currency", "Divination Card")

    def add_flag(flag: str) -> None:
        if flag not in flags:
            flags.append(flag)

    def add_mod(line: str, group: str | None = None) -> None:
        nonlocal current_group
        clean = _clean_line(line)
        if not clean:
            return
        if group is not None:
            current_group = {"name": group, "mods": []}
            mod_groups.append(current_group)
        if current_group is None:
            current_group = {"name": "Explicit", "mods": []}
            mod_groups.append(current_group)
        mods.append(clean)
        current_group["mods"].append(clean)
        if ":" in clean:
            k, v = clean.split(":", 1)
            if _canon_key(k) == "grants skill":
                skill = v.strip()
                if skill and skill not in granted_skills:
                    granted_skills.append(skill)

    def add_property(key_raw: str, value: str) -> None:
        nonlocal quality
        ck = _canon_key(key_raw)
        properties.append({"name": key_raw.strip(), "key": ck, "value": value.strip()})
        if ck == "quality":
            quality = _parse_int(value)
        elif ck in ("levelreq",):
            n = _parse_int(value)
            if n is not None:
                requirements["level"] = n

    def handle_pre_mod_line(line: str) -> None:
        flag = _is_flag_line(line)
        if flag:
            add_flag(flag)
            return
        low = _norm(line)
        if low.startswith("note:"):
            return
        if ":" not in line:
            add_mod(line)
            return
        k, v = line.split(":", 1)
        ck = _canon_key(k)
        if ck == "grants skill":
            add_mod(line, group="Granted Skill")
            return
        if ck == "note":
            return
        if ck == "sockets":
            rest = v.strip()
            sockets.extend([tok for tok in re.split(r"\s+", rest) if tok])
            return
        if ck == "requirements" or ck == "item level":
            return
        req_key = _canon_req_key(k)
        if req_key:
            n = _parse_int(v)
            if n is not None:
                requirements[req_key] = n
            return
        if not is_currency_like and ck in PROPERTY_KEYS:
            add_property(k, v)
            return
        add_mod(line)

    for sec_idx, sec in enumerate(sections[1:], start=1):
        if consumed_section is not None and sec_idx == consumed_section:
            continue
        sec_lines = [l.strip() for l in sec if l.strip()]
        if not sec_lines:
            continue
        warn_here = [l for l in sec_lines if _is_warning_line(l)]
        if warn_here:
            for w in warn_here:
                if w not in warnings:
                    warnings.append(w)
            sec_lines = [l for l in sec_lines if not _is_warning_line(l)]
            if not sec_lines:
                continue
        first = sec_lines[0]

        first_key = None
        first_val = None
        if ":" in first:
            first_key, first_val = first.split(":", 1)
            first_key = first_key.strip()
            first_val = first_val.strip()
        first_ck = _canon_key(first_key) if first_key is not None else None
        first_req = _canon_req_key(first_key) if first_key is not None else None

        # Requisitos ("Requisitos:" + líneas, o "Requiere: Nivel 6" en una línea)
        if first_ck in ("requirements", "requires") or (
            first_key is None and _norm(first) in ("requisitos", "requisito", "requiere")
        ):
            if first_val:
                requirements.update(_parse_requirements_inline(first_val))
            requirements.update(_parse_requirements(sec_lines[1:]))
            continue

        # Nivel de objeto
        if first_ck == "item level":
            item_level = _parse_int(first_val or "")
            seen_item_level = True
            in_mods = True
            current_group = None
            continue

        # Tamaño de pila
        if first_ck == "stack size":
            stack_size, max_stack_size = _parse_stack(first_val or "")
            continue

        # Engarces / ranuras
        if first_ck == "sockets":
            rest = first_val or ""
            sockets.extend([tok for tok in re.split(r"\s+", rest) if tok])
            for line in sec_lines[1:]:
                flag = _is_flag_line(line)
                if flag:
                    add_flag(flag)
                elif ":" in line:
                    k, v = line.split(":", 1)
                    if _canon_key(k) == "note":
                        note = v.strip()
                    else:
                        add_property(k, v)
            continue

        # Nota
        if first_ck == "note":
            note = (first_val or "").strip()
            continue

        # Sección solo de flags
        flag_vals = [_is_flag_line(l) for l in sec_lines]
        if all(f is not None for f in flag_vals):
            for f in flag_vals:
                if f:
                    add_flag(f)
            continue

        # Encabezado de grupo de modificadores
        heading = _heading_name(first)
        if heading:
            in_mods = True
            current_group = {"name": heading, "mods": []}
            mod_groups.append(current_group)
            for line in sec_lines[1:]:
                flag = _is_flag_line(line)
                if flag:
                    add_flag(flag)
                    continue
                if ":" in line and _canon_key(line.split(":", 1)[0]) == "note":
                    note = line.split(":", 1)[1].strip()
                    continue
                clean = _clean_line(line)
                if not clean:
                    continue
                mods.append(clean)
                current_group["mods"].append(clean)
                if ":" in clean and _canon_key(clean.split(":", 1)[0]) == "grants skill":
                    skill = clean.split(":", 1)[1].strip()
                    if skill and skill not in granted_skills:
                        granted_skills.append(skill)
            continue

        # Descripción (monedas, runas, cartas, gemas...)
        if _is_description_start(first) or any(
            _is_description_start(line) for line in sec_lines[1:]
        ):
            description_lines.extend(sec_lines)
            continue

        # Texto de ambientación (no es un modificador)
        if _looks_like_flavor_text(sec_lines):
            flavor_lines.extend(sec_lines)
            continue

        # Línea de tipo/base seguida de propiedades o mods (armas, runas, gemas...)
        if (
            not in_mods
            and type_line is None
            and not seen_item_level
            and _looks_like_type_line(first, name, base_type)
        ):
            type_line = first
            for line in sec_lines[1:]:
                handle_pre_mod_line(line)
            continue

        # Sección de propiedades "Clave: valor"
        if not in_mods and _looks_like_property_section(sec_lines):
            for line in sec_lines:
                flag = _is_flag_line(line)
                if flag:
                    add_flag(flag)
                    continue
                if ":" not in line:
                    add_mod(line)
                    continue
                k, v = line.split(":", 1)
                ck = _canon_key(k)
                if ck == "note":
                    note = v.strip()
                elif ck == "grants skill":
                    add_mod(line, group="Granted Skill")
                elif _canon_req_key(k):
                    add_property(k, v)
                    req_key = _canon_req_key(k)
                    if req_key:
                        n = _parse_int(v)
                        if n is not None:
                            requirements[req_key] = n
                else:
                    add_property(k, v)
            continue

        # Resto: modificadores
        in_mods = True
        current_group = None
        for line in sec_lines:
            flag = _is_flag_line(line)
            if flag:
                add_flag(flag)
            elif ":" in line and _canon_key(line.split(":", 1)[0]) == "note":
                note = line.split(":", 1)[1].strip()
            else:
                add_mod(line)

    # Extraer quality de propiedades si no se detectó antes
    if quality is None:
        for prop in properties:
            if prop.get("key") == "quality":
                quality = _parse_int(prop["value"])
                break

    # "Level:" en propiedades de gemas -> requisito de nivel
    if "level" not in requirements:
        for prop in properties:
            if prop.get("key") == "level":
                n = _parse_int(prop["value"])
                if n is not None:
                    requirements["level"] = n
                    break
    if "level" not in requirements:
        m_req = re.search(r"^(?:LevelReq|Nivel requerido):\s*(\d+)", text, re.MULTILINE | re.IGNORECASE)
        if m_req:
            requirements["level"] = int(m_req.group(1))

    if item_level is None:
        m_ilvl = re.search(
            r"^(?:Item Level|Nivel de objeto):\s*(\d+)", text, re.MULTILINE | re.IGNORECASE
        )
        if m_ilvl:
            item_level = int(m_ilvl.group(1))

    normalized_text = "\n".join(line.rstrip() for line in text.split("\n")).strip()
    uid = hashlib.sha1(normalized_text.encode("utf-8")).hexdigest()[:16]

    return {
        "uid": uid,
        "raw": text,
        "item_class": item_class,
        "rarity": rarity,
        "rarity_raw": rarity_raw,
        "warnings": warnings,
        "unusable": bool(warnings),
        "name": name,
        "base_type": base_type,
        "type_line": type_line,
        "item_level": item_level,
        "quality": quality,
        "stack_size": stack_size,
        "max_stack_size": max_stack_size,
        "sockets": sockets,
        "socket_count": len(sockets),
        "requirements": requirements,
        "properties": properties,
        "mods": mods,
        "mod_groups": mod_groups,
        "granted_skills": granted_skills,
        "flags": flags,
        "corrupted": "Corrupted" in flags,
        "unidentified": "Unidentified" in flags,
        "note": note,
        "description": "\n".join(description_lines) if description_lines else None,
        "flavor_text": "\n".join(flavor_lines) if flavor_lines else None,
        "mods_text": "\n".join(mods),
    }
