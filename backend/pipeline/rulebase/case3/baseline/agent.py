"""Mega Abomasnow ex agent.

Beginner-friendly deck that attacks with Hammer-lanche. Faithful refactor of the
original monolithic case3/main.py: heuristic logic is unchanged; the card-data
table and deck are loaded lazily instead of at import time. case3 keeps no
per-turn state, so there is no module-global state to encapsulate.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from cg.api import (
    AreaType,
    Observation,
    OptionType,
    Pokemon,
    SelectContext,
    to_observation_class,
)

from .cards import (
    Basic_Water_Energy,
    Carmine,
    Kyogre,
    Lillie_Determination,
    Mega_Abomasnow_ex,
    Snover,
    Surfing_Beach,
    Ultra_Ball,
)
from .deck import load_deck


def get_card(obs: Observation, area: AreaType, index: int, player_index: int) -> Any:
    """Safely extract a Card or Pokemon object from a specific zone.

    Typed as `Any` because it reads from the untyped cg engine state.
    """
    ps = obs.current.players[player_index]
    match area:
        case AreaType.DECK:
            return obs.select.deck[index]
        case AreaType.HAND:
            return ps.hand[index]
        case AreaType.DISCARD:
            return ps.discard[index]
        case AreaType.ACTIVE:
            return ps.active[index]
        case AreaType.BENCH:
            return ps.bench[index]
        case AreaType.PRIZE:
            return ps.prize[index]
        case AreaType.STADIUM:
            return obs.current.stadium[index]
        case AreaType.LOOKING:
            return obs.current.looking[index]
        case _:
            return None


def agent(obs_dict: dict[str, object]) -> list[int]:
    """Main agent entry point.

    Each returned element must be >= 0 and < len(obs.select.option). The list
    length must be between obs.select.minCount and obs.select.maxCount
    (inclusive), with no duplicate elements.
    """
    obs = to_observation_class(obs_dict)
    if obs.select is None:
        # Initial selection: return the 60-card deck.
        return load_deck()

    state = obs.current
    select = obs.select
    context = select.context
    my_index = state.yourIndex
    my_state = state.players[my_index]

    field_counts: defaultdict[int, int] = defaultdict(int)  # cards on field by ID
    hand_counts: defaultdict[int, int] = defaultdict(int)  # cards in hand by ID
    discard_counts: defaultdict[int, int] = defaultdict(int)  # discard by ID

    # A Pokémon ready to attack immediately.
    bench_attacker_index0 = -1  # Mega Abomasnow ex
    bench_attacker_index1 = -1  # Kyogre
    for i, card in enumerate(my_state.bench):
        field_counts[card.id] += 1
        if card.id == Mega_Abomasnow_ex and len(card.energies) >= 2:
            bench_attacker_index0 = i
        elif card.id == Kyogre and len(card.energies) >= 1:
            bench_attacker_index1 = i

    for card in my_state.hand:
        hand_counts[card.id] += 1

    for card in my_state.discard:
        discard_counts[card.id] += 1

    op_active_hp = 0  # remaining HP of the opponent's Active Pokémon
    for card in state.players[1 - my_index].active:
        if card is None:  # while game setup is in progress
            continue
        op_active_hp = card.hp

    # If opponent HP <= (Basic Water Energy in discard * 20), Kyogre can KO.
    prefer_ky = op_active_hp <= 20 * discard_counts[Basic_Water_Energy]
    switch_index = -1
    for card in my_state.active:
        if card is None:  # while game setup is in progress
            continue
        field_counts[card.id] += 1
        if card.id == Mega_Abomasnow_ex and len(card.energies) >= 2:
            if prefer_ky and bench_attacker_index1 >= 0:
                switch_index = bench_attacker_index1  # switching to Kyogre is better
        elif card.id == Kyogre and len(card.energies) >= 1:
            if not prefer_ky and bench_attacker_index0 >= 0:
                switch_index = bench_attacker_index0  # switch to Mega Abomasnow ex
        elif bench_attacker_index0 >= 0:
            switch_index = bench_attacker_index0  # switch to Mega Abomasnow ex

    # Iterate over every possible option and assign a heuristic score.
    scores = []  # Score for each action
    for o in select.option:
        score = 0  # The default and baseline score is 0.
        if o.type == OptionType.NUMBER:
            score = o.number  # e.g., for "draw X cards"
        elif o.type == OptionType.YES:
            score = 1  # Prefer "Yes"
        elif o.type == OptionType.CARD:
            card = get_card(obs, o.area, o.index, o.playerIndex)
            if card is not None:
                energy_count = 0
                if isinstance(card, Pokemon):
                    energy_count = len(card.energies)
                if (
                    context == SelectContext.SWITCH
                    or context == SelectContext.TO_ACTIVE
                    or context == SelectContext.SETUP_ACTIVE_POKEMON
                ):
                    # Selection of the Pokémon to send to the Active Spot.
                    score += energy_count * 2  # prioritize Pokémon with energy
                    if o.index == switch_index:
                        score += 100
                    if card.id == Mega_Abomasnow_ex:
                        score += 20
                    elif card.id == Kyogre:
                        score += 10
                elif (
                    context == SelectContext.TO_BENCH
                    or context == SelectContext.TO_HAND
                ):
                    # When choosing a card to Bench or add to the hand.
                    if card.id == Snover:
                        if field_counts[card.id] >= 1:
                            score += 5
                        elif field_counts[Mega_Abomasnow_ex] >= 1:
                            score += 15
                        else:
                            score += 30
                    elif card.id == Mega_Abomasnow_ex:
                        if (
                            field_counts[Snover] >= 1
                            and field_counts[card.id] + hand_counts[card.id] == 0
                        ):
                            score += 100
                        else:
                            score += 10
                    elif card.id == Kyogre:
                        if field_counts[card.id] >= 1:
                            score += 1
                        else:
                            score += 20
                elif context == SelectContext.DISCARD:
                    # When choosing cards to discard.
                    if card.id == Basic_Water_Energy:
                        score += 100  # prioritize Basic Water Energy for discard
                    elif card.id == Mega_Abomasnow_ex:
                        score += 10
                    elif card.id == Carmine:
                        if hand_counts[Lillie_Determination] >= 1:
                            # Lillie Determination in hand makes Carmine unnecessary.
                            score += 30
                    elif card.id == Lillie_Determination:
                        score -= 20

                    if hand_counts[card.id] >= 2:
                        score += 500  # prioritize discarding duplicate cards
                    hand_counts[card.id] -= 1
        elif o.type == OptionType.PLAY:
            card = get_card(obs, AreaType.HAND, o.index, my_index)
            score = 10000
            if card.id == Ultra_Ball:
                if hand_counts[Basic_Water_Energy] >= 3 or (
                    my_state.handCount >= 4
                    and (
                        field_counts[Mega_Abomasnow_ex] + hand_counts[Mega_Abomasnow_ex]
                        == 0
                        or field_counts[Mega_Abomasnow_ex] + field_counts[Snover] == 0
                        or field_counts[Kyogre] == 0
                    )
                ):
                    # Only use if Water Energy is abundant or key cards are missing.
                    score = 4000
                else:
                    score = -1
            elif card.id == Carmine:
                if field_counts[Snover] >= 1 and hand_counts[Mega_Abomasnow_ex] >= 1:
                    score = -1
                else:
                    score = 3000
            elif card.id == Lillie_Determination:
                if (
                    field_counts[Snover] >= 1
                    and field_counts[Mega_Abomasnow_ex] == 0
                    and hand_counts[Mega_Abomasnow_ex] >= 1
                ):
                    score = -1
                else:
                    score = 3100  # prioritize over Carmine
        elif o.type == OptionType.ATTACH:
            pokemon = get_card(obs, o.inPlayArea, o.inPlayIndex, my_index)
            score = 5000
            energy_count = len(pokemon.energies)
            if energy_count == 0:
                if o.inPlayArea == AreaType.BENCH:
                    score += 1
            if pokemon.id == Snover:
                score += 1
                if energy_count == 1:
                    score -= 100
                elif energy_count >= 2:
                    score -= 400
                if bench_attacker_index0 >= 0:
                    score -= 300
            elif pokemon.id == Mega_Abomasnow_ex:
                score += 10
                if energy_count == 1:
                    score += 30
                elif energy_count >= 2:
                    score -= 300
                if bench_attacker_index0 >= 0:
                    score -= 200
            elif pokemon.id == Kyogre:
                score += 5
                if len(pokemon.energies) >= 1:
                    score -= 200
                if bench_attacker_index1 >= 0:
                    score -= 200
            if o.inPlayArea == AreaType.ACTIVE:
                if (
                    bench_attacker_index0 >= 0
                    and bench_attacker_index1 >= 0
                    and energy_count <= 2
                ):
                    score += 200
        elif o.type == OptionType.EVOLVE:
            pokemon = get_card(obs, o.inPlayArea, o.inPlayIndex, my_index)
            score = 10000 + len(pokemon.energies)
        elif o.type == OptionType.ABILITY:
            card = get_card(obs, o.area, o.index, my_index)
            if card.id == Surfing_Beach and switch_index >= 0:
                score = 2000  # prioritize over retreating
            else:
                score = -1
        elif o.type == OptionType.RETREAT:
            if switch_index >= 0:
                score = 1500
            else:
                score = -1
        elif o.type == OptionType.ATTACK:
            score = 1000
            if o.attackId == 1042:  # Riptide
                score += discard_counts[Basic_Water_Energy] * 20 - 90
            elif o.attackId == 1046:  # Hammer-lanche
                if op_active_hp <= 200:
                    score -= 100
                else:
                    score += 100

        scores.append(score)

    # Select in descending order of score.
    desc_indices = [
        i for i, _ in sorted(enumerate(scores), key=lambda x: x[1], reverse=True)
    ]
    return desc_indices[: select.maxCount]
