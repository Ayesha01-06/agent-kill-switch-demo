"""Flip the agent's mode. Usage: python killswitch.py off | shadow | auto"""
import json, sys

MODES = {"off", "shadow", "auto"}
mode = sys.argv[1] if len(sys.argv) > 1 else "off"
if mode not in MODES:
    sys.exit(f"mode must be one of {sorted(MODES)}")
with open("flags.json", "w") as f:
    json.dump({"agent_mode": mode}, f)
icon = {"off": "🛑 KILL SWITCH ON", "shadow": "👻 SHADOW MODE", "auto": "🤖 AUTO MODE"}[mode]
print(f"{icon}  -> flags.json = {mode}")
