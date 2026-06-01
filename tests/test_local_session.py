import json

from codex_status_orb.detectors.local_session import LocalSessionProvider


def test_structural_event_ignores_content():
    event = {
        "type": "response_item",
        "payload": {
            "type": "function_call",
            "status": "in_progress",
            "content": "private text",
        },
    }
    structural = LocalSessionProvider._structural_event(event)
    assert structural["payload_type"] == "function_call"
    assert structural["status"] == "in_progress"
    assert "private text" not in json.dumps(structural)
