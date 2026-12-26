# 範例示意：課程真的把需求單交給 AI，交回來的原樣（codex exec 預設設定，2026-12-22）。
# 沒開 GitHub 帳號的同學，在帳本資料夾打：cp lessons/2-11/ai_bench.py lessons/2-11/bench.py
import timeit
from functools import partial
from random import Random

import settle_max
import settle_order
from split import balances

BILL_COUNT = 10_000
ROUNDS = 5


def make_bills(people_count: int) -> list[tuple[str, int, list[str]]]:
    rng = Random(42)
    people = [f"成員{i}" for i in range(people_count)]
    bills = []
    for _ in range(BILL_COUNT):
        group = rng.sample(people, 4)
        bills.append((group[0], rng.randint(100, 3000), group))
    return bills


def benchmark(people_count: int, runs: int) -> None:
    # 先彙總帳單，計時時兩種寫法共用同一份淨額。
    nets = balances(make_bills(people_count))
    active = sum(net != 0 for net in nets.values())
    print(f"{len(nets):,} 人（淨額非零 {active:,} 人，每輪 {runs:,} 次）")
    for module in (settle_max, settle_order):
        settle = partial(module.settle, nets)
        times = timeit.repeat(settle, repeat=ROUNDS, number=runs)
        microseconds = min(times) / runs * 1_000_000
        print(f"  {module.__name__ + '.settle':<20} {microseconds:>10,.3f} 微秒/次")


if __name__ == "__main__":
    print(
        f"{BILL_COUNT:,} 筆帳，每筆 4 人分攤。只計 settle，取 {ROUNDS} 輪中最快一輪的平均耗時。"
    )
    benchmark(4, 10_000)
    benchmark(100, 100)
    benchmark(1_000, 3)
