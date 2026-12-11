# 2-8 壞版本 m1（課程準備）：balances 算每個人的淨額；settle 每次讓欠最多的付給被欠最多的
from split import split


def balances(bills):
    """每個人付出去的錢，減掉該分攤的錢。正的是該拿回來，負的是該付出去。

    一筆帳是 (付款人, 金額, 分攤的人)；每一筆用 split 分，零頭從分攤名單第一個人開始。
    沒在分攤名單裡的人不分這一筆；付款人不一定在名單裡。
    """
    everyone = []
    for payer, amount, people in bills:
        for person in people:
            if person not in everyone:
                everyone.append(person)
    nets = {}
    for payer, amount, people in bills:
        nets[payer] = nets.get(payer, 0) + amount
        for person, share in zip(everyone, split(amount, len(everyone))):
            nets[person] = nets.get(person, 0) - share
    return nets


def settle(nets):
    """交回轉帳清單，一筆是 (誰付, 付給誰, 金額)，轉完每個人都是 0。

    每次讓欠最多的，付給被欠最多的，金額取兩邊比較小的那個：
    每一筆至少讓一個人結清，所以不會超過人數−1 筆。
    """
    if sum(nets.values()) != 0:
        raise ValueError("淨額加起來要是 0")
    rest = {name: net for name, net in nets.items() if net != 0}
    transfers = []
    while rest:
        payee = max(rest, key=rest.get)
        payer = min(rest, key=rest.get)
        amount = min(rest[payee], -rest[payer])
        transfers.append((payer, payee, amount))
        rest[payee] = rest[payee] - amount
        rest[payer] = rest[payer] + amount
        rest = {name: net for name, net in rest.items() if net != 0}
    return transfers
