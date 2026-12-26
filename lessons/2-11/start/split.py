# 課程準備：1-4、2-3 的分帳（零頭從名單第一個人開始，一人多 1 元），補上 2-10 教的型別提示
def split(total: int, people: int) -> list[int]:
    if people < 1:
        raise ValueError(f"人數至少要 1 個人：{people}")
    each = total // people
    extra = total % people
    return [each + 1] * extra + [each] * (people - extra)


def balances(bills: list[tuple[str, int, list[str]]]) -> dict[str, int]:
    """每個人的淨額：付出去的錢 − 該分攤的錢。正的該拿回來，負的該付出去（2-8）。"""
    nets: dict[str, int] = {}
    for payer, amount, people in bills:
        nets[payer] = nets.get(payer, 0) + amount
        for person, share in zip(people, split(amount, len(people))):
            nets[person] = nets.get(person, 0) - share
    return nets
