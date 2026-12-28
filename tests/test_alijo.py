import tempfile
import unittest
from pathlib import Path

from alijo_poe2.parser import parse_item
from alijo_poe2.storage import StashStore

RARE_STAFF = """Item Class: Staves
Rarity: Rare
Dusk Bane
Ashen Staff
--------
Staff
Quality: +20% (augmented)
Physical Damage: 30-56 (augmented)
Critical Strike Chance: 7.00%
Attacks per Second: 1.40
--------
Requirements:
Level: 65
Int: 100
--------
Sockets: S S
--------
Item Level: 80
--------
Grants Skill: Level 9 Firebolt
--------
10% increased Cast Speed
+10 to maximum Mana
--------
Corrupted
"""

CURRENCY = """Item Class: Stackable Currency
Rarity: Currency
Exalted Orb
--------
Stack Size: 23/20
--------
Right click this item to add a random modifier to a Rare item.
"""

POB_ITEM = """
Rarity: RARE
Rare Ashen Staff
Ashen Staff
Item Level: 9
Quality: 20
LevelReq: 0
Implicits: 1
{range:0.5}Grants Skill: Level (1-20) Firebolt
10% increased Mana Regeneration Rate
+10 to maximum Mana
9% increased Cast Speed
25% increased Spell Damage
"""



SPANISH_RUNE = """Clase de objeto: Mejora
Rareza: Objetos monetarios
Runa de tormenta menor
--------
Tamaño de la pila: 5/10
Runa
--------
Arma marcial: Agrega de 1 a 10 de daño de rayo
Varita o báculo: Ganas el 12% del daño como daño de rayo extra
Armadura: +10% a la resistencia al rayo
--------
Colócala en un engarce de mejora vacío de un arma o una armadura para aplicar su efecto a ese objeto.
Shift + clic para quitar de la pila.
"""

SPANISH_RARE = """Clase de objeto: Bastones
Rareza: Raro
Perdición del Crepúsculo
Bastón de fresno
--------
Bastón
Calidad: +20% (aumentado)
Daño físico: 42-78 (aumentado)
Probabilidad de golpe crítico: 7.00%
Ataques por segundo: 1.40
--------
Requisitos:
Nivel: 78
Int: 165
--------
Engarces: S S
--------
Nivel de objeto: 82
--------
Otorga habilidad: Nivel 20 Bola de fuego
--------
120% de daño de hechizo aumentado
--------
Corrupto
"""

SPANISH_CURRENCY = """Clase de objeto: Objetos monetarios
Rareza: Objetos monetarios
Orbe exaltado
--------
Tamaño de la pila: 12/20
--------
Haz clic derecho para añadir un modificador aleatorio a un objeto raro.
"""



SPANISH_UNUSABLE_WAND = """Clase de objeto: Varitas
Rareza: Raro
No puedes usar este objeto. Sus estadísticas serán ignoradas
--------
Tejedora de la mente
Varita de robo
--------
Requiere: Nivel 12, 23 Int
--------
Nivel de objeto: 21
--------
Otorga la habilidad: Robo de poder de nivel 6 
--------
{ Mod. de prefijo "abrasadora" (Grado: 4) — Elemental, Fuego, Lanzador de hechizos, Gema }
+1 al nivel de todas las habilidades de hechizos de fuego
{ Mod. de prefijo "" (Grado: 6) — Daño, Elemental, Fuego }
Ganas el 14(13-15)% del daño como daño de fuego extra
{ Mod. de prefijo "del aprendiz" (Grado: 8) }
22(20-23)% más de daño de hechizos
{ Mod. de sufijo "de agilidad" (Grado: 6) — Lanzador de hechizos, Velocidad }
Velocidad de lanzamiento de hechizos aumentada un 14(13-15)%
{ Mod. de sufijo "de ira" (Grado: 6) — Lanzador de hechizos, Crítico }
Bonificación de daño crítico de los hechizos aumentada un 11(10-14)%
{ Mod. de sufijo "de amenaza" (Grado: 6) — Lanzador de hechizos, Crítico }
Probabilidad de impacto crítico de los hechizos aumentada un 28(27-33)%
"""



SPANISH_ELIXIR = """Clase de objeto: Objetos de misiones
Rareza: Misión
Elixir de veneno de claridad
--------
Otorga velocidad de regeneración de maná aumentada un 25%
--------
El hedor es tan terrible que hasta
un guerrero veterano se desmayaría.
--------
Haz clic derecho para beber el Elixir de veneno.
"""


class ParserTests(unittest.TestCase):
    def test_rare_staff(self):
        p = parse_item(RARE_STAFF)
        self.assertIsNotNone(p)
        self.assertEqual(p["rarity"], "Rare")
        self.assertEqual(p["name"], "Dusk Bane")
        self.assertEqual(p["base_type"], "Ashen Staff")
        self.assertEqual(p["item_class"], "Staves")
        self.assertEqual(p["item_level"], 80)
        self.assertEqual(p["quality"], 20)
        self.assertEqual(p["sockets"], ["S", "S"])
        self.assertEqual(p["requirements"], {"level": 65, "int": 100})
        self.assertIn("Corrupted", p["flags"])
        self.assertTrue(p["corrupted"])
        self.assertIn("10% increased Cast Speed", p["mods"])
        self.assertEqual(p["mods"][0], "Grants Skill: Level 9 Firebolt")
        self.assertEqual(p["granted_skills"], ["Level 9 Firebolt"])

    def test_currency(self):
        p = parse_item(CURRENCY)
        self.assertIsNotNone(p)
        self.assertEqual(p["rarity"], "Currency")
        self.assertEqual(p["name"], "Exalted Orb")
        self.assertEqual(p["stack_size"], 23)
        self.assertEqual(p["max_stack_size"], 20)
        self.assertEqual(p["mods"], [])
        self.assertIn("Right click", p["description"])

    def test_pob_flat_item(self):
        p = parse_item(POB_ITEM)
        self.assertIsNotNone(p)
        self.assertEqual(p["name"], "Ashen Staff")
        self.assertEqual(p["base_type"], "Ashen Staff")
        self.assertEqual(p["item_level"], 9)
        self.assertEqual(p["quality"], 20)
        self.assertEqual(p["requirements"]["level"], 0)
        self.assertEqual(p["mod_groups"][0]["name"], "Implicit Modifiers")
        self.assertEqual(
            p["mods"][0], "Grants Skill: Level (1-20) Firebolt"
        )
        self.assertIn("25% increased Spell Damage", p["mods"])


    def test_spanish_rune(self):
        p = parse_item(SPANISH_RUNE)
        self.assertIsNotNone(p)
        self.assertEqual(p["item_class"], "Mejora")
        self.assertEqual(p["rarity"], "Currency")
        self.assertEqual(p["rarity_raw"], "Objetos monetarios")
        self.assertEqual(p["name"], "Runa de tormenta menor")
        self.assertEqual(p["stack_size"], 5)
        self.assertEqual(p["max_stack_size"], 10)
        self.assertEqual(len(p["mods"]), 3)
        self.assertTrue(p["mods"][0].startswith("Arma marcial:"))
        self.assertIn("Colócala", p["description"])
        self.assertIn("Shift + clic", p["description"])

    def test_spanish_rare_weapon(self):
        p = parse_item(SPANISH_RARE)
        self.assertIsNotNone(p)
        self.assertEqual(p["rarity"], "Rare")
        self.assertEqual(p["name"], "Perdición del Crepúsculo")
        self.assertEqual(p["base_type"], "Bastón de fresno")
        self.assertEqual(p["quality"], 20)
        self.assertEqual(p["item_level"], 82)
        self.assertEqual(p["sockets"], ["S", "S"])
        self.assertEqual(p["requirements"], {"level": 78, "int": 165})
        self.assertEqual(p["granted_skills"], ["Nivel 20 Bola de fuego"])
        self.assertTrue(p["corrupted"])
        self.assertIn("120% de daño de hechizo aumentado", p["mods"])
        keys = {prop.get("key") for prop in p["properties"]}
        self.assertIn("quality", keys)
        self.assertIn("physical damage", keys)

    def test_spanish_currency(self):
        p = parse_item(SPANISH_CURRENCY)
        self.assertIsNotNone(p)
        self.assertEqual(p["rarity"], "Currency")
        self.assertEqual(p["name"], "Orbe exaltado")
        self.assertEqual(p["stack_size"], 12)
        self.assertEqual(p["max_stack_size"], 20)
        self.assertEqual(p["mods"], [])
        self.assertIn("Haz clic derecho", p["description"])


    def test_spanish_unusable_wand(self):
        p = parse_item(SPANISH_UNUSABLE_WAND)
        self.assertIsNotNone(p)
        self.assertEqual(p["item_class"], "Varitas")
        self.assertEqual(p["rarity"], "Rare")
        self.assertEqual(p["name"], "Tejedora de la mente")
        self.assertEqual(p["base_type"], "Varita de robo")
        self.assertTrue(p["unusable"])
        self.assertEqual(
            p["warnings"],
            ["No puedes usar este objeto. Sus estadísticas serán ignoradas"],
        )
        self.assertEqual(p["requirements"], {"level": 12, "int": 23})
        self.assertEqual(p["item_level"], 21)
        self.assertEqual(p["granted_skills"], ["Robo de poder de nivel 6"])
        self.assertNotIn("No puedes usar este objeto", " ".join(p["mods"]))
        self.assertNotIn("Varita de robo", p["mods"])
        self.assertEqual(len(p["mods"]), 7)


    def test_spanish_elixir(self):
        p = parse_item(SPANISH_ELIXIR)
        self.assertIsNotNone(p)
        self.assertEqual(p["item_class"], "Objetos de misiones")
        self.assertEqual(p["rarity"], "Quest Item")
        self.assertEqual(p["name"], "Elixir de veneno de claridad")
        self.assertEqual(
            p["mods"], ["Otorga velocidad de regeneración de maná aumentada un 25%"]
        )
        self.assertIn("El hedor es tan terrible", p["flavor_text"])
        self.assertNotIn("El hedor", " ".join(p["mods"]))
        self.assertEqual(
            p["description"], "Haz clic derecho para beber el Elixir de veneno."
        )

    def test_spanish_description_with_shift_line(self):
        raw = """Clase de objeto: Objetos monetarios apilables
Rareza: Objetos monetarios
Esquirla regia
--------
Tamaño de la pila: 5/10
--------
Una pila de 10 esquirlas se convierte en un orbe regio.
Shift + clic para quitar de la pila.
"""
        p = parse_item(raw)
        self.assertIsNotNone(p)
        self.assertEqual(p["mods"], [])
        self.assertIn("Una pila de 10 esquirlas", p["description"])
        self.assertIn("Shift + clic", p["description"])

    def test_invalid(self):
        self.assertIsNone(parse_item("hola mundo"))
        self.assertIsNone(parse_item(""))


class StorageTests(unittest.TestCase):
    def test_add_dedupe_and_tabs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "alijo.json"
            store = StashStore(path)
            tab = store.ensure_tab("Monedas")
            item, new = store.add_item("Monedas", CURRENCY)
            self.assertTrue(new)
            self.assertEqual(len(tab["items"]), 1)
            # duplicado
            item2, new2 = store.add_item("Monedas", CURRENCY)
            self.assertFalse(new2)
            self.assertEqual(item2["uid"], item["uid"])
            self.assertEqual(len(store.get_tab("Monedas")["items"]), 1)
            # otra pestaña
            item3, new3 = store.add_item("Gear", RARE_STAFF)
            self.assertTrue(new3)
            self.assertEqual(store.totals(), {"tabs": 2, "items": 2})
            # recarga desde disco
            store2 = StashStore(path)
            self.assertEqual(store2.tab_names(), ["Monedas", "Gear"])
            self.assertTrue(path.exists())
            self.assertTrue(path.with_suffix(".json.bak").exists())
            # renombrar / borrar
            store2.rename_tab("Gear", "Armas")
            self.assertEqual(store2.tab_names(), ["Monedas", "Armas"])
            self.assertTrue(store2.clear_tab("Armas"))
            self.assertEqual(len(store2.get_tab("Armas")["items"]), 0)
            self.assertTrue(store2.delete_tab("Armas"))


class SamplesAndThemeTests(unittest.TestCase):
    def test_all_samples_parse(self):
        from alijo_poe2.samples import SAMPLE_ITEMS

        self.assertGreaterEqual(len(SAMPLE_ITEMS), 10)
        for raw in SAMPLE_ITEMS:
            p = parse_item(raw)
            self.assertIsNotNone(p, raw.splitlines()[:4])

    def test_seed_examples(self):
        from alijo_poe2.samples import SAMPLE_ITEMS, seed_examples

        with tempfile.TemporaryDirectory() as tmp:
            store = StashStore(Path(tmp) / "alijo.json")
            added = seed_examples(store)
            self.assertEqual(added, len(SAMPLE_ITEMS))
            tab = store.get_tab("Ejemplos")
            self.assertEqual(len(tab["items"]), len(SAMPLE_ITEMS))
            # no duplica si ya existe
            self.assertEqual(seed_examples(store), 0)

    def test_item_html(self):
        from alijo_poe2.theme import item_html, rarity_color

        p = parse_item(CURRENCY)
        html = item_html(p)
        self.assertIn("Exalted Orb", html)
        self.assertIn("Cantidad", html)
        self.assertIn("DATOS DEL OBJETO", html)
        self.assertEqual(rarity_color("Rare"), "#f2d06b")


if __name__ == "__main__":
    unittest.main()
