# 2-7　金鑰與環境變數：.env、.gitignore、python-dotenv

> 影片（分三支）：第一支 https://youtu.be/97m2zVw7S44｜第二支 https://youtu.be/3AKFR7w9kc8｜第三支 https://youtu.be/b72_E7OyvEE｜網頁版：https://lzrong0203.github.io/plusform-course/2-7/

這課大約 50 分鐘。三圈比例 45／30／25。Windows 同學：指令在 Git Bash 照打（把 `RATE_KEY=…` 寫在指令前面的寫法也一樣），⌘ 換成 Ctrl（安裝見 0-W）。
要會的：httpx、狀態碼、`r.raise_for_status()`、假回應 MockTransport（2-6）、pytest 的 monkeypatch、pytest.raises、tmp_path（2-3）、uv add（2-2）、存檔點（0-7）、2-1 的交辦與核准（先存檔、指令看懂才按同意）。

有些 API 要 **金鑰**（API key：服務發給你的一串字，程式帶著它去問，服務才知道是誰在用）才肯回答。金鑰就像密碼：寫進程式、存進存檔點、貼給別人，就等於交出去了。
這一課用課程準備的 **練習匯率站**（`rate_server.py`）：只開在你自己的電腦上（127.0.0.1:8207），匯率是假的，金鑰也是假的（`pypy-fake-key-0207`，只在這個練習站有用）。
**測試和 check 都不打真網路、不開練習站、不讀你的 .env**（金鑰掃描只拿 .env 的值來比對，不會印出來）。

## 1. 題目

**第①圈：自己來（環境變數、401、.env、.gitignore）。**

A. 開練習站。在 VS Code 下面的終端機右上角按 **+**，開第二個終端機（一樣在帳本資料夾），打：

```bash
uv run lessons/2-7/rate_server.py
```

它會印出練習站的網址和**練習站發給你的金鑰**。開著不要關，回到第一個終端機做下面的事（要關掉練習站：回到第二個終端機按 Ctrl+C）。

B. 還沒設金鑰，先跑一次 `uv run lessons/2-7/fx.py`。`key = os.getenv("RATE_KEY")` 那一行要讀**環境變數** RATE_KEY，還沒設，拿到的是 None；練習站回 **401 Unauthorized**：沒帶有效的金鑰（錯誤訊息最後一行，httpx 還附了 MDN 的說明網址）。

C. 環境變數：程式外面設好、程式執行時讀得到的「名字＝值」。在指令前面寫 `名字=值`，就只對這一次的指令設好：

```bash
RATE_KEY=pypy-fake-key-0207 uv run lessons/2-7/fx.py
```

印出「1 美元 = 31.5 台幣」。可是每次都要打一遍，而且打過的指令會留在終端機的紀錄裡。

D. 把金鑰放進 **.env**，用 **python-dotenv** 讀（新增 .env、還有下面的 .gitignore 之前，先在左邊檔案總管點一下 `pyproject.toml`，再按新增檔案，才會建在帳本最上層）：

1. 在帳本資料夾打 `uv add python-dotenv`。
2. 在帳本**最上層**（跟 pyproject.toml 同一層）新增一個檔，檔名 `.env`，寫一行（等號兩邊不要空格、不用引號）：

   ```
   RATE_KEY=pypy-fake-key-0207
   ```

3. 打開 fx.py：`import httpx` 下面加一行 `from dotenv import load_dotenv`；「換你寫」那一行換成 `load_dotenv()`。再跑 `uv run lessons/2-7/fx.py`，不用在前面打金鑰也印得出匯率。
   `load_dotenv()` 會從程式所在的資料夾往上找 .env，把裡面的「名字＝值」放進環境變數（python-dotenv 官方：Look for a `.env` file in the same directory as the Python script (or higher up the directory tree)）。

E. **.gitignore**。打開左邊的原始碼控制：還沒存的檔裡面，有 `.env`（點開看得到金鑰），還有練習站寫的 `lessons/2-7/rate_server.log`。按下存檔點，它們就跟著存進去了。
在帳本最上層新增 `.gitignore`，寫兩行：

```
.env
*.log
```

星號代表任何字，`*.log` 就是所有 .log 結尾的檔（git 官方文件：An asterisk "`*`" matches anything except a slash）。存檔以後，原始碼控制裡的 .env 和 .log 都不見了，檔案本身還在。.gitignore 自己要存進存檔點。再答 `keys.txt` 3 題。

如果原始碼控制裡還看得到 `lessons/2-7/__pycache__/`：那是 Python 跑過程式自動產生的暫存資料夾（影片的錄影環境關掉了它，所以畫面上沒有）。它跟 .log 一樣不用存，可以在 .gitignore 再加一行 `__pycache__/`。

**第②圈：跟 AI 學（`quick.py`、`leak.txt`、`tutor.md`）。** `quick.py` 是熊之前為了省事寫的小程式，查日圓，金鑰直接寫在程式裡，照樣跑得動。
影片裡熊之前就把 quick.py 存進過存檔點（「2-7 起點」）。你的帳本如果還沒存過：改 quick.py 之前，先到原始碼控制按一個存檔點，說明寫「2-7 起點」（存進去的是練習站的假金鑰，沒關係；.env 已經被 .gitignore 擋住，不會進去），等一下才看得到舊的存檔點裡那一行。
問家教「金鑰寫在程式裡，有什麼不好？反正帳本只有我在用」（**不要把金鑰貼給家教**，那一行換成「（金鑰）」）。家教不會直接給答案，會反問你：金鑰寫在程式裡，會被誰看到？
想一想：存檔點、之後放上 GitHub（3-3）、貼給 AI 或朋友看程式、分享螢幕……而且刪掉那一行再存一次，**舊的存檔點裡還找得到**（在 VS Code 的時間軸或原始碼控制圖，點開舊的存檔點看看）。所以真的金鑰一旦進了存檔點，就當它外流了：到服務那邊作廢、換一把新的。
把 quick.py 照 fx.py 改成從 .env 讀（`KEY = "…"` 那一行刪掉），答 `leak.txt` 3 題，寫 `tutor.md`。

**第③圈：先寫驗收，再交給 AI。**

1. 打開 `tests/test_key.py`：`fake_client` 是假的練習站（金鑰對了才回答 31.5）；`test_rate_and_log` 前半已經寫好。補上兩段：

```python
    assert FAKE not in text   # log 裡不能有金鑰
```

```python
    with pytest.raises(RuntimeError, match="RATE_KEY"):   # 沒設金鑰：要清楚報錯，說出 RATE_KEY
        get_key()
```

（第一段接在 `test_rate_and_log` 最後；第二段寫在 `test_missing_key` 裡。`match` 是錯誤訊息裡要找得到的字。）跑 `uv run pytest lessons/2-7`：還沒有 daily.py，先紅（ModuleNotFoundError）。

2. 到原始碼控制面板按存檔點，說明寫「交辦前」。

3. 在 Copilot Chat 按 New Chat，下面那一格維持 **Copilot**、模式與權限維持預設（Interactive、Manual permissions；標著 Recommended 的那個先不要選），貼上這四欄（沒開 GitHub 帳號：用聊天版 AI 寫好再貼上，或打 `cp lessons/2-7/ai_daily.py lessons/2-7/daily.py`）：

```
目標：寫 lessons/2-7/daily.py 的 get_key() 和 daily_rate(client, log_file)，daily_rate 交回 1 美元換多少台幣。
背景：匯率用 keyrate.py 的 fetch_rate(client, base, key) 查；金鑰在帳本最上層的 .env（RATE_KEY），用 python-dotenv 的 load_dotenv() 讀。
限制：get_key() 從環境變數 RATE_KEY 讀，沒設或是空的就 raise RuntimeError，訊息寫出 RATE_KEY 和要去 .env 設；daily_rate 每查一次在 log_file 記一行（時間、幣別、匯率），不能寫金鑰；不要打開 .env、不能改 tests/、不能裝套件；它要執行的指令先給我看。
怎樣算做完：uv run pytest lessons/2-7 全部通過，附上輸出。
```

4. 它要執行的指令看懂才按同意（**Allow Once** 只同意這一次；旁邊的下拉選單先不要用）。
5. 驗收兩件事：`uv run pytest lessons/2-7` 全部通過，`uv run lessons/2-7/key_scan.py` 三行都是 ✓。
   接下來大家驗收同一份：用過 Copilot 的也一樣，在帳本資料夾打 `cp lessons/2-7/ai_daily.py lessons/2-7/daily.py`（Windows 在 Git Bash 照打同一行），把課程放的 AI 範例複製成 daily.py。
   課程凍結的 AI 版本（`ai_daily.py`）有讀環境變數、沒設也會清楚報錯，自己跑也印得出匯率；可是 log 那一行把金鑰整把寫進 `fx.log`：`test_rate_and_log` 紅、金鑰掃描抓到「log 裡有金鑰」。把那一行的金鑰拿掉，再把寫過金鑰的 `fx.log` 刪掉（還好 `*.log` 在 .gitignore 裡，沒進存檔點），跑到全過。
6. 寫 `decision.md`，收了再按一個存檔點（.gitignore 也一起存；.env 不會進去）。

## 2. 提示

- **金鑰只放 .env：** 程式裡只寫 `RATE_KEY` 這個名字，用 `os.getenv("RATE_KEY")` 讀；.env 在帳本最上層，寫進 .gitignore。
- **環境變數：** 程式外面設好的「名字＝值」。`RATE_KEY=… uv run …` 只對這一次的指令有效；`os.getenv` 沒有這個名字就交回 None（Python 官方文件：Return the value of the environment variable key as a string if it exists, or default if it doesn't）。
- **load_dotenv()：** 從程式所在的資料夾往上找 .env，讀進環境變數；本來就設好的環境變數，它預設不蓋掉（官方：Not override existing environment variables）。
- **uv 也讀得到 .env：** `uv run --env-file .env lessons/2-7/fx.py`（uv 官方文件：`--env-file` Load environment variables from a .env file）。可是 check 跑你的程式時不會加這個，所以 fx.py、quick.py 要自己 `load_dotenv()`。
- **401：** 沒帶有效的金鑰（MDN：lacks valid authentication credentials）。404 找不到、429 查太多次是 2-6 的。
- **.gitignore：** 一行一個；`*.log` 的星號代表任何字。只管「還沒存過的檔」：已經存進存檔點的檔，寫進 .gitignore 也照樣追蹤（git 官方文件：Files already tracked by Git are not affected），要先 `git rm --cached .env`（只是不再追蹤，檔案還在）再按存檔點。
- **log 不寫金鑰：** log 常會被分享、貼給別人看；記時間、做了什麼、結果就夠查問題了。
- **金鑰外流了：** 刪掉那一行收不回來（舊的存檔點、別人手上的那一份都還在），要到服務那邊作廢、換一把新的。
- **第 2 級交辦給 agent 的三條規矩：** 它不能改 `tests/`、不能用 pip 裝套件、沒附測試的輸出不算做完。這一課再加一條：不要打開 .env。

## 3. 開始前要打的指令

```bash
cd ~/code/plusform-course
git pull
uv run check.py start 2-7
```

它會把起點檔複製到你的帳本 `lessons/2-7/`：`rate_server.py`、`keyrate.py`、`fx.py`、`quick.py`、`conftest.py`、`tests/test_key.py`、`ai_daily.py`、`key_scan.py`、`keys.txt`、`leak.txt`、`tutor.md`、`decision.md`。
`.env` 和 `.gitignore` 不會複製：它們放在帳本最上層，照第①圈自己建。

用 VS Code 打開帳本，在下面的終端機（帳本資料夾）打第 1 節的指令，例如：

```bash
uv run lessons/2-7/rate_server.py      # 第二個終端機，開著不要關
uv add python-dotenv
uv run lessons/2-7/fx.py
uv run pytest lessons/2-7
uv run lessons/2-7/key_scan.py
```

檢查的時候**回到課程資料夾**：

```bash
cd ~/code/plusform-course
uv run check.py 2-7
```

## 4. 成品示範

```
$ uv run lessons/2-7/fx.py
1 美元 = 31.5 台幣
$ uv run lessons/2-7/key_scan.py
金鑰掃描：照 .env 的 RATE_KEY 找（只讀，不改檔案、不印金鑰）
✓ 程式碼裡沒有金鑰（看了 ○ 個 .py）
✓ .env 沒進版本控制（.gitignore 擋住了）
✓ log 裡沒有金鑰（看了 ○ 個 .log）
$ uv run pytest lessons/2-7
2 passed
```

（練習站的匯率是假的，每次都一樣；「看了幾個檔」每個人不同。）

## 5. 怎麼測

`uv run check.py 2-7` 會先問你：「你覺得會過幾題？」填一個數字再按 Enter（只是記錄，跟實際結果對照用），它才開始檢查。**check 不打真網路、不開練習站**：fx.py、quick.py、daily.py 都在系統的暫存資料夾裡，用 check 自己的假金鑰、假回應跑；.gitignore 用真的 git 問（只看帳本的 .gitignore，不算你電腦自己的全域設定）。

第一圈：python-dotenv 裝好了、fx.py（自己讀 .env、程式裡沒有寫死金鑰）、.gitignore（擋住 .env 和所有 .log，其他檔照樣存）、keys.txt 3 題；第二圈：quick.py（改成從 .env 讀）、leak.txt 3 題、tutor.md；第三圈：你的 test_key.py 在正確版上全過、抓得到四個壞版本（log 寫了金鑰、沒設不報錯、報錯沒說 RATE_KEY、沒設就偷用寫死的金鑰）；你的 daily.py 遇到另一組情況（沒設、空的、另一把金鑰）也對；金鑰掃描三件事；交辦前先存檔、改好的檔和 .gitignore 都存了；decision.md。

沒過的，它只先告訴你第一個沒過的，修好再跑一次（想一次看全部，最後加 `--all`）。

### 常見錯誤

| 你看到 | 意思 | 怎麼辦 |
|---|---|---|
| `httpx.ConnectError: … Connection refused` | 練習站沒開 | 第二個終端機打 `uv run lessons/2-7/rate_server.py`，開著不要關 |
| `httpx.HTTPStatusError: Client error '401 Unauthorized'` | 沒帶金鑰，或金鑰不對 | 帳本最上層的 .env 寫 `RATE_KEY=練習站的金鑰`；程式要 `load_dotenv()` |
| `ModuleNotFoundError: No module named 'dotenv'` | 帳本還沒裝 python-dotenv | 在帳本資料夾打 `uv add python-dotenv`（套件名字是 python-dotenv，import 的名字是 dotenv） |
| `8207 這個埠已經有人在用` | 練習站已經開著了 | 看看另一個終端機；要重開就先在那裡按 Ctrl+C |
| `RuntimeError: 找不到環境變數 RATE_KEY…` | daily.py 照規定清楚報錯了 | 帳本最上層建 .env；跑測試時這是對的（測試會自己設假金鑰） |
| 原始碼控制裡還看得到 `.env` | .gitignore 沒擋住，或 .env 已經存進存檔點 | .gitignore 放帳本最上層、寫 `.env`；已經存過的打 `git rm --cached .env` 再按存檔點 |
| `RuntimeError: 測試打了真網路` | 測試沒有用假的 client | 交 `fake_client()` 進去，不要在函式裡自己開 httpx.Client |
| `error: Failed to spawn: check.py` | 你不在課程資料夾裡 | 先打 `cd ~/code/plusform-course` |

## 6. 怎麼交

check 全對就算這課過了，它會記在你帳本的 `.check/` 裡，不用上傳。在 VS Code 按一個存檔點（說明寫「2-7 完成」）。練習站可以關了（第二個終端機按 Ctrl+C）。

技能樹上這課的葉子，要過兩課以後、改天答對回顧題才會長出來。下一課是 2-8〈需求單：目標、背景、限制、怎樣算做完〉。
