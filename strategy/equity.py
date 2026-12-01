"""Monte Carlo equity estimator for Texas Hold'em."""
import random
from .hand_evaluator import evaluate

RANKS = range(2, 15)
SUITS = ("hearts", "diamonds", "clubs", "spades")

def card_key(card):
    return (int(card["rank"]), card["suit"])

def estimate_equity(hole_cards, community_cards, opponents=1, simulations=1200, seed=None):
    """Estimate chance of winning (ties count fractionally) against random hands.

    Only use visible integer-rank cards. Opponent cards are sampled without
    replacement from the remaining deck. `opponents` counts active opponents.
    """
    if len(hole_cards) != 2:
        return 0.0
    known = list(hole_cards) + list(community_cards)
    if any(not isinstance(c.get("rank"), int) for c in known):
        return 0.0
    if len({card_key(c) for c in known}) != len(known):
        raise ValueError("Duplicate known cards detected.")

    deck = [{"rank": r, "suit": s} for r in RANKS for s in SUITS]
    known_keys = {card_key(c) for c in known}
    deck = [c for c in deck if card_key(c) not in known_keys]
    needed_board = 5 - len(community_cards)
    if needed_board < 0 or len(deck) < needed_board + 2 * opponents:
        return 0.0

    rng = random.Random(seed)
    score_total = 0.0
    valid = 0
    for _ in range(max(1, simulations)):
        draw = rng.sample(deck, needed_board + 2 * opponents)
        board = list(community_cards) + draw[:needed_board]
        hero_score = evaluate(list(hole_cards) + board)
        opp_scores = []
        offset = needed_board
        for _opp in range(opponents):
            opp_hand = draw[offset:offset + 2]
            offset += 2
            opp_scores.append(evaluate(opp_hand + board))
        best_opp = max(opp_scores) if opp_scores else None
        if best_opp is None or hero_score > best_opp:
            score_total += 1.0
        elif hero_score == best_opp:
            # Approximate split among tied best hands.
            tied = sum(score == best_opp for score in opp_scores)
            score_total += 1.0 / (tied + 1)
        valid += 1
    return score_total / valid if valid else 0.0
