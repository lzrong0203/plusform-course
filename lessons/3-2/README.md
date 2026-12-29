# 3-2　分支、合併、衝突與回到過去

> 影片：https://youtu.be/zppI3Pm2EMs｜網頁版：https://lzrong0203.github.io/plusform-course/3-2/

這課大約 55 分鐘。三圈比例 35／30／35。Windows 同學：指令在 Git Bash 照打，⌘ 換成 Ctrl（安裝見 0-W）。
要會的：存檔點和 `git add`、`git commit`、`git diff`（0-7、3-1）、`uv run pytest`（2-3）、日期切片（2-12）。

程式改到一半，突然要先修別的。這一課把改到一半的放進自己的**分支（branch）**，修完別的再**合併（merge）**回來；兩邊改到同一個地方會**衝突（conflict）**，自己看著解；存錯了，也回得去。

> 這一課改的是 **my-ledger**（上一課搬出來的帳本，`~/code/my-ledger`），作答檔在作業本的 `lessons/3-2/`。兩個資料夾各開一個 VS Code 視窗最清楚。
> 還沒打過 `uv run check.py start 3-2` 的，先看第 3 節。放不下的細節在同資料夾的 [補充.md](補充.md)。

## 1. 題目

**第①圈：自己來（改到一半，先去修別的）。** 下面的指令都在 **my-ledger** 的終端機打。

A. 先確認乾淨：`git status` 要看到 `nothing to commit, working tree clean`，`uv run pytest` 要看到 `11 passed`。

B. 幫 `report` 加上占比，先做到一半就好。`ledger.py` 的 `report()` 裡，印出來的那三行，換成這四行（第一行是新的，第三行後面多了 `total / whole`）：

```python
    whole = sum(totals.values())
    for category, total in totals.items():
        print(category, total, total / whole)
    print("合計", sum(totals.values()))
```

存檔，跑 `uv run ledger.py report --month 11`：每一類後面跟著一長串小數，而且十一月連 2025 年的也算進來了。

C. 把做到一半的放進它自己的分支，存成存檔點，再換回 main：

```bash
git switch -c percent
git add ledger.py
git commit -m "占比做到一半"
git switch main
```

打開 `ledger.py` 看看，剛剛寫的占比還在不在？再看 VS Code 左下角，現在寫的是哪一條分支。

D. 先打 `git status`：要看到 `On branch main` 和 `working tree clean`。不是的話，先回到上一步。對了，再開另一條分支修年份：

```bash
git switch -c fix-year
```

`ledger.py` 要改四個地方。

第一個，`report()` 的參數換名字，現在收的是 `2026-11`：

```python
def report(year_month: str | None = None) -> None:
```

第二個，年和月一起比（跟 `export` 一樣），原本比月份的那兩行換成：

```python
        if year_month is not None and row["日期"][:7] != year_month:
            continue  # 有給月份：年和月都要一樣才算
```

第三個，印合計的上面加兩行，寫清楚是哪一年哪個月：

```python
    if year_month is not None:
        print(year_month, end=" ")  # 寫清楚是哪一年哪個月
    print("合計", sum(totals.values()))
```

第四個，`main()` 裡 `p_report.add_argument(` 那三行，換成一行：

```python
    p_report.add_argument("--month", help="只算這個月，寫成 2026-11")
```

改完存檔（⌘S；Windows 是 Ctrl+S），再把課程寫好的測試複製進來，全部跑一次，要 `12 passed`：

```bash
cp ~/code/ledger/lessons/3-2/to_my_ledger/test_report.py tests/
uv run pytest
uv run ledger.py report --month 2026-11
```

E. 存起來，合回 main：

```bash
git add ledger.py tests/test_report.py
git commit -m "report 連年份一起比"
git switch main
git merge fix-year
```

F. 答 `sides.txt` 3 題（在作業本）。

**第②圈：跟 AI 學（兩邊撞在一起，看懂再合）。** 指令一樣在 **my-ledger** 打。

A. 回到占比：

```bash
git switch percent
uv run pytest
```

這裡看到 `11 passed`，年份也沒有修，是對的：percent 是修年份以前開的，看到的是那時候的樣子。把占比做完，迴圈那幾行改成：

```python
    whole = sum(totals.values())
    for category, total in totals.items():
        print(category, total, f"{total / whole:.0%}")
    print("合計", whole)
```

存檔，跑一次 `uv run ledger.py report --month 11`，每一類後面變成百分之幾。再存成存檔點，合回 main：

```bash
git add ledger.py
git commit -m "report 每一類加上占比"
git switch main
git merge percent
```

會看到 `CONFLICT`。這是正常的：兩邊都改了印合計那幾行，Git 不知道聽誰的，停下來問你。

B. 照熊按錯一次。打開 `ledger.py`，衝突的地方上面有一排按鈕，按 **Accept Current Change**、存檔，然後：

```bash
uv run pytest
git add ledger.py
git commit -m "合併 percent"
uv run ledger.py report --month 2026-11
```

測試怎麼說？印出來少了什麼？再打一次 `git merge percent`，看 Git 說什麼。

C. 退回合併以前。**`git reset --hard` 會把還沒存成存檔點的改動直接丟掉，救不回來**，所以先看三樣：

```bash
git status
git log --oneline
```

1. 在 main：`On branch main`（VS Code 左下角也寫 main）。
2. 沒有還沒存的：`nothing to commit, working tree clean`。
3. `git log` 最上面那一行，是你剛剛存錯的「合併 percent」。把前面的代號抄下來，反悔的時候用得到。

三樣都對，才打：

```bash
git reset --hard HEAD~1
git log --oneline
```

`HEAD~1` 是「沿著 main 退一步」。清單一次少了好幾行，是因為 percent 的那幾個存檔點，現在只在 percent 那一條上，沒有丟。

> **最上面不是「合併 percent」？先不要打 reset。**
> - `git status` 說 `unmerged paths` 或 `still merging`：你還沒存成存檔點。打 `git merge --abort` 就回到合併以前，不用退。這時候打 reset，退掉的會是「report 連年份一起比」那一個，後面全部對不上。
> - 最上面是「report 連年份一起比」，而且是乾淨的：你已經在合併以前了，直接做下一步。
> - 已經打了才發現退錯：打 `git reflog`，找到寫著 `commit: report 連年份一起比` 的那一行，用最前面的代號打 `git reset --hard 代號`。

D. 再合併一次，同樣的衝突又來了：

```bash
git merge percent
```

這次先看懂再動手。用自己的話講：上面那一塊想做什麼，下面那一塊想做什麼？講給家教（白海豹）聽，請他不要給程式，只問你漏了什麼：

```
我在合併 percent 這個分支，ledger.py 衝突了。（貼上衝突那幾行）
我的理解是，上面那一塊是 main 的，（你來寫）。下面那一塊是 percent 的，（你來寫）。
先不要給我改好的程式。我哪裡沒看到，問我就好。
```

E. 自己動手合：兩邊的功能都要在，三行記號（`<<<<<<<`、`=======`、`>>>>>>>`）都刪掉，存檔。跑 `uv run ledger.py report --month 2026-11`，年月和占比都要有。再跑 `uv run pytest`，會紅一個。先想清楚是程式錯了，還是測試舊了，再改。

F. 幫占比補一個測試，貼在 `tests/test_report.py` 最下面：

```python
def test_percent(tmp_path: Path) -> None:
    rows = ["2026-11-01,餐飲,75", "2026-11-02,交通,25"]
    assert report(tmp_path, rows) == ["餐飲 75 75%", "交通 25 25%", "合計 100"]
```

存檔，再跑一次 `uv run pytest`。`13 passed` 以後，把兩個檔都挑進去、存起來，合併就完成了（`git commit` 後面的 `-m` 和說明不要漏，漏了會跳進編輯器）：

```bash
git add ledger.py tests/test_report.py
git commit -m "合併 percent：年份和占比都留下"
git log --oneline --graph
```

G. 答 `rescue.txt` 4 題（在作業本）。第 2 到第 4 題的做法，在第 2 節最下面那張表。

> **解到一半不想合了**：打 `git merge --abort`，就回到合併以前。解到一半的會不見，兩邊存好的都還在。

**第③圈：交出去（同一個衝突，請 AI 解，自己驗收）。**

1. 從 `fix-year` 再開一條分支。它停在合併以前，再合併一次，同樣的衝突又來了：

   ```bash
   git switch -c ai-merge fix-year
   git merge percent
   ```

   從這裡到第 5 步，都待在 `ai-merge` 上。只要都存在這一條，main 的紀錄就不會變。
2. 在 my-ledger 的視窗打開 Copilot Chat，按 New Chat，貼上這一段（把兩邊要什麼、不要動什麼都講清楚）：

   ```
   現在在 ai-merge 分支，我把 percent 合併進來，ledger.py 衝突了，幫我解開。
   一邊要的是合計前面寫年月，另一邊要的是每一類後面寫占多少，兩邊都要留。
   這兩件事以外的都不要改。要改測試的話，告訴我改了哪一個、為什麼。
   不要換分支，也不要存成存檔點，我看過再存。
   ```

   **送出以前**：它看得到這個資料夾裡的檔、你在 VS Code 打開的檔，和它跑指令印出來的字。`entries.csv` 寫在 `.gitignore` 裡，它搜尋的時候找不到，可是你把那一頁打開著，它就可能看得到，先關掉。帳裡有不能給別人看的，就不要讓它跑 `uv run ledger.py report`。

   **它要打指令的時候**，有的會先停下來問你，有的不問就直接跑（影片那一次，`git status`、`git diff` 這種只看不改的沒有問，跑測試和跑程式才問）。停下來問的，看清楚是什麼再按：

   - 跑測試的：按 **Allow Once**（只同意這一次）。它說找不到 `pytest`，就跟它說「改打 `uv run pytest`」。這個專案的 pytest 是用 uv 裝的，它自己打 `python -m pytest` 會找不到，影片那一次就是這樣。
   - 會寫到 my-ledger 外面的，或一大段看不懂在做什麼的：先按 **Skip**。跳過也沒關係，第 4 步你會自己跑一次。
   - `git add` 只是把檔案挑進去；`git commit`、`git switch`、`git reset` 這一次都先按 **Skip**。

   **它改完以後**，`ledger.py` 會一段紅、一段綠，編輯器下面和對話框上面都有 **Keep** 和 **Undo**。看過它改的地方，沒問題就按 **Keep**。它改的早就存進檔案了，Keep 只是把「等你看」的標記收掉，不會幫你存成存檔點。沒按的話，測試照樣是跑改過的檔，只是刪掉的那三行記號還會用紅底留在畫面上，看起來像沒解開。按 Undo 會把它改的退回去。

   沒開 GitHub 帳號：課程交給 AI 的其中一次放在 `to_my_ledger/`，複製過來接著做（那一次只跟它講一句「幫我解開」）。程式和測試是它交回來的原樣，回覆刪了最後一段：

   ```bash
   cp ~/code/ledger/lessons/3-2/to_my_ledger/ai_ledger.py ledger.py
   cp ~/code/ledger/lessons/3-2/to_my_ledger/ai_test_report.py tests/test_report.py
   cat ~/code/ledger/lessons/3-2/to_my_ledger/ai_reply.txt
   ```
3. 先讀完它的回覆：兩邊都留了嗎？改了哪個測試？有沒有講它多做了什麼？
4. 再自己確認。先看兩邊的功能都在不在：

   ```bash
   uv run pytest
   uv run ledger.py report --month 2026-11
   ```

   再看它動了哪些檔、實際改了哪幾行：

   ```bash
   git status --short
   git diff main -- ledger.py
   git diff fix-year -- tests
   ```

   第二行拿它的 `ledger.py` 跟你自己合的比：前面有加號的，是它這一份才有的；什麼都沒印，就是一模一樣。第三行看它改了哪個測試、從什麼改成什麼。`git status` 裡還有別的檔的話，用 `git diff main -- 檔名` 也看一次。按空白鍵往下看，看完按 `q`。
5. 看到什麼，寫進 `ai_merge.md`。它沒有多改，就寫沒有，不用硬找。然後把它存在自己的分支，換回 main：

   ```bash
   git add ledger.py tests/test_report.py
   git commit -m "AI 合的那一份"
   git switch main
   ```

   main 還是你自己合的那一份。
6. 熊那次的 AI 多加了一段，他先不收，記了一行在 `todo.txt`。把這一行也存進你的 my-ledger，後面的課會用到（你的 AI 也多改了什麼，就在下面多寫一行）：

   ```bash
   cp ~/code/ledger/lessons/3-2/to_my_ledger/todo.txt .
   git add todo.txt
   git commit -m "記一件待辦：合計是零的占比"
   ```

## 2. 提示

- **分支**：同一個資料夾，兩份各自往下走的紀錄。換分支的時候，檔案會跟著換。VS Code 左下角寫著你現在在哪一條；按它也能換、也能開新的（Create new branch...）。
- **先存成存檔點，再換**：按 ⌘S 只是存檔，還沒存成存檔點。這時候開一條新的（`git switch -c`），改到一半的會跟著過去；走回另一條，兩邊的那個檔不一樣的話，Git 怕蓋掉你剛打的，就擋下來，不讓你換（兩邊一樣的檔，會跟著走過去）。
- **Current 和 Incoming**：用 `git merge` 的時候，Current 是你**現在站的**那條分支，Incoming 是**要合進來的**那一條。看內容再按，不要看名字猜。（用 rebase 的時候兩邊的意思會不一樣，見 補充.md。）
- **Accept Both Changes 不是「兩邊的功能都要」**：它只是把兩塊上下接在一起，常常要自己再改。
- **看不懂就先退出**：`git merge --abort` 回到合併以前。解到一半的會不見，兩邊存好的都還在。所以合併以前，先用 `git status` 確認是乾淨的。
- **解完看三件事**：兩邊的功能各跑一次；測試改了哪一行、為什麼可以改；有沒有多改別的。多改的不一定是壞事，先知道它改了什麼。

| 想做的事 | 指令 | 會不會丟東西 |
|---|---|---|
| 丟掉還沒存的改動（0-7 的 Discard Changes） | `git restore 檔名` | **會**，還沒存的就沒了 |
| 剛剛存錯了，還沒給別人：退回前一個存檔點 | `git reset --hard HEAD~1` | **會**，還沒存的直接沒了，那個存檔點也從清單上消失。先看三樣（第②圈 C），抄下代號，反悔時 `git reset --hard 代號` |
| 忘了開分支，存在 main 上了，還沒給別人：搬到新的分支 | `git branch 新名字`，再 `git reset --hard HEAD~1` | 存檔點不會丟，新分支留著它。reset 以前一樣先看三樣 |
| 已經給別人的，不要某一次的改動 | `git revert 代號` | 不會，多存一個，把那次改的反過來，紀錄都留著 |
| 合併到一半，先不合了 | `git merge --abort` | 解到一半的會不見，兩邊存好的都還在 |

合併的存檔點要用 revert 的話，做法不太一樣，見 [補充.md](補充.md)。

## 3. 開始前要打的指令

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 3-2
```

它會把這些檔複製到作業本的 `lessons/3-2/`：`look.py`、`wrong_merge.py`、`conftest.py`、`sides.txt`、`rescue.txt`、`ai_merge.md`，和 `to_my_ledger/`（要複製進 my-ledger 的：`test_report.py`、`ai_ledger.py`、`ai_test_report.py`、`ai_reply.txt`、`todo.txt`，每個檔是什麼寫在 `這裡有什麼.txt`）。

**還沒有 my-ledger 的人**（沒做 3-1，或做到一半想重來），在課程資料夾打這一行，會做一份跟 3-1 做完一樣的。已經有了它不會動，會告訴你怎麼先改名留著：

```bash
uv run lessons/3-2/setup/make_my_ledger.py
```

你的 `entries.csv` 要有兩筆 2025 年十一月的帳，才看得到這課的問題。沒有的話，在 my-ledger 打：

```bash
printf '2025-11-08,餐飲,390\n2025-11-22,居家,800\n' >> entries.csv
```

檢查的時候**回到課程資料夾**：

```bash
cd ~/code/plusform-course
uv run check.py 3-2
```

check 會跑 `look.py`。這支程式會讀作業本以外的資料夾，就是 my-ledger。它只看，不改裡面的檔，也不連網。

## 4. 成品示範

```
$ uv run ledger.py report --month 2026-11
餐飲 455 36%
交通 500 39%
娛樂 320 25%
2026-11 合計 1275
$ uv run pytest
13 passed
$ git log --oneline --graph
* ed19ecd 記一件待辦：合計是零的占比
*   9a6dffc 合併 percent：年份和占比都留下
|\
| * 1f7293b report 每一類加上占比
| * d732d69 占比做到一半
* | 27c6796 report 連年份一起比
|/
* 14c8c0e 補一個測試：還沒有帳的時候，記第一筆也要算得到
* 355c5e0 帳本搬成自己的專案，帳不放進來
```

（最前面的代號每個人都不一樣，兩條線合起來的樣子一樣就好。你的帳跟熊不一樣的話，數字也會不一樣。）

## 5. 怎麼測

`uv run check.py 3-2` 會先問你：「你覺得會過幾題？」填一個數字再按 Enter（只是記錄，跟實際結果對照用），它才開始檢查。每一圈都會跑一次 `look.py`，要等幾秒。

它看的是 **main 最新的存檔點**，不是你還沒存的檔。它把程式和測試抄到系統的暫存資料夾，用五筆小帳試：第一圈，`report --month 2026-11` 只算 2026 年的；第二圈，main 上看得到一次合併、年月和占比都印得出來，而且占比不見了、每一類都寫 100%，你的測試都會紅；第三圈，AI 合的那一份在 `ai-merge` 分支、改過的都存好了、`ai_merge.md` 寫好了。另外有 `sides.txt` 3 題、`rescue.txt` 4 題對答。

| 看到 | 原因 | 怎麼辦 |
|---|---|---|
| `error: Your local changes to the following files would be overwritten by checkout` | 還沒存就換分支，Git 擋下來了，檔案沒動 | 先 `git commit`（做到一半也可以存在自己的分支），再換 |
| `fatal: a branch named 'percent' already exists` | 這條分支開過了 | 換過去就好：`git switch percent`（不用 `-c`） |
| `Already up to date.` | 那條分支已經合併過了 | 真的合對了就不用再合；合錯了，照第②圈 C 退回合併以前，再合一次 |
| 合併時沒有衝突 | 兩邊改的地方不一樣（例如合計前面沒有加年月） | 看 `report` 是不是年月和占比都有；都有就不用管 |
| `IndentationError: unexpected indent` | 按了 Accept Both Changes，兩塊直接接在一起 | 按 ⌘Z 退回有記號的樣子，自己一行一行合；或 `git merge --abort` 重來 |
| 跑程式出現 `IndentationError`，指著 `<<<<<<<`；或 `SyntaxError`，指著 `=======` | 衝突的記號還沒刪乾淨 | 三行記號都刪掉、存檔 |
| `error: Committing is not possible because you have unmerged files.` | 解完還沒告訴 Git | 先 `git add ledger.py`，再 `git commit` |
| `report --month 11` 印出 `11 合計 0` | 年份修好以後，月份要連年份一起打，帳沒有不見 | 打 `uv run ledger.py report --month 2026-11` |
| 終端機跳出一個打不了字的畫面 | `git commit` 忘了加 `-m` 和說明，它打開了編輯器（vim） | 按 Esc，打 `:q!`，按 Enter，再補上 `-m "說明"` 打一次 |
| `git diff` 之後不能打字 | 內容太長，它一頁一頁給你看 | 按空白鍵往下，按 `q` 離開 |
| check 說 `找不到 ~/code/my-ledger` | 還沒有 my-ledger，或放在別的地方 | 照第 3 節做一份；放在別處的，先設環境變數 `MY_LEDGER` |
| `error: Failed to spawn: check.py` | 你不在課程資料夾裡 | 先打 `cd ~/code/plusform-course` |

## 6. 怎麼交

check 全對就算這課過了，它會記在你作業本的 `.check/` 裡，不用上傳。my-ledger 留著，下一課接著用；`percent`、`fix-year`、`ai-merge` 三條分支留著就好。想刪，等 check 過了再刪：`git branch -d percent fix-year`；`ai-merge` 沒有合進 main，要用大寫的 `git branch -D ai-merge`，刪了那一份就沒了。

技能樹上這課的葉子，要過兩課以後、改天答對回顧題才會長出來。下一課是 3-3〈第一次推上 GitHub〉。
