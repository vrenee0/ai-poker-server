from strategy.hand_evaluator import evaluate, hand_name
from strategy.decision import preflop_score, decide

def c(rank, suit):
    return {"rank": rank, "suit": suit}

def test_royal_flush():
    cards = [c(14,"spades"), c(13,"spades"), c(12,"spades"),
             c(11,"spades"), c(10,"spades"), c(2,"clubs"), c(3,"hearts")]
    score = evaluate(cards)
    assert hand_name(score) == "straight flush"
    assert score[1] == 14

def test_wheel_straight():
    cards = [c(14,"spades"), c(2,"clubs"), c(3,"hearts"),
             c(4,"diamonds"), c(5,"spades")]
    assert evaluate(cards) == (4, 5)

def test_pair_aces_stronger_than_pair_kings():
    aa = [c(14,"spades"), c(14,"hearts"), c(9,"clubs"), c(7,"diamonds"), c(2,"spades")]
    kk = [c(13,"spades"), c(13,"hearts"), c(9,"clubs"), c(7,"diamonds"), c(2,"spades")]
    assert evaluate(aa) > evaluate(kk)

def test_preflop_pair_aces_strong():
    assert preflop_score([c(14,"spades"), c(14,"hearts")]) > 0.8

def test_decide_checks_when_no_bet_and_no_cards():
    state = {"current_bet": 0, "pot": 30, "community_cards": [], "players": []}
    me = {"id": "hero", "bet": 0, "stack": 1000, "hole_cards": []}
    assert decide(state, me)["action"] == "check"
