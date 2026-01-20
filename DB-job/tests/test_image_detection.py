# tests/test_image_detection.py
import pytest
from unittest.mock import patch, MagicMock
from services.image_detection import detect_image_aigc

@patch('services.image_detection.init_ali_client')
def test_detect_image_aigc(mock_client):
    mock_response = MagicMock()
    mock_response.body.to_map.return_value = {
        "Data": {
            "Result": [{
                "Label": "aigc",
                "Confidence": 85.0
            }]
        }
    }
    mock_client_inst = MagicMock()
    mock_client_inst.image_moderation_with_options.return_value = mock_response
    mock_client.return_value = mock_client_inst

    class MockContent:
        data = "https://mocked.url/image.jpg"

    label, confidence = detect_image_aigc(MockContent())
    assert label == "aigc"
    assert confidence == 85.0