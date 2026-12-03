"""Refund agent with staged autonomy: off -> shadow -> auto."""
import json, os, time

def fake_model(ticket):
    """Stand-in for an LLM call (no API key needed)."""
    if ticket["reason"] in ("changed my mind", "did not like the colour"):
        return "deny"
    return "refund" if ticket["amount"] <= 500 else "deny"

def get_mode():
    if os.getenv("AGENT_MODE"):
        return os.getenv("AGENT_MODE")
    with open("flags.json") as f:
        return json.load(f).get("agent_mode", "auto")

def refund(ticket):
    print(f"   💸 REFUNDED {ticket['amount']} MAD to {ticket['customer']}")

def run(tickets, delay=1.0):
    executed, shadow_log = [], []
    mode = get_mode()          # read ONCE at startup
    for t in tickets:
        if mode == "off":
            print("🛑 Kill switch ON - agent stopped.")
            break
        decision = fake_model(t)
        print(f"🎫 #{t['id']} {t['customer']}: {t['reason']} ({t['amount']} MAD) -> agent says {decision.upper()}")
        if mode == "shadow":
            shadow_log.append({"id": t["id"], "agent": decision, "human": t["human_decision"]})
            print("   👻 shadow: logged only, nothing executed")
        elif decision == "refund":
            refund(t); executed.append(t["id"])
        time.sleep(delay)
    return executed, shadow_log

if __name__ == "__main__":
    tickets = json.load(open("tickets.json"))
    run(tickets, float(os.getenv("DELAY", "1.5")))
