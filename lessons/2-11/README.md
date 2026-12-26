# 2-11　兩種做法選哪個：取捨的語言

> 影片：https://youtu.be/ibJifO9Ve0k｜網頁版：https://lzrong0203.github.io/plusform-course/2-11/

這課大約 50 分鐘。三圈比例 30／30／40。Windows 同學：指令在 Git Bash 照打，⌘ 換成 Ctrl（安裝見 0-W）。
要會的：推導式（1-17）、lambda 和 sorted 的 key（1-20）、pytest（2-3）、CSV 讀出來都是文字（2-4）、分帳與淨額（2-8）、ruff 和 mypy（2-10）。

同一件事常常有兩種寫法，檢查也都過了。這一課不教「哪一種比較好」，教你怎麼**把選擇講清楚**：比四樣（好不好讀、好不好測、快不快、要不要裝東西），再寫下三句話：**選哪個、為什麼、什麼情況下會改選**。

## 1. 題目

**第①圈：自己來（最直白的寫法）。**

A. 打開 `biggest.py`。`load()` 把 `entries.csv` 讀成一串 dict，三個值都是文字。你要寫的是 `biggest(rows, month)`：這個月每個分類，金額最大的那一筆。用一個 for 迴圈，一筆一筆看：

- 不是這個月的，跳過（`continue`）
- 這個分類還沒有，或是比現在那一筆大，就放進 `best`

B. 在帳本資料夾打（上一課的檢查，換成這一個檔）：

```bash
uv run ruff check lessons/2-11/biggest.py && uv run mypy --strict lessons/2-11/biggest.py && uv run pytest lessons/2-11/tests/test_biggest.py
```

全過以後，再跑一次程式，自己對一遍帳本：

```bash
uv run lessons/2-11/biggest.py
```

12 月的餐飲有兩筆，85 元和 180 元。它印的是哪一筆？印成 85 的話，你比的是文字。

C. 在 `tests/test_biggest.py` 補一個測試 `test_two_digits`（餐飲一筆 180、一筆 85，要留 180），先看它紅，再把兩邊的金額都用 `int(...)` 轉成整數，讓它綠。答 `plain.txt` 3 題。

**第②圈：跟 AI 學（一行版，自己講一遍）。**

A. `ai_oneline.py`、`ai_loop.py` 是課程真的請 AI 寫的兩個版本，交回來的原樣（`codex exec` 預設設定，2026-12-22）。把 `tests/test_biggest.py` 最上面那一行 import 換掉，**同一份測試**就能測它們：

```python
from ai_oneline import biggest
```

跑 `uv run pytest lessons/2-11/tests/test_biggest.py`，再換成 `from ai_loop import biggest` 跑一次。兩版都過。

B. 打 `uv run ruff format lessons/2-11/ai_oneline.py`，再打開來看：一行排成八行。

C. 先把一行版用自己的話講一遍，寫進 `explain.md`。再請家教（白海豹）聽你講，**只指出哪裡講錯，不要重寫程式**。沒有家教專案的同學，用聊天版 AI，把八行程式和下面這段一起貼上：

```
這是 AI 寫的一行版。我一段一段講給你聽，哪裡講錯告訴我，先不要幫我重寫程式。
最裡面那一段，挑出這個月的帳。
sorted 那一段，照金額由小排到大。
大括號那一段，每個分類放進 dict。
所以最後留下的是最大的那一筆。
```

D. 交通有兩筆都是 500 元（12/3、12/17）。三份各留哪一筆？需求沒有寫，AI 就自己選了。熊決定**留先記的那一筆**，補一個測試 `test_same_amount`（交通兩筆都是 500，要留先記的那一筆）。AI 的兩版都紅，紅字裡看得到它留下的是 `2026-12-17` 那一筆。
試著改：迴圈版要改哪一個字？一行版加上 `reverse=True` 會怎樣？

E. 選一版。影片裡熊留下自己的迴圈版：說得出每一行在做什麼，規則改了知道改哪裡。你選一行版也可以，理由要講得出來。
**記得把 import 改回 `from biggest import biggest`**，四個測試都過。答 `pick.txt` 3 題。

**第③圈：交出去（請 AI 量快慢，數字自己判讀）。**

兩種分帳寫法，測試都過，都不超過人數−1 筆：

- `settle_max.py`（挑最大的）：每一次找欠最多的人，付給該拿回最多的人。
- `settle_order.py`（照順序）：照名單的順序，從最後一個開始配，沒結清的放回去再配。這是 2-8 第二次交辦、AI 交回來的那一份。

1. 到原始碼控制面板按存檔點，說明寫「交辦前」。
2. 打開 `需求單.md` 看一遍，在 Copilot Chat 按 New Chat，下面那一格維持 **Copilot**、模式與權限維持預設，貼上這一句：

   ```
   照 lessons/2-11/需求單.md，寫 lessons/2-11/bench.py。做完附上跑出來的輸出。它要執行的指令先給我看。
   ```

   沒開 GitHub 帳號：在帳本資料夾打 `cp lessons/2-11/ai_bench.py lessons/2-11/bench.py`（課程用同一份需求單交給 AI，拿回來的原樣）。
3. 看它的輸出，找三件事：**單位是什麼**（微秒是百萬分之一秒）、**幾個人**、**它量了哪一段**（有沒有把加總算進去）。它沒印幾個人，就打開 `bench.py` 找。
4. 跑課程準備的 `bench_more.py`（大約半分鐘）：一萬筆帳從加總到結清各花多久；人數變成 100、1000、10000 又是多久。

   ```bash
   uv run lessons/2-11/bench_more.py
   ```

5. 跑 `try_order.py`：同一趟旅行、同樣三筆帳，換一個順序記，兩份的轉帳清單會不會變？程式會自己用兩種順序各跑一次，不用改檔。

   ```bash
   uv run lessons/2-11/try_order.py
   ```

6. 答 `numbers.txt` 3 題，寫 `取捨卡.md`：選哪一份、三個理由、什麼情況下會改選。沒有標準答案，選哪一份都可以，每一個理由都要講得出你是看到什麼才這樣說。按存檔點（說明寫「2-11 完成」）。

## 2. 提示

- **先寫直白的**：一步一行，哪一步錯了看得出來。先對，再談快不快、短不短。
- **CSV 讀出來都是文字**：`"85" > "180"` 是 True（從第一個字開始比，8 比 1 大）。要比金額，先 `int(...)`。
- **同一份測試**：兩種寫法的函式名字、參數、交回來的東西都一樣，換一行 import 就能比。
- **一行版為什麼對**：由小排到大，同一個分類再放進 dict 一次，後面的蓋掉前面的，最後留下最大的。
- **看數字三件事**：單位、會用在多少人多少筆、量的是哪一段。「快幾倍」要跟數字本身一起看。
- **量好幾輪，看最快的那一輪**：電腦同時在忙別的，那一輪就會比較慢（`timeit` 官方文件也是這樣建議）。
- **取捨卡的例子**（熊寫的，不是標準答案）：

  ```
  我選哪一份：挑最大的
  理由一：換個順序記帳，清單幾乎都一樣（try_order.py，課程試了一萬趟）
  理由二：十個人的時候兩份都不到萬分之一秒，慢的那一份也感覺不到（bench_more.py）
  理由三：規則一句話講得完，欠最多的先付給該拿最多的
  什麼情況下會改選：要是上萬個人一起分帳，它要跑好幾秒，就換照順序的
  ```

  選照順序的，也寫得出站得住腳的卡：例如「人數多少都一下子算完」，改選的情況寫「朋友問為什麼清單每次不一樣」。

## 3. 開始前要打的指令

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 2-11
```

它會把起點檔複製到你的帳本 `lessons/2-11/`：`biggest.py`、`entries.csv`、`tests/`、`ai_oneline.py`、`ai_loop.py`、`settle_max.py`、`settle_order.py`、`split.py`、`需求單.md`、`ai_bench.py`、`bench_more.py`、`try_order.py`、`conftest.py`、`plain.txt`、`explain.md`、`pick.txt`、`numbers.txt`、`取捨卡.md`。

用 VS Code 打開帳本，在下面的終端機（帳本資料夾）打：

```bash
uv run pytest lessons/2-11
```

一開始 `tests/test_biggest.py` 的兩個是紅的（`biggest.py` 還沒寫），`tests/test_settle.py` 的三個是綠的，這是對的。

檢查的時候**回到課程資料夾**：

```bash
cd ~/code/plusform-course
uv run check.py 2-11
```

## 4. 成品示範

```
$ uv run lessons/2-11/biggest.py
2026-12-03 交通 500
2026-12-12 餐飲 180
2026-12-13 娛樂 320
$ uv run pytest lessons/2-11/tests/test_biggest.py
4 passed
```

```
$ uv run lessons/2-11/bench_more.py
一萬筆帳、十個人（單位是毫秒，1 秒是 1000 毫秒）
  挑最大的：加總 8.919 ＋ 結清 0.012 ＝ 8.930
  照順序　：加總 8.919 ＋ 結清 0.002 ＝ 8.921
人數變多，只看結清（毫秒）
     10 人　挑最大的 0.011　照順序 0.002
    100 人　挑最大的 0.791　照順序 0.022
   1000 人　挑最大的 72.611　照順序 0.233
  10000 人　挑最大的 8567.087　照順序 2.525
```

（秒數每台電腦都不一樣，看的是大概差多少。）

## 5. 怎麼測

`uv run check.py 2-11` 會先問你：「你覺得會過幾題？」填一個數字再按 Enter（只是記錄，跟實際結果對照用），它才開始檢查。

第一圈：你的 test_biggest.py 在正確版上全過、抓得到兩個壞版本（金額當文字比、別的月份也算）、biggest.py 六筆小帳、plain.txt 3 題；第二圈：test_same_amount 抓得到「留後記的」那一版、explain.md、pick.txt 3 題；第三圈：bench.py 跑得完、兩份都量到（不看快慢）、numbers.txt 3 題、取捨卡.md、存檔點。

| 看到 | 原因 | 怎麼辦 |
|---|---|---|
| 12 月餐飲印出 85 | 金額當文字比 | 兩邊都先 `int(...)` 再比 |
| check 說 test_biggest.py 在正確版上沒過：`No module named 'ai_loop'` | 第②圈換過的 import 還沒改回來 | 第一行 import 改回 `from biggest import biggest` |
| 加了 `reverse=True`，每個分類都變成最小的 | 由大排到小，後面放進去的比較小，把大的蓋掉了 | 拿掉 `reverse=True`；要留先記的，改成 `reversed(rows)` |
| `ModuleNotFoundError: No module named 'settle_max'` | 不是用 `uv run lessons/2-11/…` 跑，或檔案搬走了 | 在帳本資料夾照上面的指令打 |
| bench_more.py 跑很久沒動 | 一萬個人那一行本來就要十幾秒 | 等它印完；電腦比較慢的可能要一分鐘 |
| check 說 bench.py 跑了 90 秒還沒結束 | 次數太多 | 請 AI 把 `number` 調小，或用 `ai_bench.py` |
| `error: Failed to spawn: check.py` | 你不在課程資料夾裡 | 先打 `cd ~/code/plusform-course` |

## 6. 怎麼交

check 全對就算這課過了，它會記在你帳本的 `.check/` 裡，不用上傳。

技能樹上這課的葉子，要過兩課以後、改天答對回顧題才會長出來。下一課是 2-12〈Lv2 關卡：帳本 v2〉。
