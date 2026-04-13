import pytest
from src.utils import strip_fences


def test_strips_json_fence():
    assert strip_fences("```json\n[{\"a\": 1}]\n```") == '[{"a": 1}]'


def test_strips_plain_fence():
    assert strip_fences("```\n[{\"a\": 1}]\n```") == '[{"a": 1}]'


def test_passthrough_when_no_fences():
    raw = '[{"a": 1}]'
    assert strip_fences(raw) == raw


def test_strips_surrounding_whitespace():
    assert strip_fences("  ```json\n[]\n```  ") == "[]"


def test_empty_string():
    assert strip_fences("") == ""
