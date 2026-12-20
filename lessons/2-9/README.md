# 2-9　命令列程式與讀官方文件

> 影片：https://youtu.be/tY52eCju460｜網頁版：https://lzrong0203.github.io/plusform-course/2-9/

這課大約 50 分鐘。三圈比例 40／25／35。Windows 同學：指令在 Git Bash 照打，⌘ 換成 Ctrl（安裝見 0-W）。
要會的：函式和 `if`／`elif`（1-9、1-18）、CSV（2-4）、pytest（2-3）、存檔點（0-7）。

你一直在打 `uv run check.py start 2-8`、`uv run check.py tree`：程式名稱後面接一個動作（start、tree），這種動作叫**子指令**。
這一課把帳本也做成這樣：打一行 `uv run lessons/2-9/ledger.py add 120 餐飲` 就記好一筆，不用一題一題回答 `input()`。
第③圈是一題**計時題**：十五分鐘，只准查 Python 官方文件，學會一個前面沒教過的功能。**測試和 check 都不連網**。

## 1. 題目

**第①圈：自己來（sys.argv、argparse、三個子指令）。**

A. 在帳本資料夾打：

```bash
uv run lessons/2-9/argv.py add 120 餐飲
```

印出來的是 `sys.argv`：程式名稱後面打的字，程式拿到的是一個 list。數一數有幾樣，`'120'` 外面有沒有引號（答 `argv.txt` 第 1、2 題）。
自己從 `sys.argv` 一個一個拆也可以，可是金額打錯、少打一個字、要印說明，全部都要自己寫。Python 內建的 **argparse** 幫你做這些。

B. 打開 `ledger.py`：上面四個函式（`load`、`add`、`show_list`、`report`）已經寫好，帳記在旁邊的 `entries.csv`。在最上面加 `import argparse`，把最下面的 `main()` 改成：

```python
def main():
    parser = argparse.ArgumentParser(description="帳本")
    sub = parser.add_subparsers(dest="cmd")
    p_add = sub.add_parser("add", help="記一筆")
    p_add.add_argument("amount", type=int, help="金額")
    p_add.add_argument("category", help="分類")
    sub.add_parser("list", help="列出每一筆")
    sub.add_parser("report", help="各分類合計")
    args = parser.parse_args()
    if args.cmd == "add":
        add(args.amount, args.category)
    elif args.cmd == "list":
        show_list()
    elif args.cmd == "report":
        report()
```

- `add_subparsers(dest="cmd")`：要開始有子指令了；打的是哪一個子指令，存在 `args.cmd`。
- `add_parser("add")`：一個子指令一個名字，它底下的 `add_argument` 只屬於它。
- `type=int`：命令列打的字一律是文字，`type=int` 讓 argparse 幫你轉成整數；轉不了（打成「一百」）就印出 `invalid int value` 擋下來，不會跳出 Traceback。

C. 在帳本資料夾試三個子指令，再試 `-h`（argparse 自動做好的說明）：

```bash
uv run lessons/2-9/ledger.py add 120 餐飲
uv run lessons/2-9/ledger.py list
uv run lessons/2-9/ledger.py report
uv run lessons/2-9/ledger.py add -h
uv run pytest lessons/2-9
```

`tests/test_cli.py` 是課程準備的測試：用 Python 的 `subprocess` 真的打一次指令，看印出來的對不對。這時候應該 **3 passed、1 failed**：沒過的是 `test_no_command`，第②圈處理。答 `argv.txt` 第 3 題。

**第②圈：跟 AI 學（只准問白海豹「該去文件的哪一節找」）。**

什麼子指令都不打，只打 `uv run lessons/2-9/ledger.py`：什麼都沒印，也沒有錯誤。使用的人不知道該打什麼。
這一圈的規矩：**只准問白海豹（家教）該去官方文件的哪一節找**，答案自己在文件裡找。問法照抄也可以：

```
我的 ledger.py 用 argparse 做了 add、list、report 三個子指令。什麼子指令都不打的時候，它什麼都沒印，也沒有錯誤。
只告訴我該去 Python 官方文件 argparse 的哪一節找，不要給程式碼，也不要直接告訴我答案。
```

沒有家教專案的同學：用聊天版 AI，同一段話照貼（它還是給了答案，就當沒看到，自己去文件找那一句）。
到牠說的那一節，看參數說明：哪一個參數跟「一定要給子指令」有關？沒寫的時候是什麼？
照著改 `add_subparsers(...)` 那一行，再打一次 `uv run lessons/2-9/ledger.py`：要印出 usage 和一行錯誤，告訴你少了什麼。`uv run pytest lessons/2-9` 四個都過。

<details><summary>找了十分鐘還找不到，再打開</summary>

影片裡白海豹說的是 add_subparsers() 那一節。參數說明裡這一行（Python 3.13）：「required - Whether or not a subcommand must be provided, by default False (added in 3.7)」。
改成 `add_subparsers(dest="cmd", required=True)`，什麼都不打會印出 `the following arguments are required: cmd`（`cmd` 就是 `dest` 取的名字）。

</details>

寫 `seal.md`，答 `seal.txt` 3 題。

**第③圈：計時題，十五分鐘只查官方文件（再對照 AI 的摘要）。**

1. 準備好了，在課程資料夾打 `uv run check.py timer 2-9`：它把需求 `month.md` 和測試 `tests/test_month.py` 放進帳本，開始計時（只記錄、不扣分）。
2. 需求：`report` 加一個 `--month`，`report --month 11` 只算 11 月；不加照舊算全部；`--month 13` 要看到看得懂的錯誤，不是一大段 Traceback。`report()` 已經會只算某一個月，你要做的是讓命令列接得到 `--month`。
3. **只准查 docs.python.org**，不問 AI、不搜別的網站。三個找法：
   - **先對版本**：在帳本打 `uv run python --version`（課程是 3.13）。docs.python.org 直接打開的是最新版（2026-12-19 是 3.15），左上角的選單換成 3.13。新版才加的東西，3.13 沒有。
   - **不要從頭讀**：argparse 那一頁很長。用左邊的目錄，或 ⌘F（Windows 是 Ctrl+F）找關鍵字。
   - **讀範例，再找那一句**：文件的範例都是 `>>>` 開頭，先看範例長什麼樣子，再回頭讀上面那一段。

   <details><summary>找了十分鐘還找不到，再打開</summary>

   add_argument() 底下這三節：`name or flags`（`--` 開頭的是可以不給的）、`default`（沒給的時候是 `None`）、`choices`（只准這幾個值；在 `type` 轉換之後才檢查）。

   </details>

4. 寫好跑 `uv run pytest lessons/2-9`（test_month.py 三個要過），存檔。
5. 十五分鐘到了（或做完了），打開 `ai_summary.md`：課程請 AI 摘要同一節（choices）的其中一次，原樣放進來。跟 3.13 文件的 choices 那一節左右並排，**一句一句對**：文件有寫的、文件沒寫的分開。文件沒寫的那一句，自己跑一次確認（例如 `choices=range(1, 13)`），這一步會算進計時，只記錄、不扣分。
   你也可以用自己的 AI 問同一句（「幫我摘要這一節 Python 官方文件：https://docs.python.org/3.13/library/argparse.html#choices 」），一樣一句一句對。
6. 寫 `compare.md`、`passport.md`（學習護照：花了幾分鐘、卡在哪），答 `docs.txt` 3 題，按存檔點（說明寫「2-9 --month」）。

## 2. 提示

- **子指令**：`add_subparsers(dest="cmd")` 拿到一個物件，再 `add_parser("add")`；每個子指令自己 `add_argument`。
- **命令列打的字都是文字**：要數字就寫 `type=int`。
- **`-h` 是送的**：argparse 自動做好；`help="…"` 寫的字會出現在說明裡。
- **只問位置，不問答案**：答案自己在文件找到，下次自己找得到。
- **先對版本，再對原句**：文件選跟自己一樣的版本；AI 講的，要對得到文件那一句，對不到的自己跑一次。
- **choices 在 type 之後才檢查**：寫了 `type=int`，`choices` 裡就要放整數（文件：choices are checked after any type conversions have been performed）。
- **選項太多**：usage 會把 1 到 12 全部列出來；文件那一節最後一句說可以自己指定 `metavar`（選做）。

## 3. 開始前要打的指令

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 2-9
```

它會把起點檔複製到你的帳本 `lessons/2-9/`：`argv.py`、`ledger.py`、`entries.csv`、`tests/test_cli.py`、`ai_summary.md`、`argv.txt`、`seal.md`、`seal.txt`、`docs.txt`、`compare.md`、`passport.md`。
第③圈的 `month.md`、`tests/test_month.py`，等你打 `uv run check.py timer 2-9` 才放進來。

用 VS Code 打開帳本，在下面的終端機（帳本資料夾）打：

```bash
uv run lessons/2-9/argv.py add 120 餐飲
uv run lessons/2-9/ledger.py report
uv run pytest lessons/2-9
```

檢查的時候**回到課程資料夾**：

```bash
cd ~/code/plusform-course
uv run check.py 2-9
```

## 4. 成品示範

```
$ uv run lessons/2-9/argv.py add 120 餐飲
['lessons/2-9/argv.py', 'add', '120', '餐飲']
$ uv run lessons/2-9/ledger.py report --month 11
餐飲 455
交通 500
娛樂 320
合計 1275
$ uv run lessons/2-9/ledger.py report --month 13
usage: ledger.py report [-h] [--month {1,2,3,4,5,6,7,8,9,10,11,12}]
ledger.py report: error: argument --month: invalid choice: '13' (choose from '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12')
```

（`report --month 11` 用的是起點的 `entries.csv`；你自己 add 過的帳也會算進去，數字跟著變。）

## 5. 怎麼測

`uv run check.py 2-9` 會先問你：「你覺得會過幾題？」填一個數字再按 Enter（只是記錄，跟實際結果對照用），它才開始檢查。

check 用 Python 的 `subprocess` 真的打一次指令：把你的 `ledger.py` 複製到暫存資料夾、放一份固定的帳再跑，不動你帳本裡的帳。
第一圈：argv.txt 3 題、三個子指令（add 120 餐飲、list、report，金額打成「一百」要被擋下來）；第二圈：什麼子指令都不打要被擋下來、seal.md、seal.txt 3 題；第三圈：`--month`（11 月、不加、13、abc）、docs.txt 3 題、compare.md、passport.md、ledger.py 存進存檔點。計時題全對時，會印出從開始計時到最後一次存檔 ledger.py 花了幾分鐘。

| 看到 | 原因 | 怎麼辦 |
|---|---|---|
| 打了指令什麼都沒印 | `main()` 還是 `pass`，或 `if args.cmd == ...` 沒寫到那個子指令 | 照第 1 節 B 寫 `main()` |
| `invalid choice: 'reprot'` | 子指令打錯字 | 照它列出來的打（3.13 不會提示你可能要打的） |
| `invalid int value: '一百'` | 金額要打數字 | 這是 `type=int` 擋下來的，對的 |
| `TypeError: ... unexpected keyword argument 'suggest_on_error'` | 照 3.14 以後的文件寫，3.13 沒有這個參數 | 文件左上角換成 3.13，把它拿掉 |
| `invalid choice: '11'`，可是 11 明明在清單裡 | `choices` 放的是文字（`"11"`），`type=int` 已經把 11 轉成整數 | choices 在 type 之後才檢查：choices 也放整數 |
| `report --month 11` 合計跟沒加一樣（或是 0） | 沒把 `args.month` 交給 `report()`，或沒寫 `type=int` | `report(args.month)`，`--month` 寫 `type=int` |
| `error: Failed to spawn: check.py` | 你不在課程資料夾裡 | 先打 `cd ~/code/plusform-course` |

## 6. 怎麼交

check 全對就算這課過了，它會記在你帳本的 `.check/` 裡，不用上傳。在 VS Code 按一個存檔點（說明寫「2-9 完成」）。

技能樹上這課的葉子，要過兩課以後、改天答對回顧題才會長出來。下一課是 2-10〈讓機器先把關：ruff、型別提示、一行驗收指令〉。
