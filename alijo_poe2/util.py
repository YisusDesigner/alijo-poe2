"""Utilidades de formato para CLI y GUI."""

from __future__ import annotations

from typing import Any


def item_summary(item: dict[str, Any], max_mods: int = 2) -> str:
    parts: list[str] = []
    if item.get("stack_size") is not None:
        mx = item.get("max_stack_size")
        parts.append(f"x{item['stack_size']}" + (f"/{mx}" if mx else ""))
    if item.get("item_level") is not None:
        parts.append(f"ilvl {item['item_level']}")
    if item.get("quality"):
        parts.append(f"q{item['quality']}%")
    if item.get("socket_count"):
        n = int(item["socket_count"])
        parts.append(f"{n} hueco{'s' if n != 1 else ''}")
    if item.get("corrupted"):
        parts.append("corrupto")
    if item.get("unidentified"):
        parts.append("sin identificar")
    mods = item.get("mods") or []
    if mods:
        shown = " · ".join(mods[:max_mods])
        if len(mods) > max_mods:
            shown += f" (+{len(mods) - max_mods})"
        parts.append(shown)
    return " | ".join(parts)


def item_title(item: dict[str, Any]) -> str:
    name = item.get("name") or "?"
    base = item.get("base_type") or ""
    if base and base != name:
        return f"{name} ({base})"
    return name


def mods_preview(item: dict[str, Any], max_mods: int = 3) -> str:
    mods = [m for m in (item.get("mods") or []) if not m.lower().startswith("grants skill:")]
    if mods:
        shown = " · ".join(mods[:max_mods])
        if len(mods) > max_mods:
            shown += f" (+{len(mods) - max_mods})"
        return shown
    if item.get("granted_skills"):
        return "Otorga: " + ", ".join(item["granted_skills"][:2])
    if item.get("stack_size") is not None:
        mx = item.get("max_stack_size")
        return f"x{item['stack_size']}" + (f"/{mx}" if mx else "")
    desc = item.get("description")
    if desc:
        return desc.replace("\n", " ")[:100]
    return ""


def print_table(headers: list[str], rows: list[list[str]], max_widths: dict[int, int] | None = None) -> None:
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    if max_widths:
        for i, w in max_widths.items():
            widths[i] = min(widths[i], w)

    def fmt_row(row):
        cells = []
        for i, cell in enumerate(row):
            c = str(cell).replace("\n", " ")
            if i in widths and len(c) > widths[i]:
                c = c[: max(0, widths[i] - 1)] + "…"
            cells.append(c.ljust(widths[i]))
        return "  ".join(cells).rstrip()

    print(fmt_row(headers))
    print("  ".join("-" * w for w in widths))
    for row in rows:
        print(fmt_row(row))
