"""Almacenamiento local del alijo (JSON)."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from .parser import parse_item

DEFAULT_DATA_PATH = Path.home() / ".local" / "share" / "alijo-poe2" / "alijo.json"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def data_path(override: str | None = None) -> Path:
    env = os.environ.get("ALIJO_POE2_DATA")
    if override:
        return Path(override).expanduser()
    if env:
        return Path(env).expanduser()
    return DEFAULT_DATA_PATH


class StashStore:
    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path else data_path()
        self.data: dict[str, Any] = {"version": 1, "updated_at": None, "tabs": []}
        self.load()

    # ------------------------------------------------------------------ carga
    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict) and isinstance(data.get("tabs"), list):
                self.data = data
                self._normalize()
                self._reparse_items()
                return
        except Exception:
            pass
        # Intentar con la copia de seguridad
        bak = self.path.with_suffix(self.path.suffix + ".bak")
        if bak.exists():
            try:
                with open(bak, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, dict) and isinstance(data.get("tabs"), list):
                    self.data = data
                    self._normalize()
                    self._reparse_items()
                    return
            except Exception:
                pass
        self.data = {"version": 1, "updated_at": None, "tabs": []}

    def _reparse_items(self) -> None:
        """Reinterpreta los objetos desde su texto crudo con el parser actual."""
        for tab in self.data.get("tabs", []):
            new_items = []
            for item in tab.get("items", []):
                raw = item.get("raw")
                parsed = parse_item(raw) if isinstance(raw, str) else None
                if parsed is not None:
                    for key in ("captured_at", "updated_at"):
                        if key in item:
                            parsed[key] = item[key]
                    item = parsed
                new_items.append(item)
            tab["items"] = new_items

    def reparse_all(self, save: bool = True) -> int:
        count = sum(len(t.get("items", [])) for t in self.data.get("tabs", []))
        self._reparse_items()
        if save:
            self.save()
        return count

    def _normalize(self) -> None:
        self.data.setdefault("version", 1)
        self.data.setdefault("tabs", [])
        for tab in self.data["tabs"]:
            tab.setdefault("items", [])
            tab.setdefault("name", "Sin nombre")
            tab.setdefault("updated_at", None)
            tab.setdefault("created_at", None)

    # ------------------------------------------------------------------ guardado
    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.data["updated_at"] = now_iso()
        payload = json.dumps(self.data, ensure_ascii=False, indent=2)
        # Copia de seguridad del archivo anterior
        if self.path.exists():
            try:
                shutil.copy2(self.path, self.path.with_suffix(self.path.suffix + ".bak"))
            except Exception:
                pass
        fd, tmp_name = tempfile.mkstemp(
            prefix=self.path.name + ".", suffix=".tmp", dir=str(self.path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(payload)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_name, self.path)
        finally:
            if os.path.exists(tmp_name):
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass

    # ------------------------------------------------------------------ pestañas
    def tab_names(self) -> list[str]:
        return [tab["name"] for tab in self.data["tabs"]]

    def get_tab(self, name: str) -> dict[str, Any] | None:
        for tab in self.data["tabs"]:
            if tab["name"] == name:
                return tab
        return None

    def ensure_tab(self, name: str) -> dict[str, Any]:
        tab = self.get_tab(name)
        if tab is None:
            tab = {
                "name": name,
                "created_at": now_iso(),
                "updated_at": now_iso(),
                "items": [],
            }
            self.data["tabs"].append(tab)
            self.save()
        return tab

    def create_tab(self, name: str) -> dict[str, Any]:
        name = name.strip()
        if not name:
            raise ValueError("El nombre de la pestaña no puede estar vacío")
        if self.get_tab(name):
            raise ValueError(f"Ya existe una pestaña llamada '{name}'")
        return self.ensure_tab(name)

    def rename_tab(self, old: str, new: str) -> None:
        new = new.strip()
        if not new:
            raise ValueError("El nombre nuevo no puede estar vacío")
        tab = self.get_tab(old)
        if tab is None:
            raise KeyError(f"No existe la pestaña '{old}'")
        if old != new and self.get_tab(new):
            raise ValueError(f"Ya existe una pestaña llamada '{new}'")
        tab["name"] = new
        tab["updated_at"] = now_iso()
        self.save()

    def delete_tab(self, name: str) -> bool:
        tab = self.get_tab(name)
        if tab is None:
            return False
        self.data["tabs"].remove(tab)
        self.save()
        return True

    def clear_tab(self, name: str) -> bool:
        tab = self.get_tab(name)
        if tab is None:
            return False
        tab["items"] = []
        tab["updated_at"] = now_iso()
        self.save()
        return True

    # ------------------------------------------------------------------ objetos
    def add_item(
        self, tab_name: str, raw_or_item: str | dict[str, Any]
    ) -> tuple[dict[str, Any], bool]:
        """Añade un objeto a una pestaña. Devuelve (objeto, es_nuevo)."""
        tab_name = tab_name.strip() or "Sin clasificar"
        if isinstance(raw_or_item, dict):
            item = raw_or_item
        else:
            item = parse_item(raw_or_item)
            if item is None:
                raise ValueError("El texto no parece un objeto de Path of Exile")
        tab = self.ensure_tab(tab_name)
        for existing in tab["items"]:
            if existing.get("uid") == item["uid"] and existing.get("raw") == item["raw"]:
                existing["captured_at"] = now_iso()
                existing["updated_at"] = now_iso()
                item = existing
                new = False
                break
        else:
            item = dict(item)
            item["captured_at"] = now_iso()
            item["updated_at"] = now_iso()
            tab["items"].append(item)
            new = True
        tab["updated_at"] = now_iso()
        self.save()
        return item, new

    def remove_item(self, tab_name: str, uid: str) -> bool:
        tab = self.get_tab(tab_name)
        if tab is None:
            return False
        before = len(tab["items"])
        tab["items"] = [it for it in tab["items"] if it.get("uid") != uid]
        if len(tab["items"]) != before:
            tab["updated_at"] = now_iso()
            self.save()
            return True
        return False

    def iter_items(self, tab_name: str | None = None):
        tabs = self.data["tabs"]
        if tab_name:
            tab = self.get_tab(tab_name)
            tabs = [tab] if tab else []
        for tab in tabs:
            for item in tab["items"]:
                yield tab["name"], item

    def find_by_uid(self, uid: str) -> list[tuple[str, dict[str, Any]]]:
        return [(t, it) for t, it in self.iter_items() if it.get("uid") == uid]

    def totals(self) -> dict[str, int]:
        tabs = len(self.data["tabs"])
        items = sum(len(t["items"]) for t in self.data["tabs"])
        return {"tabs": tabs, "items": items}
