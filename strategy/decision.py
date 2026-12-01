"""Practical rule-based poker strategy for the provided WebSocket server."""
from .equity import estimate_equity

def _valid_cards(cards):
    return [
        c for c in (cards or [])
        if isinstance(c, dict) and isinstance(c.get("rank"), int)
        and c.get("suit") in {"hearts", "diamonds", "clubs", "spades"}
    ]

def preflop_score(cards):
    """Rough starting-hand score from 0 to 1; heuristic, not solver output."""
    if len(cards) != 2:
        return 0.0
    a, b = sorted((int(cards[0]["rank"]), int(cards[1]["rank"])), reverse=True)
    suited = cards[0]["suit"] == cards[1]["suit"]
    gap = a - b
    if a == b:
        # 22 around .54, AA .92
        return min(0.94, 0.48 + (a - 2) * 0.035)
    score = 0.24 + (a - 2) * 0.025 + (b - 2) * 0.012
    if suited:
        score += 0.07
    if gap == 1:
        score += 0.06
    elif gap == 2:
        score += 0.025
    elif gap >= 5:
        score -= 0.06
    if a == 14 and b >= 10:
        score += 0.12
    if a >= 12 and b >= 10:
        score += 0.04
    return max(0.05, min(0.88, score))

def decide(state, me, simulations=1000):
    """Return an action dict ready to send as {"type":"action", ...}.

    Uses preflop heuristics and postflop Monte Carlo equity versus random
    opponent holdings. Uses the public player list to count active opponents.
    """
    current_bet = int(state.get("current_bet", 0) or 0)
    my_bet = int(me.get("bet", 0) or 0)
    stack = int(me.get("stack", 0) or 0)
    to_call = max(0, current_bet - my_bet)
    pot = max(0, int(state.get("pot", 0) or 0))
    hole = _valid_cards(me.get("hole_cards"))
    board = _valid_cards(state.get("community_cards"))
    # All non-folded opponents remain eligible to win, including all-in players.
    opponents = max(1, sum(
        1 for p in state.get("players", [])
        if p.get("id") != me.get("id") and not p.get("folded")
    ))
    # The server disallows betting/raising when every remaining opponent is all-in.
    can_raise = any(
        p.get("id") != me.get("id") and not p.get("folded")
        and not p.get("all_in") and int(p.get("stack", 0) or 0) > 0
        for p in state.get("players", [])
    )
    can_check = to_call == 0

    if len(hole) != 2:
        return {"action": "check"} if can_check else {"action": "fold"}
    if not board:
        equity = preflop_score(hole)
    else:
        try:
            equity = estimate_equity(hole, board, opponents, simulations)
        except (ValueError, KeyError, TypeError):
            equity = preflop_score(hole)

    # Pot odds: call amount / pot after calling.
    pot_after_call = pot + to_call
    required_equity = (to_call / (pot_after_call + to_call)) if to_call else 0.0

    # A small safety margin avoids marginal calls, especially multiway.
    margin = 0.04 + max(0, opponents - 1) * 0.025
    if to_call > 0:
        if stack <= to_call:
            # Calling short is legal and puts the remaining stack all-in.
            return {"action": "call"}
        if equity < required_equity + margin:
            return {"action": "fold"}

    # Bet sizing uses a fraction of pot and respects total street-bet semantics.
    min_raise = int(state.get("minimum_raise", state.get("big_blind", 20)) or 20)
    max_target = my_bet + stack

    if equity >= 0.78 and stack > 0 and can_raise:
        desired = max(current_bet + min_raise, my_bet + max(min_raise, int(max(pot, 1) * 0.70)))
        target = min(max_target, desired)
        if target > current_bet:
            return {"action": "raise", "amount": int(target)}
    if equity >= 0.62 and stack > 0 and can_raise:
        desired = max(current_bet + min_raise, my_bet + max(min_raise, int(max(pot, 1) * 0.50)))
        target = min(max_target, desired)
        if target > current_bet:
            return {"action": "raise", "amount": int(target)}

    if can_check:
        # Value/protection bet with a moderately strong hand; otherwise check.
        if equity >= 0.58 and stack > 0 and can_raise:
            target = min(max_target, my_bet + max(min_raise, int(max(pot, 1) * 0.40)))
            if target > current_bet:
                return {"action": "raise", "amount": int(target)}
        return {"action": "check"}

    return {"action": "call"}
