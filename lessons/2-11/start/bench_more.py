# 課程準備：再量兩件事。一、加總也算進去；二、人數一直變多。跑完大約要半分鐘。
import random
import timeit

import settle_max
import settle_order
from split import balances

random.seed(211)  # 固定亂數：每次跑都是同一組假帳


def cost(code: str, names: dict[str, object], times: int) -> float:
    """跑 times 次算平均，量 3 輪看最快的那一輪，交回一次要幾毫秒。"""
    seconds = timeit.repeat(code, globals=names, number=times, repeat=3)
    return min(seconds) / times * 1000


def fake_nets(people: int) -> dict[str, int]:
    """假的淨額：每個人 −5000 到 5000 元，最後一個人補到加起來是 0。"""
    nets = {f"{i} 號": random.randint(-5000, 5000) for i in range(1, people)}
    nets[f"{people} 號"] = -sum(nets.values())
    return nets


everyone = [f"{i} 號" for i in range(1, 11)]
bills = [
    (random.choice(everyone), random.randint(100, 3000), everyone) for _ in range(10000)
]
nets = balances(bills)
add = cost("balances(bills)", {"balances": balances, "bills": bills}, 10)
a = cost("settle(nets)", {"settle": settle_max.settle, "nets": nets}, 1000)
b = cost("settle(nets)", {"settle": settle_order.settle, "nets": nets}, 1000)
print("一萬筆帳、十個人（單位是毫秒，1 秒是 1000 毫秒）")
print(f"  挑最大的：加總 {add:.3f} ＋ 結清 {a:.3f} ＝ {add + a:.3f}")
print(f"  照順序　：加總 {add:.3f} ＋ 結清 {b:.3f} ＝ {add + b:.3f}")

print("人數變多，只看結清（毫秒）")
for people in (10, 100, 1000, 10000):
    nets = fake_nets(people)
    times = 10000 // people  # 太快的多跑幾次，再除回來
    a = cost("settle(nets)", {"settle": settle_max.settle, "nets": nets}, times)
    b = cost("settle(nets)", {"settle": settle_order.settle, "nets": nets}, times)
    print(f"  {people:>5} 人　挑最大的 {a:.3f}　照順序 {b:.3f}", flush=True)
