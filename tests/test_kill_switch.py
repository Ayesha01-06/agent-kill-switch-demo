import json, sys, threading, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import agent

TICKETS = json.load(open(pathlib.Path(__file__).resolve().parents[1] / "tickets.json"))

def flag(tmp_path, mode):
    p = tmp_path / "flags.json"
    p.write_text(json.dumps({"agent_mode": mode}))
    return p

def test_off_means_zero_actions(tmp_path, monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    executed, _ = agent.run(TICKETS, 0, flag(tmp_path, "off"))
    assert executed == []

def test_shadow_never_acts(tmp_path, monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    executed, log = agent.run(TICKETS, 0, flag(tmp_path, "shadow"))
    assert executed == [] and len(log) == len(TICKETS)

def test_missing_flag_fails_closed(tmp_path, monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    executed, _ = agent.run(TICKETS, 0, tmp_path / "does_not_exist.json")
    assert executed == []

def test_unknown_mode_fails_closed(tmp_path, monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    executed, _ = agent.run(TICKETS, 0, flag(tmp_path, "yolo"))
    assert executed == []

def test_kill_switch_stops_a_running_agent(tmp_path, monkeypatch):
    monkeypatch.delenv("AGENT_MODE", raising=False)
    p = flag(tmp_path, "auto")
    threading.Timer(0.25, lambda: p.write_text(json.dumps({"agent_mode": "off"}))).start()
    executed, _ = agent.run(TICKETS, 0.1, p)
    assert len(executed) < 5, "agent kept acting after the kill switch was flipped"
