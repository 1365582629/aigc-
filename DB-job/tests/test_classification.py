# tests/test_classification.py
import pytest
from unittest.mock import patch
from services.classification import classify_text

@patch('services.classification.text_classifier')
def test_classify_text(mock_classifier):
    mock_classifier.return_value = [{"label": "ChatGPT", "score": 0.95}]
    label, score = classify_text("Some text")
    assert label == "ChatGPT"
    assert score == 95.0