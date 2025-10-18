from internet import timeframe_payload_to_df

def test_timeframe_payload_to_df_shapes_and_values():
    payload = {
        "success": True,
        "timeframe": True,
        "source": "USD",
        "quotes": {
            "2025-10-08": {"USDGHS": 12.46032},
            "2025-10-09": {"USDGHS": 12.450455},
            "2025-10-10": {"USDGHS": 12.209901},
        },
    }
    df = timeframe_payload_to_df(payload, source="USD", quote="GHS")

    assert list(df.columns) == ["date", "rate"]
    assert len(df) == 3

    # Sorted by date ascending
    assert str(df.iloc[0]["date"].date()) == "2025-10-08"
    assert abs(df.iloc[1]["rate"] - 12.450455) < 1e-12
    assert abs(df.iloc[2]["rate"] - 12.209901) < 1e-12
