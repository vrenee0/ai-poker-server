"""Seven-card Texas Hold'em hand evaluator.

Returns a comparable tuple: larger tuples represent stronger hands.
No third-party packages required.
"""
from collections import Counter
from itertools import combinations

RANK_NAMES = {
    2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7",
    8: "8", 9: "9", 10: "T", 11: "J", 12: "Q", 13: "K", 14: "A",
}

def _straight_high(ranks):
    """Return the high card of a straight, or 0 if none."""
    unique = sorted(set(ranks), reverse=True)
    # Ace can also be low in A-2-3-4-5.
    if 14 in unique:
        unique.append(1)
    for i in range(len(unique) - 4):
        window = unique[i:i + 5]
        if window[0] - window[4] == 4 and len(set(window)) == 5:
            return window[0]
    return 0

def evaluate_five(cards):
    """Evaluate exactly five cards; cards are dicts with integer rank and suit."""
    ranks = [int(c["rank"]) for c in cards]
    suits = [c["suit"] for c in cards]
    counts = Counter(ranks)
    groups = sorted(((n, r) for r, n in counts.items()), reverse=True)
    flush = len(set(suits)) == 1
    straight_high = _straight_high(ranks)

    if flush and straight_high:
        return (8, straight_high)
    if groups[0][0] == 4:
        quad = groups[0][1]
        kicker = max(r for r in ranks if r != quad)
        return (7, quad, kicker)
    if groups[0][0] == 3 and groups[1][0] == 2:
        return (6, groups[0][1], groups[1][1])
    if flush:
        return (5, *sorted(ranks, reverse=True))
    if straight_high:
        return (4, straight_high)
    if groups[0][0] == 3:
        trips = groups[0][1]
        kickers = sorted((r for r in ranks if r != trips), reverse=True)
        return (3, trips, *kickers)
    pairs = sorted((r for r, n in counts.items() if n == 2), reverse=True)
    if len(pairs) == 2:
        kicker = max(r for r, n in counts.items() if n == 1)
        return (2, pairs[0], pairs[1], kicker)
    if len(pairs) == 1:
        pair = pairs[0]
        kickers = sorted((r for r in ranks if r != pair), reverse=True)
        return (1, pair, *kickers)
    return (0, *sorted(ranks, reverse=True))

def evaluate(cards):
    """Best five-card hand from 5, 6, or 7 visible cards."""
    if len(cards) < 5:
        raise ValueError("At least five cards are required for a made-hand evaluation.")
    if len(cards) > 7:
        raise ValueError("At most seven cards are supported.")
    return max(evaluate_five(combo) for combo in combinations(cards, 5))

def hand_name(score):
    return [
        "high card", "one pair", "two pair", "three of a kind",
        "straight", "flush", "full house", "four of a kind",
        "straight flush",
    ][score[0]]
