# 範例示意：課程真的請 AI 寫的「一行版」，交回來的原樣（codex exec 預設設定，2026-12-22；要它給一行版和迴圈版）。
def biggest(rows, month): return {row["分類"]: row for row in sorted((r for r in rows if int(r["日期"][5:7]) == month), key=lambda r: int(r["金額"]))}
