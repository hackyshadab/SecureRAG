import json


def test_security_events_persist_and_sensitive_values_are_not_logged(logger, store, workspace_id, tmp_path):
    logger.log_event(
        workspace_id, "sensitive_data_detected", "high",
        {"categories": ["email", "password_assignment"], "count": 2, "raw_text": "password=supersecret"},
    )
    events = store.list_security_events(workspace_id)
    assert len(events) == 1
    assert events[0]["details"]["categories"] == ["email", "password_assignment"]
    event_file = (tmp_path / "logs" / "security_events.jsonl").read_text(encoding="utf-8")
    assert "supersecret" not in event_file
    assert "raw_text" not in event_file
    assert workspace_id not in event_file
    assert json.loads(event_file.splitlines()[0])["severity"] == "high"
    assert "workspace_ref" in json.loads(event_file.splitlines()[0])


def test_dashboard_stats_are_actual_database_counts(store, workspace_id):
    assert store.dashboard_stats(workspace_id) == {"documents": 0, "processed": 0, "chunks": 0, "security_events": 0}
