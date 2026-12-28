from pathlib import Path

from app.search_service import SearchService


DATA = Path(__file__).resolve().parents[2] / "data" / "tickets.json"


def test_timezone_query_returns_t1104_in_top_three():
    service = SearchService(DATA)
    result = service.search(
        "Recent transactions missing after nightly sync",
        "The latest transactions are missing because source exports use local time while the sync window uses UTC.",
        k=3,
    )
    ids = [match["ticket_id"] for match in result["matches"]]
    assert result["status"] == "MATCHES"
    assert "T-1104" in ids


def test_snowflake_query_is_no_match():
    service = SearchService(DATA)
    result = service.search(
        "Snowflake warehouse sync fails with auth error",
        "Connector throws invalid JWT authentication errors when pulling daily retail tables from Snowflake.",
        k=3,
    )
    assert result["status"] == "NO_STRONG_MATCH"
    assert result["matches"] == []
    assert result["guidance"]
