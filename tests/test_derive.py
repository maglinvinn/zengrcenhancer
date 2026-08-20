from datetime import datetime, timedelta, timezone

from zengrc_toolkit.derive import derive_fields


def test_flags_old_record_as_stale():
    old_date = (datetime.now(timezone.utc) - timedelta(days=120)).isoformat()
    record = {"id": 1, "updated_at": old_date}

    result = derive_fields(record)

    assert result["derived__is_stale"] is True
    assert result["derived__age_days"] >= 90


def test_does_not_flag_recent_record_as_stale():
    recent_date = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()
    record = {"id": 2, "updated_at": recent_date}

    result = derive_fields(record)

    assert result["derived__is_stale"] is False


def test_missing_updated_at_returns_no_staleness_fields():
    record = {"id": 3}
    result = derive_fields(record)
    assert "derived__is_stale" not in result
