# 範例示意：課程準備的 AI 範例（第一次交辦：需求單寫「轉帳次數最少」；codex exec 預設設定交回的原樣，2026-12-11）。
# 沒開 GitHub 帳號的同學，在帳本資料夾打：cp lessons/2-8/ai_settle.py lessons/2-8/settle.py
from split import split


def balances(bills):
    """算出每個人付出的金額減去應分攤的金額。"""
    nets = {}
    for payer, amount, people in bills:
        nets[payer] = nets.get(payer, 0) + amount
        for person, share in zip(people, split(amount, len(people))):
            nets[person] = nets.get(person, 0) - share
    return nets


def _deduct(accounts, person, amount):
    remaining = accounts.copy()
    remaining[person] -= amount
    if remaining[person] == 0:
        del remaining[person]
    return remaining


def settle(nets):
    """找出能結清所有淨額、筆數最少的轉帳清單。"""
    if sum(nets.values()) != 0:
        raise ValueError("淨額總和必須是 0 才能結清")

    debts = {person: -net for person, net in nets.items() if net < 0}
    credits = {person: net for person, net in nets.items() if net > 0}
    transfers = []
    best = None

    def search(debts, credits):
        nonlocal best
        # 每位欠款人至少要付一次，每位收款人也至少要收一次。
        lower_bound = max(len(debts), len(credits))
        if best is not None and len(transfers) + lower_bound >= len(best):
            return
        if not debts:
            best = transfers.copy()
            return

        payer, debt = next(iter(debts.items()))
        tried_credits = set()
        for payee, credit in credits.items():
            # 應收金額相同的人可以互換，試一人即可。
            if credit in tried_credits:
                continue
            tried_credits.add(credit)
            amount = min(debt, credit)
            transfers.append((payer, payee, amount))
            search(_deduct(debts, payer, amount), _deduct(credits, payee, amount))
            transfers.pop()

    search(debts, credits)
    return best
