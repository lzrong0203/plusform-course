# 範例示意：課程真的請 AI 寫的「迴圈版」，交回來的原樣（codex exec 預設設定，2026-12-22；跟 ai_oneline.py 同一次）。
def biggest(rows, month):
    result = {}
    for row in rows:
        if int(row["日期"][5:7]) != month:
            continue

        category = row["分類"]
        if category not in result or int(row["金額"]) >= int(result[category]["金額"]):
            result[category] = row

    return result
