# 課程準備：挑最大的。每一次找欠最多的人，付給該拿回最多的人。
def settle(nets: dict[str, int]) -> list[tuple[str, str, int]]:
    """交回轉帳清單，一筆是（誰付, 付給誰, 金額）。不超過人數−1 筆。"""
    rest = {name: net for name, net in nets.items() if net != 0}
    transfers = []
    while rest:
        payer = min(rest, key=lambda name: rest[name])
        payee = max(rest, key=lambda name: rest[name])
        amount = min(-rest[payer], rest[payee])
        transfers.append((payer, payee, amount))
        rest[payer] += amount
        rest[payee] -= amount
        rest = {name: net for name, net in rest.items() if net != 0}
    return transfers
