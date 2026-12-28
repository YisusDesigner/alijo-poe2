"""Interfaz de línea de comandos de Alijo PoE2."""

from __future__ import annotations

import argparse
import json
import signal
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from .parser import parse_item
from .samples import SAMPLE_TAB_NAME, seed_examples
from .storage import StashStore, data_path
from .theme import rarity_label
from .util import item_summary, item_title, print_table


def _store(args) -> StashStore:
    return StashStore(data_path(getattr(args, "data", None)))


def cmd_gui(args) -> int:
    from .gui import run_gui

    return run_gui(getattr(args, "data", None))


def cmd_demo(args) -> int:
    store = _store(args)
    tab = (args.tab or SAMPLE_TAB_NAME).strip()
    added = seed_examples(store, tab, overwrite=args.force)
    if added:
        print(f"Se añadieron {added} objetos de ejemplo en la pestaña «{tab}».")
    else:
        print(
            f"La pestaña «{tab}» ya tiene objetos; usa --force para recargar los ejemplos."
        )
    print(f"Datos: {store.path}")
    return 0


def cmd_capture(args) -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QGuiApplication

    store = _store(args)
    tab = (args.tab or "Sin clasificar").strip()
    store.ensure_tab(tab)

    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
    clip = app.clipboard()
    state = {"last": clip.text()}

    print(f"Capturando objetos en la pestaña «{tab}».")
    print("En el juego: pasa el ratón por un objeto y pulsa Ctrl+C.")
    print("Pulsa Ctrl+C en esta terminal (o ciérrala) para terminar.")
    print(f"Datos: {store.path}")

    def process(text: str) -> None:
        item = parse_item(text)
        if item is None:
            return
        try:
            saved, new = store.add_item(tab, item)
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return
        total = len(store.get_tab(tab)["items"])
        mark = "✓ NUEVO     " if new else "· ya estaba "
        print(
            f"{mark} {item_title(saved)} [{saved.get('rarity', '')}] "
            f"→ «{tab}» ({total} objetos)"
        )
        sys.stdout.flush()

    def check() -> None:
        text = clip.text()
        if text != state["last"]:
            state["last"] = text
            process(text)

    clip.dataChanged.connect(check)
    timer = QTimer()
    timer.setInterval(400)
    timer.timeout.connect(check)
    timer.start()

    signal.signal(signal.SIGINT, lambda *_: app.quit())
    code = app.exec()
    return int(code or 0)


def cmd_tabs(args) -> int:
    store = _store(args)
    print(f"Datos: {store.path}")
    tabs = store.data["tabs"]
    if not tabs:
        print("(no hay pestañas todavía)")
        return 0
    rows = []
    for tab in tabs:
        items = tab.get("items", [])
        rar = Counter(it.get("rarity") or "?" for it in items)
        top = ", ".join(f"{k}:{v}" for k, v in rar.most_common(3))
        rows.append([tab["name"], str(len(items)), tab.get("updated_at") or "", top])
    print_table(["Pestaña", "Objetos", "Actualizada", "Rarezas"], rows)


def cmd_items(args) -> int:
    store = _store(args)
    items: list[tuple[str, dict[str, Any]]] = []
    search = (args.search or "").lower()
    for tab_name, item in store.iter_items(args.tab):
        if args.rarity and (item.get("rarity") or "").lower() != args.rarity.lower():
            continue
        if args.item_class and (item.get("item_class") or "").lower() != args.item_class.lower():
            continue
        if search:
            hay = " ".join(
                str(item.get(k) or "")
                for k in ("name", "base_type", "item_class", "rarity", "mods_text", "raw")
            ).lower()
            if search not in hay:
                continue
        items.append((tab_name, item))
    if args.json:
        out = [{"tab": t, "item": it} for t, it in items]
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if not items:
        print("(sin objetos)")
        return 0
    rows = []
    for tab_name, item in items:
        rows.append(
            [
                item.get("uid", ""),
                tab_name,
                rarity_label(item.get("rarity")),
                item.get("name", ""),
                item.get("base_type", ""),
                str(item.get("item_level") or ""),
                item_summary(item, 2),
            ]
        )
    print_table(
        ["UID", "Pestaña", "Rareza", "Nombre", "Base", "Nivel", "Resumen"],
        rows,
        max_widths={4: 26, 6: 70},
    )
    return 0


def cmd_show(args) -> int:
    store = _store(args)
    matches: list[tuple[str, dict[str, Any]]] = []
    for tab_name, item in store.iter_items(args.tab):
        uid = item.get("uid") or ""
        if uid == args.uid or uid.startswith(args.uid):
            matches.append((tab_name, item))
    if not matches:
        print(f"No se encontró ningún objeto con UID '{args.uid}'.", file=sys.stderr)
        return 1
    for i, (tab_name, item) in enumerate(matches):
        if i:
            print()
        print(f"=== Pestaña: {tab_name} | UID: {item.get('uid')} ===")
        print(item.get("raw", ""))
    return 0


def cmd_summary(args) -> int:
    store = _store(args)
    tabs_sel = [store.get_tab(args.tab)] if args.tab else store.data["tabs"]
    tabs_sel = [t for t in tabs_sel if t]
    items: list[tuple[str, dict[str, Any]]] = [
        (tab["name"], it) for tab in tabs_sel for it in tab.get("items", [])
    ]
    rarities = Counter(it.get("rarity") or "?" for _, it in items)
    classes = Counter(it.get("item_class") or "?" for _, it in items)
    tab_counts = {tab["name"]: len(tab.get("items", [])) for tab in store.data["tabs"]}
    currencies = []
    for tab_name, it in items:
        if it.get("stack_size") is not None:
            currencies.append(
                {
                    "name": it.get("name"),
                    "stack": it.get("stack_size"),
                    "max": it.get("max_stack_size"),
                    "tab": tab_name,
                    "base_type": it.get("base_type"),
                }
            )
    data = {
        "data_path": str(store.path),
        "tabs": tab_counts,
        "total_items": len(items),
        "corrupted": sum(1 for _, it in items if it.get("corrupted")),
        "unidentified": sum(1 for _, it in items if it.get("unidentified")),
        "rarities": dict(rarities.most_common()),
        "classes": dict(classes.most_common(15)),
        "stackables": currencies,
    }
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    print(f"Datos: {store.path}")
    print(f"Pestañas: {len(store.data['tabs'])} | Objetos: {len(items)}")
    if args.tab:
        print(f"Filtrado por pestaña: {args.tab}")
    print(
        "Por rareza:",
        ", ".join(f"{rarity_label(k)}={v}" for k, v in rarities.most_common()),
    )
    print("Por tipo:", ", ".join(f"{k}={v}" for k, v in classes.most_common(10)))
    if currencies:
        print("Apilables:")
        rows = [
            [
                c["tab"],
                str(c["name"]),
                str(c["stack"]) + (f"/{c['max']}" if c["max"] else ""),
            ]
            for c in sorted(
                currencies,
                key=lambda c: (-(c["stack"] or 0), str(c["name"] or "")),
            )
        ]
        print_table(["Pestaña", "Objeto", "Cantidad"], rows)
    return 0


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument(
        "--data",
        default=None,
        help="Ruta al archivo JSON del alijo (por defecto ~/.local/share/alijo-poe2/alijo.json)",
    )

    parser = argparse.ArgumentParser(
        prog="alijo-poe2",
        description="Alijo local de Path of Exile 2: captura objetos y consúltalos.",
    )
    sub = parser.add_subparsers(dest="command")

    p_gui = sub.add_parser("gui", parents=[common], help="Abrir la interfaz gráfica")
    p_gui.set_defaults(func=cmd_gui)

    p_demo = sub.add_parser(
        "demo", parents=[common], help="Cargar objetos de ejemplo en una pestaña"
    )
    p_demo.add_argument("--tab", default=SAMPLE_TAB_NAME, help="Pestaña destino")
    p_demo.add_argument(
        "--force", action="store_true", help="Reemplazar los objetos actuales de la pestaña"
    )
    p_demo.set_defaults(func=cmd_demo)

    p_cap = sub.add_parser(
        "capture", parents=[common], help="Capturar objetos del portapapeles en terminal"
    )
    p_cap.add_argument("--tab", default="Sin clasificar", help="Pestaña destino")
    p_cap.set_defaults(func=cmd_capture)

    p_tabs = sub.add_parser("tabs", parents=[common], help="Listar pestañas")
    p_tabs.set_defaults(func=cmd_tabs)

    p_items = sub.add_parser("items", parents=[common], help="Listar/buscar objetos")
    p_items.add_argument("--tab", default=None)
    p_items.add_argument("-s", "--search", default=None)
    p_items.add_argument("--rarity", default=None)
    p_items.add_argument("--class", dest="item_class", default=None)
    p_items.add_argument("--json", action="store_true")
    p_items.set_defaults(func=cmd_items)

    p_show = sub.add_parser("show", parents=[common], help="Mostrar un objeto por UID")
    p_show.add_argument("uid")
    p_show.add_argument("--tab", default=None)
    p_show.set_defaults(func=cmd_show)

    p_sum = sub.add_parser("summary", parents=[common], help="Resumen del alijo")
    p_sum.add_argument("--tab", default=None)
    p_sum.add_argument("--json", action="store_true")
    p_sum.set_defaults(func=cmd_summary)

    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        argv = ["gui"]
    elif argv[0].startswith("-"):
        # Opciones globales sueltas: asumimos GUI
        if argv[0] in ("-h", "--help"):
            build_parser().print_help()
            return 0
        argv = ["gui"] + argv

    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
