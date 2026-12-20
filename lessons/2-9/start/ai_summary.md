> 範例示意：課程請 AI 摘要 Python 3.13 官方文件 argparse 的 choices 那一節，這是其中一次交回來的原樣（預設設定，2026-12-19）。
> 問的那一句：幫我摘要這一節 Python 官方文件：https://docs.python.org/3.13/library/argparse.html#choices
> 下面每一句，對回文件 choices 那一節：文件有寫的、文件沒寫的，分開。

## `argparse` 的 `choices` 用法

`choices` 用來**限制命令列參數可接受的值**。當使用者輸入不在指定範圍內的值時，`argparse` 會自動顯示錯誤訊息，並列出合法選項。

### 基本範例

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('move', choices=['rock', 'paper', 'scissors'])
args = parser.parse_args()
```

| 輸入 | 結果 |
|---|---|
| `python game.py rock` | ✅ `Namespace(move='rock')` |
| `python game.py fire` | ❌ `invalid choice: 'fire'` |

### 官方文件的四個重點

1. **支援多種序列（Sequence）**  
   可以使用 `list`、`tuple`、`range` 或自訂序列。

2. **先轉換型別，再檢查選項**  
   `choices` 的元素型別應與 `type` 轉換後的型別一致。

   ```python
   # 正確
   parser.add_argument('--level', type=int, choices=[1, 2, 3])

   # 錯誤：整數與字串無法匹配
   parser.add_argument('--level', type=int, choices=['1', '2', '3'])
   ```

3. **不建議直接使用 `enum.Enum`**  
   因為難以控制它在使用說明、幫助及錯誤訊息中的顯示方式。

4. **可透過 `metavar` 自訂顯示名稱**  
   預設會列出所有選項，若選項太多，可簡化顯示。

   ```python
   parser.add_argument('--level', type=int,
                       choices=range(1, 101), metavar='LEVEL')
   ```

   使用說明會顯示 `--level LEVEL`，但仍會驗證輸入是否介於 1 到 100。

**一句話記住：`type` 負責型別轉換，`choices` 負責合法值驗證，`metavar` 負責顯示名稱。**

[Python 3.13 官方文件－argparse.choices](https://docs.python.org/3.13/library/argparse.html#choices)
