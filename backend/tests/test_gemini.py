from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from backend import gemini_service


@patch("backend.gemini_service.genai.GenerativeModel")
def test_generate_itinerary_returns_valid_json(mock_model_cls):
    mock_model = mock_model_cls.return_value
    mock_model.generate_content.return_value = SimpleNamespace(
        text='{"destination":"Paris","days":[{"day":1,"theme":"Culture","activities":[]}]}'
    )

    with patch.object(gemini_service, "GEMINI_API_KEY", "test-key"):
        result = gemini_service.generate_itinerary("Paris", 1, "Museums")

    assert result["destination"] == "Paris"
    assert len(result["days"]) == 1
    assert mock_model.generate_content.call_count == 1


@patch("backend.gemini_service.genai.GenerativeModel")
def test_generate_itinerary_retries_once_on_malformed_json(mock_model_cls):
    mock_model = mock_model_cls.return_value
    mock_model.generate_content.side_effect = [
        SimpleNamespace(text="Not valid JSON"),
        SimpleNamespace(text='{"destination":"Rome","days":[{"day":1,"theme":"Food","activities":[]}]}'),
    ]

    with patch.object(gemini_service, "GEMINI_API_KEY", "test-key"):
        result = gemini_service.generate_itinerary("Rome", 1, "Food")

    assert result["destination"] == "Rome"
    assert mock_model.generate_content.call_count == 2


@patch("backend.gemini_service.genai.GenerativeModel")
def test_generate_itinerary_raises_after_retry_failure(mock_model_cls):
    mock_model = mock_model_cls.return_value
    mock_model.generate_content.side_effect = [
        SimpleNamespace(text="Still bad"),
        SimpleNamespace(text="Also bad"),
    ]

    with patch.object(gemini_service, "GEMINI_API_KEY", "test-key"):
        with pytest.raises(HTTPException) as error:
            gemini_service.generate_itinerary("Berlin", 2, "History")

    assert error.value.status_code == 500
    assert "malformed JSON" in error.value.detail
    assert mock_model.generate_content.call_count == 2
