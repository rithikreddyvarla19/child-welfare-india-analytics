import pandas as pd
import pytest

from src.clean_validate_data import clean_data


def test_rejects_missing_schema_columns() -> None:
    with pytest.raises(ValueError, match="missing required columns"):
        clean_data(pd.DataFrame({"case_id": ["C-1"]}))


def test_handles_duplicate_invalid_date_and_non_finite_amount() -> None:
    base = {
        "district": "Hyderabad",
        "state": "telengana",
        "case_status": "open",
        "days_to_first_contact": 2,
        "outreach_attempts": 1,
    }
    frame = pd.DataFrame(
        [
            {
                "case_id": "C-1",
                "referral_date": "2026-01-01",
                "support_amount_inr": float("inf"),
                **base,
            },
            {
                "case_id": "C-1",
                "referral_date": "2026-01-02",
                "support_amount_inr": 10,
                **base,
            },
            {
                "case_id": "C-2",
                "referral_date": "invalid",
                "support_amount_inr": 10,
                **base,
            },
        ]
    )
    cleaned, _, summary = clean_data(frame)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["support_amount_inr"] == 0
    assert summary["duplicate_case_ids_removed"] == 1
    assert summary["invalid_dates_removed"] == 1
