# 2-7 第③圈：金鑰的驗收（先寫好，再把 daily.py 交給 AI 寫；全部用假回應、假金鑰）
import httpx
import pytest

from daily import daily_rate, get_key

FAKE = "test-key-123"   # 測試用的假金鑰（不是 .env 裡那一把）


def fake_client():
    """假的練習匯率站：金鑰對了才回答 1 美元 = 31.5 台幣，不對就回 401。"""
    def handler(request):
        if request.headers.get("Authorization") != f"Bearer {FAKE}":
            return httpx.Response(401)
        return httpx.Response(200, json=[{"date": "2026-12-05", "base": "USD", "quote": "TWD", "rate": 31.5}])
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_rate_and_log(monkeypatch, tmp_path):
    monkeypatch.setenv("RATE_KEY", FAKE)
    log = tmp_path / "fx.log"
    assert daily_rate(fake_client(), log) == 31.5
    text = log.read_text(encoding="utf-8")
    assert "31.5" in text   # log 有記匯率
    assert FAKE not in text   # log 裡不能有金鑰


def test_missing_key(monkeypatch):
    monkeypatch.delenv("RATE_KEY", raising=False)
    with pytest.raises(RuntimeError, match="RATE_KEY"):   # 沒設金鑰：要清楚報錯，說出 RATE_KEY
        get_key()
