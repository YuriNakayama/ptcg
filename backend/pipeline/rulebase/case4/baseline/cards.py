"""Card-ID constants for the Alakazam deck and the card-data lookup table.

`card_table()` is lazy: it calls the native `all_card_data()` only on first use,
not at import time, so importing this module does not load `libcg.so`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cg.api import CardData

# Decklist
Abra = 741  # x4
Kadabra = 742  # x4
Alakazam = 743  # x3
Dunsparce = 305  # x3
Dudunsparce = 66  # x2
Fezandipiti_ex = 140  # x1
Genesect = 142  # x1
Psyduck = 858  # x1
Shaymin = 343  # x1
Rare_Candy = 1079  # x3
Enhanced_Hammer = 1081  # x3
Buddy_Buddy_Poffin = 1086  # x4
Night_Stretcher = 1097  # x1
Sacred_Ash = 1129  # x1
Poke_Pad = 1152  # x4
Lucky_Helmet = 1156  # x3
Boss_Orders = 1182  # x2
Hilda = 1225  # x4
Dawn = 1231  # x4
Battle_Cage = 1264  # x4
Basic_Psychic_Energy = 5  # x2
Telepath_Psychic_Energy = 19  # x4
Enriching_Energy = 13  # x1  (ACE SPEC)

# Opponent card IDs to watch for
Duskull = 131
Slowpoke_IDs = (162, 327)
Froakie_IDs = (33, 945)
Wellspring_Mask_Ogerpon_ex = 108
N_Darumaka = 257
Dreepy = 119
Drakloak = 120
Dragapult_ex = 121
Mist_Energy = 11
Rock_Fighting_Energy = 20

# Attack IDs
ATTACK_TELEPORTATION = 1070  # Abra: 10 dmg, cost {P}
ATTACK_SUPER_PSY_BOLT = 1071  # Kadabra: 30 dmg, cost {P}
ATTACK_POWERFUL_HAND = 1072  # Alakazam: 20 per card in hand, cost {P}

# Card ID sets
ABRA_LINE = {Abra, Kadabra, Alakazam}
DUNSPARCE_LINE = {Dunsparce, Dudunsparce}
PSYCHIC_ENERGY_IDS = {Basic_Psychic_Energy, Telepath_Psychic_Energy}

_card_table: dict[int, CardData] | None = None


def card_table() -> dict[int, CardData]:
    """Return the {cardId: CardData} lookup, building it once on first call."""
    global _card_table
    if _card_table is None:
        from cg.api import all_card_data

        _card_table = {c.cardId: c for c in all_card_data()}
    return _card_table
