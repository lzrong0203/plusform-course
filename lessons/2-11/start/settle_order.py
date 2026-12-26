# 課程準備：照順序。2-8 第二次交辦，AI 交回來的 settle（補上型別提示，做法沒有改）。
def settle(nets: dict[str, int]) -> list[tuple[str, str, int]]:
    """交回轉帳清單，一筆是（誰付, 付給誰, 金額）。不超過人數−1 筆。"""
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
    return transfers
