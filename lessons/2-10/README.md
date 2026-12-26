# 2-10　讓機器先把關：ruff、型別提示、一行驗收指令

> 影片：https://youtu.be/xcLWhhhgNDg｜網頁版：https://lzrong0203.github.io/plusform-course/2-10/

這課大約 50 分鐘。三圈比例 40／25／35。Windows 同學：指令在 Git Bash 照打，⌘ 換成 Ctrl（安裝見 0-W）。
要會的：型別提示（1-20）、pytest（2-3）、uv add --dev（2-3）、子指令（2-9）、需求單四段（2-8）、存檔點（0-7）。

程式跑得起來，不代表沒有問題。這一課在帳本裝兩個**檢查工具**，讓機器先看一遍：
**ruff** 看寫法（沒用到的 import、會藏住錯誤的寫法、排版），**mypy** 看型別（該給整數的地方給了文字）。
最後把它們跟 pytest 接成**一行驗收指令**，寫進需求單的「怎樣算做完」。檢查都在你的電腦上跑，**不連網**。

## 1. 題目

**第①圈：自己來（裝 ruff、mypy，照它們說的改）。**

A. 在帳本資料夾打：

```bash
uv add --dev ruff mypy
```

跟 2-3 裝 pytest 一樣，寫進 `pyproject.toml` 的 dev 那一組（寫程式時才用，程式跑起來不需要）。

B. 打 `uv run ruff check lessons/2-10`：列出 5 條。每一條第一行是**規則代號**和說明，下一行 `-->` 後面是「檔名:第幾行:第幾個字」；代號後面有 `[*]` 的，它會自己改。

```bash
uv run ruff check --fix lessons/2-10
```

修掉 2 條（import 的順序、沒用到的 `import os`）。剩下 3 條要自己看懂再改：
- **E722**（`load()` 的 `except:` 什麼錯都接）：改成 `except FileNotFoundError:`，只接「還沒有帳」這一種。
- **F841**（`report()` 的 `count` 算了沒用到）：刪掉那一行。
- **PLW1510**（在 `tests/test_cli.py`）：先留著，第②圈再回來。

C. 排版交給它：`uv run ruff format lessons/2-10`（只想看哪些檔要排、不改檔：`uv run ruff format --check lessons/2-10`）。

D. 打 `uv run mypy lessons/2-10`：`Success`。可是起點的函式一個型別提示都沒寫，mypy 預設**不看沒寫型別提示的函式**。加上 `--strict`：

```bash
uv run mypy --strict lessons/2-10
```

15 個錯誤：6 個說函式沒寫型別提示（`Function is missing a type annotation` 這一類）、8 個說你呼叫了這種函式，補好就一起消失。照它說的補（1-20 教過的寫法）：

```python
def load() -> list[dict[str, str]]:
def add(amount: int, category: str) -> None:
def show_list() -> None:
def report(month: int | None = None) -> None:
    totals: dict[str, int] = {}
def ask() -> None:
def main() -> None:
```

再打一次 `uv run mypy --strict lessons/2-10`：剩一個，在 `ask` 那一行：`Argument 1 to "add" has incompatible type "str"; expected "int"`。
先別改。在帳本打 `uv run lessons/2-10/ledger.py ask`，金額打**一百**、分類打餐飲，再打 `uv run lessons/2-10/ledger.py report`，看會怎樣（答 `lint.txt` 第 3 題前先試）。
看完，打開 `entries.csv` 把最後那一行（`…,餐飲,一百`）刪掉（最後留一個空行，不然下一筆會黏在同一行），存檔。

E. 照 mypy 說的改：`ask` 裡 `add(amount, category)` 改成 `add(int(amount), category)`。`uv run mypy --strict lessons/2-10` 要 `Success`；
再打 ask、金額打一百：這次在 `int()` 那裡就停下來，帳本不會多一行。
`uv run pytest lessons/2-10/tests/test_cli.py` 五個都過（`test_last.py` 是第③圈的需求，現在沒過是對的）。答 `lint.txt` 3 題。

**第②圈：跟 AI 學（看不懂的規則，只准問白海豹「規則頁在哪裡」）。**

`uv run ruff check lessons/2-10` 只剩一條：`PLW1510 subprocess.run without explicit check argument`。它給的修法是加 `check=False`，還說這個建議可能不對、要人看過。
這一圈的規矩：**只准問白海豹（家教）這條規則的官方說明在哪一頁**，要不要改、怎麼改，自己讀了規則頁再決定。問法照抄也可以：

```
ruff 說我的 tests/test_cli.py 有 PLW1510。我看不懂它在講什麼。
只告訴我這條規則的官方說明在哪一頁，不要給程式碼，也不要直接告訴我答案。
```

沒有家教專案的同學：用聊天版 AI，同一段話照貼（它還是給了答案，就當沒看到，自己去規則頁讀）。
規則頁（ruff 官方文件，每條規則一頁）看三段：**What it does**（它抓什麼）、**Why is this bad?**（為什麼抓）、最後那句給的兩種寫法。
先試 `check=True`，跑 `uv run pytest lessons/2-10/tests/test_cli.py`：哪一個沒過？為什麼？想通了，選一種寫法改好，五個都過、ruff 沒有警告。
寫 `seal.md`，答 `seal.txt` 3 題。

<details><summary>讀了十分鐘還讀不懂，再打開</summary>

規則頁原句：「By default, subprocess.run does not check the return code of the process it runs. This can lead to silent failures. Instead, consider using check=True to raise an exception if the process fails, or set check=False explicitly to mark the behavior as intentional.」
`check=True`：跑的程式結束代碼不是 0，就丟出錯誤。`test_no_command` 要測「什麼子指令都不打會被擋下來」，ledger.py 本來就會用結束代碼 2 結束，所以這裡要寫 `check=False`：寫出來，看的人就知道是故意的。

</details>

**第③圈：一行驗收指令全過，才算做完。**

1. 把四道檢查用 `&&` 接成一行（`&&`：前面那一道過了，才跑後面那一道）。在帳本資料夾打：

   ```bash
   uv run ruff check lessons/2-10 && uv run ruff format --check lessons/2-10 && uv run mypy --strict lessons/2-10 && uv run pytest lessons/2-10
   ```

   Windows：在 Git Bash 打，一模一樣（舊的 Windows PowerShell 5 不認得 `&&`）。停在最後一道：`test_last.py` 沒過，因為還沒有 `last`。
2. 打開 `需求單.md`：要做的是 `last`（這個分類最後一筆）。把最後一段「怎樣算做完」改成：**在帳本資料夾打這一行，全部通過（附上輸出）**，下面貼上那一行。
3. 到原始碼控制面板按存檔點，說明寫「交辦前」。
4. 在 Copilot Chat 按 New Chat，看狀態這類唯讀的指令，它可能不問就直接跑（影片裡它先跑了一個 git 指令，才跳卡片問驗收那一行）。下面那一格維持 **Copilot**、模式與權限維持預設（標著 Recommended 的那個先不要選），貼上這一句：

   ```
   照 lessons/2-10/需求單.md，在 lessons/2-10/ledger.py 加上 last 子指令。做完附上一行驗收指令的輸出。它要執行的指令先給我看。
   ```

   它要是先停下來問，回它：`可以。先加上 last，做完再跑這一行。`

   沒開 GitHub 帳號：自己照第 2 節「last 的寫法」加。
5. 它說做完了，自己再打一次那一行：全部通過。再打 `uv run lessons/2-10/ledger.py last 餐飲`、`last 咖啡`（帳本裡沒有咖啡）看看。按存檔點（說明寫「2-10 last」）。
6. **全過，就一定沒問題嗎？** 打開 `ledger_b.py`：課程準備的另一份 last（**範例示意，不是 AI 交的**）。換上去試：

   ```bash
   cp lessons/2-10/ledger_b.py lessons/2-10/ledger.py
   uv run lessons/2-10/ledger.py last 咖啡
   ```

   先猜一行驗收指令會怎樣，再打一次。找到原因（`# type: ignore` 那一行），把那段註解拿掉再跑一次 mypy 看看。
   看完換回你自己的：`git restore lessons/2-10/ledger.py`。
7. 需求單的「限制」加一條：**不准用 `# noqa`、`# type: ignore` 把檢查關掉**。答 `gate.txt` 3 題，按存檔點（說明寫「2-10 完成」）。

## 2. 提示

- **有 `[*]` 的才會自己改**：`ruff check --fix` 只改它確定安全的；其他的自己看懂再改。
- **mypy 不看沒寫型別提示的函式**：一行驗收指令用 `mypy --strict`，還沒寫的，它一個一個告訴你。
- **input() 拿到的是文字**：要整數就 `int(...)`；mypy 看得到「文字交給要整數的函式」。
- **規則看不懂，讀規則頁**：What it does、Why is this bad? 兩段；給兩種寫法時，選哪個看你的用意。
- **一行驗收指令**：ruff check → ruff format --check → mypy --strict → pytest，用 `&&` 接，停在哪一道就先修那一道。
- **全過以後，再看一眼有沒有把檢查關掉**：`# noqa`、`# ruff: ignore`、`# ruff: disable`（ruff）、`# type: ignore`（mypy）是正式用法，誰都可以加；加了，那一行（或那一段）就不檢查。
- **last 的寫法**（沒開 GitHub 帳號的同學用；課程把同一份需求單交給 AI 四次，三次用 Codex、一次用 Copilot，四次寫的都是這幾行，只有 Copilot 把函式取名叫 `show_last`）：

  ```python
  def last(category: str) -> None:
      for row in reversed(load()):
          if row["分類"] == category:
              print(row["日期"], row["分類"], row["金額"])
              return
  ```

  `main()` 裡加 `p_last = sub.add_parser("last", help="這個分類最後一筆")`、`p_last.add_argument("category", help="分類")`，最下面加 `elif args.cmd == "last":` 呼叫 `last(args.category)`。
  `reversed(...)` 從最後一筆往前看；找不到就什麼都不印（想印一句「還沒有咖啡的帳」也可以）。

## 3. 開始前要打的指令

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 2-10
```

它會把起點檔複製到你的帳本 `lessons/2-10/`：`ledger.py`、`entries.csv`、`tests/test_cli.py`、`tests/test_last.py`、`需求單.md`、`ledger_b.py`、`lint.txt`、`seal.md`、`seal.txt`、`gate.txt`。
`ledger.py` 是 2-9 做完的樣子，多了一個 `ask`（一題一題問金額和分類）。

用 VS Code 打開帳本，在下面的終端機（帳本資料夾）打：

```bash
uv add --dev ruff mypy
uv run ruff check lessons/2-10
uv run mypy --strict lessons/2-10
```

檢查的時候**回到課程資料夾**：

```bash
cd ~/code/plusform-course
uv run check.py 2-10
```

## 4. 成品示範

```
$ uv run ruff check lessons/2-10 && uv run ruff format --check lessons/2-10 && uv run mypy --strict lessons/2-10 && uv run pytest lessons/2-10
All checks passed!
6 files already formatted
Success: no issues found in 4 source files
...
6 passed
$ uv run lessons/2-10/ledger.py last 餐飲
2026-12-12 餐飲 180
```

（`last 餐飲` 用的是起點的 `entries.csv`；你自己記過的帳也會算進去。`6 files` 是 ruff format 會看的檔（4 個 .py，加上需求單.md、seal.md 這兩個 .md），`4 source files` 是 mypy 看的 .py 檔；數字跟著資料夾裡的檔變。）

## 5. 怎麼測

`uv run check.py 2-10` 會先問你：「你覺得會過幾題？」填一個數字再按 Enter（只是記錄，跟實際結果對照用），它才開始檢查。

check 用你帳本 `.venv` 裡的 ruff、mypy、pytest，把你的檔複製到暫存資料夾再檢查，不動你帳本裡的檔案。
第一圈：ruff、mypy 裝進帳本、lint.txt 3 題、ledger.py 過 ruff check／ruff format --check／mypy --strict、ask（打 120 照常記、打一百帳本不能被寫壞）；第二圈：tests/test_cli.py（沒有 PLW1510、排好版、拿正確版的 ledger.py 跑五個都過）、seal.md、seal.txt 3 題；第三圈：last 餐飲、last 咖啡 不當掉、ledger.py 沒有把檢查關掉的註解、gate.txt 3 題、ledger.py 和 tests/test_cli.py 存進存檔點。

| 看到 | 原因 | 怎麼辦 |
|---|---|---|
| `error: Failed to spawn: ruff`（或 mypy） | 帳本還沒裝 | 在帳本資料夾打 `uv add --dev ruff mypy` |
| `Would reformat: lessons/2-10/ledger.py` | 排版跟 ruff 的不一樣 | `uv run ruff format lessons/2-10` |
| mypy `Function is missing a return type annotation`，note 寫 `Use "-> None"` | 函式沒寫回傳型別 | 沒有 return 的函式，`def` 那一行最後寫 `-> None` |
| mypy `Need type annotation for "totals"` | 空的 dict，mypy 猜不到裡面放什麼 | `totals: dict[str, int] = {}` |
| `ValueError: invalid literal for int() with base 10: '一百'` | report 加總時碰到帳本裡的「一百」 | 打開 `entries.csv` 刪掉那一行；ask 改成先 `int(amount)` |
| 改成 `check=True`，`test_no_command` 沒過：`CalledProcessError` | 這個測試就是要看程式被擋下來 | 讀規則頁的兩種寫法，這裡寫 `check=False` |
| 一行驗收指令停在 pytest：`invalid choice: 'last'` | 還沒有 `last` | 第③圈交辦（或照第 2 節自己加） |
| check 說「把檢查關掉了」 | ledger.py 或 test_cli.py 有 `# noqa`、`# type: ignore` | 拿掉那段註解，照檢查說的改程式 |
| `error: Failed to spawn: check.py` | 你不在課程資料夾裡 | 先打 `cd ~/code/plusform-course` |

## 6. 怎麼交

check 全對就算這課過了，它會記在你帳本的 `.check/` 裡，不用上傳。

技能樹上這課的葉子，要過兩課以後、改天答對回顧題才會長出來。下一課是 2-11〈兩種做法選哪個：取捨的語言〉。
