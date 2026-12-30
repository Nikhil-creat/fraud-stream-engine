from app.engine import score
def test_takeover_and_duplicate():
    tx = dict(id="1", account="A", amount=5000, device="d", new_device=True, lat=17.6, lon=79.7, ts=1.0)
    assert "NEW_DEVICE_HIGH_VALUE" in score(tx)["rules"]
    assert score(tx) is None
