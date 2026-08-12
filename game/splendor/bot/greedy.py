from ..actions import ALL_ACTIONS, ActionType


def greedy_action(state, legal: list[int]) -> int:
    """Priority: buy highest-point card > take 3 gems > take 2 gems > buy engine card > reserve."""
    best_buy, best_pts = None, -1
    for idx in legal:
        a = ALL_ACTIONS[idx]
        if a.type == ActionType.BUY_VISIBLE:
            card = state.visible[a.tier - 1][a.slot]
            if card and card.points > best_pts:
                best_pts, best_buy = card.points, idx
        elif a.type == ActionType.BUY_RESERVED:
            card = state.active_player().reserved[a.reserved_index]
            if card.points > best_pts:
                best_pts, best_buy = card.points, idx
    if best_buy is not None and best_pts > 0:
        return best_buy

    for idx in legal:
        if ALL_ACTIONS[idx].type == ActionType.TAKE_THREE:
            return idx

    for idx in legal:
        if ALL_ACTIONS[idx].type == ActionType.TAKE_TWO:
            return idx

    if best_buy is not None:
        return best_buy

    for tier in [3, 2, 1]:
        for idx in legal:
            a = ALL_ACTIONS[idx]
            if a.type == ActionType.RESERVE_VISIBLE and a.tier == tier:
                return idx

    return legal[0]
