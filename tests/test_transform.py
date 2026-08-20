from zengrc_toolkit.transform import normalize_record, normalize_records


def test_flattens_dict_custom_attributes():
    record = {
        "id": 1,
        "title": "Sample Risk",
        "custom_attributes": {"business_unit": "Distribution", "reviewed": True},
    }

    result = normalize_record(record)

    assert result["id"] == 1
    assert result["title"] == "Sample Risk"
    assert result["custom__business_unit"] == "Distribution"
    assert result["custom__reviewed"] is True
    assert "custom_attributes" not in result


def test_flattens_list_style_custom_attributes():
    record = {
        "id": 2,
        "custom_attributes": [{"name": "priority", "value": "High"}],
    }

    result = normalize_record(record)

    assert result["custom__priority"] == "High"


def test_record_with_no_custom_attributes_passes_through():
    record = {"id": 3, "title": "No custom fields"}
    result = normalize_record(record)
    assert result == {"id": 3, "title": "No custom fields"}


def test_normalize_records_handles_a_list():
    records = [{"id": 1}, {"id": 2, "custom_attributes": {"a": 1}}]
    result = normalize_records(records)
    assert len(result) == 2
    assert result[1]["custom__a"] == 1
