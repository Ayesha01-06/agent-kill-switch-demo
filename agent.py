"""Refund agent with staged autonomy: off -> shadow -> auto.

Rules learned the hard way:
  1. Check the kill switch BEFORE EVERY ACTION, not once at startup.
  2. Fail CLOSED: missing / broken / unknown flag  ->  "off".
"""
import json, os, time

MODES = {"off", "shadow", "auto"}

def fake_model(ticket):
    """Stand-in for an LLM call (no API key needed)."""
    if ticket["reason"] in ("changed my mind", "did not like the colour"):
        return "deny"
    return "refund" if ticket["amount"] <= 500 else "deny"

def get_mode(path="flags.json"):
    try:
        mode = os.getenv("AGENT_MODE") or json.load(open(path))["agent_mode"]
    except Exception:
        return "off"                      # fail closed
    return mode if mode in MODES else "off"

def refund(ticket):
    print(f"   💸 REFUNDED {ticket['amount']} MAD to {ticket['customer']}")

def run(tickets, delay=1.0, flag_path="flags.json"):
    executed, shadow_log = [], []
    for t in tickets:
        mode = get_mode(flag_path)        # re-read EVERY step
        if mode == "off":
            print("🛑 Kill switch ON - agent stopped. Nothing else will run.")
            break
        decision = fake_model(t)
        print(f"🎫 #{t['id']} {t['customer']}: {t['reason']} ({t['amount']} MAD) -> agent says {decision.upper()}")
        if mode == "shadow":
            shadow_log.append({"id": t["id"], "agent": decision, "human": t["human_decision"]})
            print("   👻 shadow: logged only, nothing executed")
        elif decision == "refund":
            refund(t); executed.append(t["id"])
        time.sleep(delay)
    if shadow_log:
        agree = sum(r["agent"] == r["human"] for r in shadow_log)
        pct = 100 * agree / len(shadow_log)
        print(f"\n📊 Shadow report: agent agreed with humans {agree}/{len(shadow_log)} = {pct:.0f}%")
        print("   ✅ ready to promote to auto" if pct >= 95 else "   ⛔ not ready for auto (need 95%)")
        for r in shadow_log:
            if r["agent"] != r["human"]:
                print(f"   ❌ ticket #{r['id']}: agent={r['agent']} human={r['human']}")
    print(f"\nActions executed: {len(executed)}")
    return executed, shadow_log

if __name__ == "__main__":
    tickets = json.load(open("tickets.json"))
    run(tickets, float(os.getenv("DELAY", "1.5")))
