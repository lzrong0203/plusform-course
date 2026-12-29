# 3-1　Git 在做什麼：從存檔按鈕到指令

> 影片：https://youtu.be/0yvIhXM0_Ko｜網頁版：https://lzrong0203.github.io/plusform-course/3-1/

這課大約 60 分鐘。三圈比例 45／30／25。Windows 同學：指令在 Git Bash 照打，⌘ 換成 Ctrl（安裝見 0-W）。
要會的：存檔點（0-7）、noreply 信箱（2-1）、.gitignore（2-7）、帳本 v2（2-12）。

**開始前先打這幾行**（在課程資料夾打；作業檔會放進作業本的 `lessons/3-1/`，作業本就是你一直在用的帳本 `~/code/ledger`；沒有打的話，下面第一步會找不到 `make_bear.py`）：

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 3-1
git config --global core.quotepath false
```

最後一行只要打一次：讓 git 把中文檔名照樣印出來。放進來哪些檔，看下面第 3 節。

從 0-7 到現在，你按過很多次存檔點。這一課用指令把同一件事再做一次。按鈕也做得到，學指令是因為：指令會把哪一次、哪一行完整印在一個畫面上，可以整段貼給別人看；換一台電腦、換一個編輯器，或看別人寫的教學，都是同樣這幾個字。

| 你按過的（0-7） | 指令 | 它做什麼 |
|---|---|---|
| Graph 那一串圓點 | `git log --oneline` | 列出存檔點，新的在上面 |
| 點檔名，看紅綠 | `git diff` | 看改了哪幾行 |
| Initialize Repository | `git init` | 這個資料夾從現在開始有紀錄 |
| 左邊那排還沒存的檔 | `git status` | 哪些檔改了、哪些挑好了 |
| 跳出來的問題按 **Yes**（全部挑） | `git add 檔名`（自己挑） | 挑這個檔，等一下要存 |
| 寫一句說明，按 Commit | `git commit -m "說明"` | 把挑好的存成一個存檔點 |
| Discard Changes | `git restore 檔名` | 丟掉這個檔**還沒挑進去**的改動，丟了 git 找不回來 |

0-7 還沒挑檔案就按 Commit，會跳出一個問題，按 **Yes** 是「全部挑進去，接著直接存」，兩步一起做。這一課要自己挑，就分成兩步。

**你會用到三個資料夾**，每一步都先看終端機在哪一個：

| 資料夾 | 裡面是什麼 | 這一課拿它做什麼 |
|---|---|---|
| `~/code/ledger` | 你的作業本，就是前兩級一直在用的帳本 `ledger` | 寫作答檔。從這一課起，「帳本」說的是下面的 `my-ledger` |
| `~/code/bear-ledger` | 熊的紀錄（課程準備的） | 練習查 |
| `~/code/my-ledger` | 你的新專案 | 第三級一路要用的帳本 |

## 1. 題目

**第①圈 A：熊的紀錄（查出哪一次改的）。**

家人手上有兩份十一月月報：12 月 23 號那一份寫 2,465，25 號那一份寫 1,275，多了 1,190。哪一份對？熊記得自己改過，可是要拿得出根據。

1. 在作業本（`~/code/ledger`）的終端機打這一行。它會在作業本隔壁新增一個資料夾 `~/code/bear-ledger`，放課程準備的紀錄。它不動你的作業本，也不連網：

   ```bash
   uv run lessons/3-1/make_bear.py
   ```

2. 走進去，看紀錄：

   ```bash
   cd ~/code/bear-ledger
   git log
   git log --oneline
   ```

   第一個印得很長，最下面出現冒號時，按空白鍵往下看，**按 `q` 離開**。每一個存檔點前面那一串是它的**代號**，抄前 7 個字就夠用。
3. 月報是哪一次放進來的？那一次改了哪些檔？（兩個代號，**舊的寫前面**）

   ```bash
   git log --oneline -- 11月月報.csv
   git diff --stat d96f78b 7f2bbdf
   git diff d96f78b 7f2bbdf -- ledger.py
   ```

   最後一行如果什麼都沒印，就是那個檔一個字都沒有差。
   檔名打錯了也是什麼都不印，先對一次檔名。
4. 改過 `ledger.py` 的是哪幾次？挑前後兩次來比，找跟日期有關的那一行。第二行要自己填：把「舊的」「新的」換成你挑的兩個代號。

   ```bash
   git log --oneline -- ledger.py
   ```

   ```
   git diff 舊的 新的 -- ledger.py
   ```

5. 答 `find.txt` 4 題（在作業本的 `lessons/3-1/`）。第 3 題影片沒有講，要自己查。

**第①圈 B：開一個新的專案 `my-ledger`。**

第三級要讓別人也能用、也能改這本帳本。你的作業本不能直接給：練習檔、作答檔、你真的帳，都在舊的存檔點裡。所以把帳本程式**複製**一份出來，開一個乾淨的專案。

6. 建專案，把 2-12 做好的帳本複製進來：

   ```bash
   cd ~/code
   uv init --bare --python 3.13 my-ledger
   cd my-ledger
   uv add --dev pytest ruff
   cp ~/code/ledger/lessons/2-12/v2/ledger.py ~/code/ledger/lessons/2-12/v2/entries.csv .
   cp -r ~/code/ledger/lessons/2-12/v2/tests .
   ```

   2-12 還沒做完的：後面兩行的 `lessons/2-12/v2` 換成 `lessons/3-1/v2`（課程準備的 2-12 正確版）。
   `~/code/my-ledger` 已經有了：先改名留著，例如 `mv ~/code/my-ledger ~/code/my-ledger-old`，再從頭做。

   電腦裡有 Python 3.14 的，uv 可能會選 3.14，沒關係（`--python 3.13` 的意思是「3.13 以上」；課程用 3.14.4 跑過，11 個測試一樣全過）。

   > **你的帳怎麼辦？** `entries.csv` 也複製過來了，程式照樣讀得到，報表照樣算得出來。等一下 `.gitignore` 會擋住它。它**還沒有放進去過**，所以現在擋得住，不會進存檔點，之後放上網路的時候也就不在裡面（3-3 放之前會再檢查一次）。作業本裡原本那一份還在，沒有動。從這一課起，新的帳記在 `my-ledger` 這一份。
   > 代價是：帳不在存檔點裡，刪掉了 git 也救不回來。記得自己備份，例如每個月複製一份到雲端硬碟。

7. **先確認有這兩行。** 用 VS Code 打開 `my-ledger`（`code .`，左邊最上面的資料夾名字要變成 `my-ledger`，有的版本是大寫 `MY-LEDGER`），打開 `ledger.py`，按 ⌘F 搜尋 `if is_new:`。少了這兩行，還沒有帳本檔的時候，記的第一筆會不見。找不到的，照第 5 節「`add` 補這三行」先補好、存檔。這是熊上一課另外收的建議，你的程式裡沒有，也很正常。第二圈會用到，要補在第一個存檔點之前。
8. 開始記錄，看看有哪些檔：

   ```bash
   git init -b main
   git status
   ```

   （`-b main`：主線取名叫 main，下一課會用到。）
9. 在最上層新增 `.gitignore`，寫三行：

   ```
   *.csv
   .venv/
   __pycache__/
   ```

   影片裡熊先寫 `entries.csv` 和 `report-*.csv`，結果擋不住家人那份 `11月月報.csv`：`report-*.csv` 只認 report 開頭的名字。`*.csv` 是「結尾是 .csv 的都擋」，以後複製出來的備份也一起擋住。
   再打一次 `git status`，`entries.csv` 不見了，檔案還在。試一下程式讀不讀得到：

   ```bash
   uv run ledger.py report --month 12
   ```

   課程準備的帳會印出 `合計 680`（12 月；不寫 `--month` 是全部的帳，數字會不一樣）。
10. 挑檔案、看一眼裡面沒有帳，再存檔：

    ```bash
    git add .gitignore ledger.py pyproject.toml uv.lock tests
    git status
    git commit -m "帳本搬成自己的專案，帳不放進來"
    ```

**第②圈：補一個測試，試著弄壞它，再退回來。**

2-12 熊修好了一個 bug：沒有帳本檔的時候，記的第一筆會不見。可是那時候沒有寫測試。

1. 把作業本的 `lessons/3-1/first_add.txt` 全部複製，貼到 `my-ledger` 的 `tests/test_cli.py` 最下面。打 `uv run pytest`，11 個都過。
2. 這個測試真的抓得到嗎？打開 `ledger.py`，把 `add` 裡面 `if is_new:` 那兩行刪掉，存檔，再打 `uv run pytest`：`test_first_add` 紅了。
3. 退回來之前，**先看會丟掉什麼**：

   ```bash
   git status
   git diff ledger.py
   ```

   `ledger.py` 紅色的只有你剛剛刪的那兩行，才打（裡面有想留的，先複製一份出來，例如 `cp ledger.py ledger_想留的.py`）：

   ```bash
   git restore ledger.py
   ```

   它丟掉的是**這個檔還沒挑進去的改動**。`ledger.py` 刪掉那兩行以後，還沒打過 `git add`，所以會回到上一個存檔點的樣子；打過 `git add` 的檔，會回到挑進去的那一份。
   只寫檔名，不要寫成 `git restore .`（一個點是整個資料夾，剛寫好的測試也會一起不見）。再跑一次 `uv run pytest`，11 個都過。
4. 挑進去，然後**故意再改一行**：先打 `git add tests/test_cli.py`，再到 `test_first_add` 的第一行下面加一行註解：

   ```python
       # 真的發生過：畫面印「記好了」，合計卻是 0
   ```

   存檔，打 `git status`。同一個檔出現兩次。打 `git diff` 看還沒挑的，打 `git diff --staged` 看挑好的。
5. 先自己想：現在打 `git commit`，那行註解會一起進去嗎？想好了，把同一題拿去問家教（0-8 建的專案；沒有的用聊天版 AI，先貼 `家教協定.txt`）：

   ```
   我打了 git add，把測試檔挑進去。後來又在同一個檔補了一行註解，也存檔（⌘S）了。現在打 git commit，這行註解會一起進去嗎？先不要告訴我會不會，用問題提示我。
   ```

6. 再打一次 `git add tests/test_cli.py`，然後把兩種 diff 都打一次：

   ```bash
   git diff
   git diff --staged
   ```

   第一個什麼都沒印，因為全部挑進去了。第二個才是等一下要存的那一整段，第三圈就是拿它來對。**先不要 commit**，答 `stage.txt` 3 題。

**第③圈：請 AI 照差異寫存檔說明。**

1. 請 AI 寫。用 VS Code 打開 `my-ledger`，左邊原始碼控制的說明框裡，有一個**像星星的圖示**，按下去，Copilot 就會照你挑好的改動寫一句（要登入 Copilot）。會送出去的不只 `git diff --staged` 那一段（VS Code 1.149 的原始碼裡看得到，2026-12-27 查）：

   - 改動的那一段
   - 你挑進去、有改到的那幾個檔，**整份**（照資料夾裡現在的樣子，後來又改、還沒挑進去的那幾行也在裡面）
   - 這幾個檔在你電腦上的完整位置，裡面會有電腦的使用者名稱
   - 專案名和分支名
   - 最近幾次的存檔說明（你自己的，和這個專案的）

   所以**按之前先打開那幾個檔看一次，確定裡面沒有不能給別人看的，再按**（一個檔都沒挑就按，它可能會拿還沒挑的去寫，所以先挑好）。公司的程式，先問公司能不能用這個工具。也可以在 Copilot Chat 貼這一句：

   ```
   看 git diff --staged，幫我寫這一次的存檔說明。只要給我說明，不要幫我 commit。
   ```

   沒開 GitHub 帳號：看作業本的 `lessons/3-1/ai_note.txt`，第一部分是課程真的請 AI 對同一份改動寫的三次，挑一次來對。影片裡那份大的（多寫了「範例」的）和另外兩份，在第二部分。
2. **一句一句對**：每一句，都要指得出差異裡的哪一行（差異就是 `git diff --staged` 印出來的紅綠，影片裡說的「改動」）。指不出來的刪掉。差異裡沒有、可是以後的你會想知道的，自己補一句。這次只加了測試，它有沒有寫成「修好了」？
3. 用你最後決定的那一句存檔。說明裡如果有反引號（`` ` ``，AI 常拿來框檔名），先刪掉再貼：放在雙引號裡，終端機會把它當成特殊符號，框住的那幾個字可能會不見。

   ```bash
   git commit -m "補一個測試：還沒有帳的時候，記第一筆也要算得到"
   git log --oneline
   ```

4. 答 `notes.txt` 3 題，寫 `message.md`。

## 2. 提示

- **按 `q` 離開**：`git log`、`git diff` 印得比一個畫面長，會停在最下面的冒號，等你按空白鍵往下看。
- **`git diff 舊的 新的 -- 檔名`**：兩條短線後面是檔名，只看那一個檔。紅的是舊的那邊有、新的沒有。
- **你的代號跟影片不一樣是對的**：熊的紀錄每個人都一樣（課程準備的），`my-ledger` 是你自己存的，內容、名字、時間不同，代號就不同。
- **三個地方**：資料夾裡的檔（你正在改的）→ `git add` → 挑好的那一份（官方叫暫存區）→ `git commit` → 存檔點。`git restore 檔名` 是反過來：從挑好的那一份拿回來；沒有挑過，就跟上一個存檔點一樣。
- **`git status` 會告訴你下一步**：括號裡就寫著可以打什麼。
- **說明寫什麼**：改了什麼，和看差異看不出來的事（為什麼改、會影響誰）。一個存檔點只放一件事，一句話就寫得完。

## 3. 開始前要打的指令

就是最上面那四行：

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 3-1
git config --global core.quotepath false
```

沒打 `git config` 那一行的話，`11月月報.csv` 會印成一串 `\346` 開頭的數字。

`start 3-1` 會把這些檔放進作業本的 `lessons/3-1/`：`make_bear.py`、`bear_history.txt`（熊的紀錄）、`find.txt`、`stage.txt`、`notes.txt`、`message.md`、`first_add.txt`、`ai_note.txt`、`look.py`、`look_tests.py`、`v2/`（2-12 的正確版，沒做完的人用）。

**`look.py` 會讀作業本以外的資料夾**，就是 `~/code/my-ledger`。它只看，不改你的檔，也不連網（`look_tests.py` 會把最新存檔點的程式抄一份到系統的暫存資料夾去跑測試，跑完就刪掉，也不碰 `my-ledger`）。check 就是跑它們，你也可以自己先跑：在作業本的終端機打 `uv run lessons/3-1/look.py`，還缺什麼它會寫下一步。

## 4. 成品示範

```
$ cd ~/code/my-ledger
$ git log --oneline
05167d8 補一個測試：還沒有帳的時候，記第一筆也要算得到
65930de 帳本搬成自己的專案，帳不放進來
$ git status
On branch main
nothing to commit, working tree clean
```

```
$ cd ~/code/ledger
$ uv run lessons/3-1/look.py
只讀 ~/code/my-ledger 這個資料夾，不改裡面的檔，也不連網
[對] 資料夾：找到了
[對] git：有自己的紀錄
[對] 存檔點：有 2 個
[對] 擋住的檔：帳和月報都擋住了
[對] 帳沒進去：每一個存檔點裡都沒有帳
[對] 該存的檔：程式和測試都在
[對] 新的測試：test_first_add 存進去了
[對] 存好了：改過的都進存檔點了
```

## 5. 怎麼測

```bash
cd ~/code/plusform-course
uv run check.py 3-1
```

它會先問你：「你覺得會過幾題？」填一個數字再按 Enter，才開始檢查。一共 18 題：`find.txt` 4 題、`stage.txt` 3 題、`notes.txt` 3 題、`message.md`、`my-ledger` 的樣子 6 題（`look.py` 只讀那一個資料夾），還有把**最新的存檔點**拿到暫存資料夾跑一次測試。

全部通過以後，會跳出 2-11 的回顧題。只要 2-11 不是今天才過的，答對了，技能樹就長出一片葉子。

| 看到 | 原因 | 怎麼辦 |
|---|---|---|
| 畫面停在一個冒號，打字沒反應 | `git log`、`git diff` 在等你翻頁 | 按 `q` |
| 中文檔名變成 `"11\346\234\210…"` | git 預設不直接印中文檔名 | `git config --global core.quotepath false` |
| `fatal: not a git repository` | 不在 `bear-ledger` 或 `my-ledger` 裡 | 先 `cd` 進去；`my-ledger` 還沒打過 `git init -b main` |
| `warning: … LF will be replaced by CRLF`（Windows） | Windows 和 Mac 的換行不一樣，git 會幫你換 | 不是錯誤，繼續做 |
| `test_first_add` 紅了：`assert '合計 120' in '合計 0\n'` | 你的 `ledger.py` 還沒有 2-12 的那個修改 | 照下面補三行，補好**先存一個存檔點**（`git add ledger.py`、`git commit -m "第一筆不會不見"`）再弄壞它。沒先存，等一下 `git restore` 會把你補的也丟掉 |
| `nothing added to commit but untracked files present` | 還沒挑檔案就 commit | 先 `git add 檔名` |
| commit 以後跳進一個看不懂的畫面 | 少打了 `-m "說明"`，git 打開編輯器要你寫 | 在 vim 裡按 `Esc`，打 `:q!` 按 Enter 離開，再打一次 |
| look.py 說這個資料夾是別的使用者建的，git 不肯讀 | git 在提醒你：別人建的專案不要隨便信任 | 先確認 `my-ledger` 是不是你自己建的。是，才照它寫的打；不是，就換成自己從頭建一個 |
| look.py 說「帳沒進去：entries.csv 進過存檔點」 | 第一個存檔點之前沒寫好 `.gitignore` | 看下面「帳存進去了怎麼辦」 |

**找不到 `if is_new:` 的人，`add` 補這三行**（`is_new` 那一行，和 `if` 的兩行）：

```python
def add(amount: int, category: str) -> None:
    today = date.today().isoformat()
    is_new = not DATA.exists()
    with open(DATA, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:  # 還沒有帳本檔：先寫欄位名稱
            writer.writerow(["日期", "分類", "金額"])
        writer.writerow([today, category, amount])
```

**帳存進去了怎麼辦**：後來再寫 `.gitignore` 也來不及，舊的存檔點裡還有。這個專案才剛開始、還沒給別人，重來最乾淨。在 `my-ledger` 打 `mv .git ../my-ledger-old-git`（舊的紀錄搬出去留著，你的檔案都還在），寫好 `.gitignore`，再從 `git init -b main` 做起。確定不用了，再把 `~/code/my-ledger-old-git` 丟掉。

## 6. 怎麼交

check 全對就算這課過了，它會記在你作業本的 `.check/` 裡，不用上傳。`my-ledger` 也先留在你的電腦，3-3 才放上 GitHub。
`~/code/bear-ledger` 看完可以整個刪掉，之後想再看，打一次 `make_bear.py` 就有。

下一課是 3-2：改到一半，突然要先修別的，怎麼辦？
