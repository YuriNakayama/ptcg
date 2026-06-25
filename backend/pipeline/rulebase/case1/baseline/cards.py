"""Card-ID constants for the Mega Lucario ex deck and the card-data lookup table.

`card_table()` is lazy: it calls the native `all_card_data()` only on first use,
not at import time, so importing this module (e.g. during test collection on a
host without the engine) does not load `libcg.so`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cg.api import CardData

# Decklist card IDs (counts in comments match deck.csv).
Makuhita = 673  # ×2
Hariyama = 674  # ×2
Lunatone = 675  # ×2
Solrock = 676  # ×3
Riolu = 677  # ×3
Mega_Lucario_ex = 678  # ×4
Dusk_Ball = 1102  # ×4
Switch = 1123  # ×2
Premium_Power_Pro = 1141  # ×4
Fighting_Gong = 1142  # ×4
Poke_Pad = 1152  # ×4
Hero_Cape = 1159  # ×1
Boss_Orders = 1182  # ×2
Carmine = 1192  # ×4
Lillie_Determination = 1227  # ×4
Gravity_Mountain = 1252  # ×2
Basic_Fighting_Energy = 6  # ×13

_card_table: dict[int, CardData] | None = None


def card_table() -> dict[int, CardData]:
    """Return the {cardId: CardData} lookup, building it once on first call."""
    global _card_table
    if _card_table is None:
        from cg.api import all_card_data

        _card_table = {c.cardId: c for c in all_card_data()}
    return _card_table
