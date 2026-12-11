# 範例示意：課程準備的 AI 範例（第二次交辦：需求單改成「轉帳筆數不超過人數−1」；codex exec 預設設定交回的原樣，2026-12-11）。
# 沒開 GitHub 帳號的同學，在帳本資料夾打：cp lessons/2-8/ai_settle2.py lessons/2-8/settle.py
from split import split


def balances(bills):
    """計算每個人墊付的總額減去應分攤的總額。"""
    nets = {}
    for payer, amount, participants in bills:
        nets[payer] = nets.get(payer, 0) + amount
        shares = split(amount, len(participants))
        for person, share in zip(participants, shares):
            nets[person] = nets.get(person, 0) - share
    return nets


def settle(nets):
    """列出結清淨額所需的轉帳，每筆至少結清一人。"""
    debtors = [(person, -net) for person, net in nets.items() if net < 0]
    creditors = [(person, net) for person, net in nets.items() if net > 0]
    transfers = []
    while debtors and creditors:
        payer, owed = debtors.pop()
        payee, due = creditors.pop()
        amount = min(owed, due)
        transfers.append((payer, payee, amount))
        if owed > amount:
            debtors.append((payer, owed - amount))
        if due > amount:
            creditors.append((payee, due - amount))
    if debtors or creditors:
        raise ValueError("淨額總和必須為 0 才能結清")
    return transfers
