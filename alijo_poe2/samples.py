"""Objetos de ejemplo para ver el alijo antes de capturar objetos reales."""

from __future__ import annotations

from typing import Any

from .storage import StashStore

SAMPLE_ITEMS: list[str] = [
    """Item Class: Stackable Currency
Rarity: Currency
Exalted Orb
--------
Stack Size: 47/20
--------
Right click this item to add a random modifier to a Rare item.
""",
    """Item Class: Stackable Currency
Rarity: Currency
Divine Orb
--------
Stack Size: 3/10
--------
Right click this item to randomise the numeric values of the modifiers on a Rare item.
""",
    """Item Class: Stackable Currency
Rarity: Currency
Chaos Orb
--------
Stack Size: 18/20
--------
Right click this item to remove a random modifier from an item and add a new one.
""",
    """Item Class: Stackable Currency
Rarity: Currency
Regal Orb
--------
Stack Size: 6/20
--------
Right click this item to upgrade a Magic item to a Rare item.
""",
    """Item Class: Staves
Rarity: Rare
Dusk Bane
Ashen Staff
--------
Staff
Quality: +20% (augmented)
Physical Damage: 42-78 (augmented)
Critical Strike Chance: 7.00%
Attacks per Second: 1.40
--------
Requirements:
Level: 78
Int: 165
--------
Sockets: S S
--------
Item Level: 82
--------
Grants Skill: Level 20 Firebolt
--------
120% increased Spell Damage
+3 to Level of all Lightning Skills
28% increased Cast Speed
+140 to maximum Mana
Gain 12% of Damage as Extra Lightning Damage
45% increased Mana Regeneration Rate
--------
Rune Modifiers:
+20% increased Cast Speed
--------
Corrupted
""",
    """Item Class: Helmets
Rarity: Rare
Doom Crown
Wicker Tiara
--------
Helmet
Quality: +20% (augmented)
Energy Shield: 142 (augmented)
--------
Requirements:
Level: 76
Int: 150
--------
Sockets: S
--------
Item Level: 81
--------
+35% to Fire Resistance
+32% to Cold Resistance
+85 to maximum Energy Shield
+75 to maximum Life
18% increased Rarity of Items found
""",
    """Item Class: Body Armours
Rarity: Rare
Vile Robe
Grand Regalia
--------
Body Armour
Quality: +20% (augmented)
Energy Shield: 680 (augmented)
--------
Requirements:
Level: 80
Int: 180
--------
Sockets: S S
--------
Item Level: 82
--------
15% of Damage is taken from Mana before Life
+120 to maximum Energy Shield
+180 to maximum Mana
+25% to Chaos Resistance
35% increased Energy Shield
""",
    """Item Class: Rings
Rarity: Unique
Ming's Heart
Amethyst Ring
--------
Ring
Quality: +20% (augmented)
--------
Requirements:
Level: 64
--------
Item Level: 80
--------
+(25-30)% to Chaos Resistance
Gain 15% of Physical Damage as Extra Chaos Damage
40% reduced maximum Life
40% reduced maximum Energy Shield
""",
    """Item Class: Belts
Rarity: Unique
Ingenuity
Utility Belt
--------
Belt
Quality: +20% (augmented)
--------
Requirements:
Level: 68
--------
Item Level: 81
--------
20% increased Effect of your Rings
+50 to maximum Energy Shield
+50 to maximum Life
""",
    """Item Class: Boots
Rarity: Rare
Storm Stride
Dunerunner Sandals
--------
Boots
Quality: +20% (augmented)
Evasion Rating: 210 (augmented)
Energy Shield: 96 (augmented)
--------
Requirements:
Level: 77
Dex: 90
Int: 110
--------
Sockets: S
--------
Item Level: 82
--------
30% increased Movement Speed
+35% to Lightning Resistance
+30% to Cold Resistance
+65 to maximum Energy Shield
25% increased Stun Threshold
""",
    """Item Class: Skill Gems
Rarity: Gem
Fireball
--------
Spell
Level: 20
Quality: +20%
Reservation: 30 Spirit
--------
Requirements:
Level: 90
Int: 165
--------
Sockets: S
--------
Item Level: 82
--------
Grants Skill: Level 20 Fireball
""",
    """Item Class: Waystones
Rarity: Normal
Waystone (Tier 15)
--------
Item Level: 79
--------
Item Quantity: +45% (augmented)
Item Rarity: +28% (augmented)
Monster Pack Size: +22% (augmented)
--------
Area contains two Unique Bosses
Area has increased Monster Effect
""",
]

SAMPLE_TAB_NAME = "Ejemplos"


def seed_examples(
    store: StashStore, tab_name: str = SAMPLE_TAB_NAME, overwrite: bool = False
) -> int:
    """Crea la pestaña de ejemplos con objetos de demostración."""
    existing = store.get_tab(tab_name)
    if existing is not None and existing.get("items") and not overwrite:
        return 0
    if existing is None:
        store.ensure_tab(tab_name)
    elif overwrite:
        store.clear_tab(tab_name)
    count = 0
    for raw in SAMPLE_ITEMS:
        store.add_item(tab_name, raw)
        count += 1
    return count
