"""Card-ID constants for the Dragapult ex deck and the card-data lookup table.

`card_table()` is lazy: it calls the native `all_card_data()` only on first use,
not at import time, so importing this module does not load `libcg.so`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cg.api import CardData

# Decklist
Dreepy = 119  # ×4
Drakloak = 120  # ×4
Dragapult_ex = 121  # ×3
Fezandipiti_ex = 140  # ×1
Latias_ex = 184  # ×1
Budew = 235  # ×2
Meowth_ex = 1071  # ×1
Rare_Candy = 1079  # ×2
Unfair_Stamp = 1080  # ×1
Buddy_Buddy_Poffin = 1086  # ×4
Night_Stretcher = 1097  # ×2
Crushing_Hammer = 1120  # ×4
Ultra_Ball = 1121  # ×4
Poke_Pad = 1152  # x3
Lucky_Helmet = 1156  # ×1
Boss_Orders = 1182  # ×3
Crispin = 1198  # ×4
Brock_Scouting = 1210  # ×2
Lillie_Determination = 1227  # ×4
Team_Rocket_Watchtower = 1256  # ×2
Basic_Fire_Energy = 2  # ×4
Basic_Psychic_Energy = 5  # ×4

UNNECESSARY = -10000000

_card_table: dict[int, CardData] | None = None


def card_table() -> dict[int, CardData]:
    """Return the {cardId: CardData} lookup, building it once on first call."""
    global _card_table
    if _card_table is None:
        from cg.api import all_card_data

        _card_table = {c.cardId: c for c in all_card_data()}
    return _card_table
