#!/usr/bin/env python3
"""
AI Cash-Flow Forecaster for Indian MSMEs
Starter tool — predicts 30-day cash position from simple transaction data.

Usage:
    python cashflow_forecaster.py                  # uses built-in sample
    python cashflow_forecaster.py --csv data.csv   # your CSV
    python cashflow_forecaster.py --buffer 75000   # custom safety buffer
"""

import argparse
import csv
from datetime import datetime, timedelta
from collections import defaultdict
import json

# ---------- Sample data (realistic Indian MSME style) ----------
SAMPLE_TRANSACTIONS = [
    {"date": "2026-12-01", "type": "inflow",     "amount": 180000, "category": "sales",      "due_date": "",          "description": "Customer Alpha - INV-1041"},
    {"date": "2026-12-03", "type": "outflow",    "amount": 42000,  "category": "salary",     "due_date": "",          "description": "Staff salaries"},
    {"date": "2026-12-05", "type": "outflow",    "amount": 28000,  "category": "rent",       "due_date": "",          "description": "Office rent"},
    {"date": "2026-12-08", "type": "receivable", "amount": 95000,  "category": "invoice",    "due_date": "2026-12-20", "description": "Customer Beta - INV-1042 (overdue risk)"},
    {"date": "2026-12-10", "type": "inflow",     "amount": 65000,  "category": "upi",        "due_date": "",          "description": "Retail UPI collections"},
    {"date": "2026-12-12", "type": "outflow",    "amount": 35000,  "category": "gst",        "due_date": "",          "description": "GST payment"},
    {"date": "2026-12-15", "type": "receivable", "amount": 120000, "category": "invoice",    "due_date": "2026-12-28", "description": "Customer Gamma - INV-1043"},
    {"date": "2026-12-18", "type": "outflow",    "amount": 22000,  "category": "utilities",  "due_date": "",          "description": "Electricity + internet"},
    {"date": "2026-12-22", "type": "inflow",     "amount": 40000,  "category": "sales",      "due_date": "",          "description": "Walk-in sales"},
]

def parse_date(d):
    return datetime.strptime(d, "%Y-%m-%d").date() if d else None

def load_transactions(csv_path=None):
    if not csv_path:
        return SAMPLE_TRANSACTIONS
    rows = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r["amount"] = float(r["amount"])
            rows.append(r)
    return rows

def forecast_cashflow(transactions, days=30, start_balance=200000, safety_buffer=50000, delay_days=0):
    """
    Simple deterministic + delay-aware forecast.
    - Inflows/outflows applied on their date.
    - Receivables applied on due_date (plus optional delay_days).
    - Running balance projected day by day.
    """
    today = datetime(2026, 12, 17).date()  # demo "today"
    end = today + timedelta(days=days)

    # Group events by date
    events = defaultdict(list)
    receivables = []

    for t in transactions:
        amt = t["amount"]
        typ = t["type"]
        desc = t["description"]
        cat = t["category"]

        if typ == "receivable":
            due = parse_date(t.get("due_date"))
            if due:
                due = due + timedelta(days=delay_days)
                events[due].append(("inflow", amt, f"{desc} (receivable)"))
                receivables.append({
                    "description": desc,
                    "amount": amt,
                    "due_date": str(due),
                    "days_overdue": max(0, (today - parse_date(t["due_date"])).days) if t.get("due_date") else 0
                })
        else:
            d = parse_date(t["date"])
            if d and today <= d <= end:
                direction = "inflow" if typ == "inflow" else "outflow"
                events[d].append((direction, amt, desc))

    # Daily projection
    balance = start_balance
    daily = []
    alerts = []

    for i in range(days + 1):
        day = today + timedelta(days=i)
        day_events = events.get(day, [])
        inflow = sum(a for d, a, _ in day_events if d == "inflow")
        outflow = sum(a for d, a, _ in day_events if d == "outflow")
        balance += inflow - outflow

        daily.append({
            "date": str(day),
            "inflow": inflow,
            "outflow": outflow,
            "balance": round(balance, 2),
            "below_buffer": balance < safety_buffer
        })

        if balance < safety_buffer:
            alerts.append(f"{day}: projected balance ₹{balance:,.0f} < buffer ₹{safety_buffer:,.0f}")

    # Rank receivables by urgency
    receivables.sort(key=lambda x: x["days_overdue"], reverse=True)

    return {
        "start_balance": start_balance,
        "end_balance": round(balance, 2),
        "safety_buffer": safety_buffer,
        "alerts": alerts,
        "overdue_priority": receivables[:5],
        "daily_forecast": daily,
        "delay_scenario_days": delay_days
    }

def print_report(result):
    print("=" * 60)
    print("  AI CASH-FLOW FORECASTER — Indian MSME Demo")
    print("=" * 60)
    print(f"Starting balance : ₹{result['start_balance']:,.0f}")
    print(f"Ending balance   : ₹{result['end_balance']:,.0f}  (after {len(result['daily_forecast'])-1} days)")
    print(f"Safety buffer    : ₹{result['safety_buffer']:,.0f}")
    print()

    if result["alerts"]:
        print("⚠️  CASH SHORTAGE ALERTS:")
        for a in result["alerts"][:5]:
            print(f"   • {a}")
        if len(result["alerts"]) > 5:
            print(f"   … and {len(result['alerts'])-5} more")
    else:
        print("✅ No days below safety buffer in the forecast horizon.")

    print()
    print("📋 TOP INVOICES TO CHASE:")
    for r in result["overdue_priority"]:
        status = f"({r['days_overdue']} days overdue)" if r["days_overdue"] else "(upcoming)"
        print(f"   • ₹{r['amount']:,.0f} — {r['description']}  due {r['due_date']} {status}")

    print()
    print("Daily snapshot (first 7 days):")
    print(f"{'Date':<12} {'Inflow':>12} {'Outflow':>12} {'Balance':>14}")
    for d in result["daily_forecast"][:8]:
        flag = " ⚠️" if d["below_buffer"] else ""
        print(f"{d['date']:<12} {d['inflow']:>12,.0f} {d['outflow']:>12,.0f} {d['balance']:>14,.0f}{flag}")

def main():
    parser = argparse.ArgumentParser(description="MSME 30-day cash-flow forecaster")
    parser.add_argument("--csv", help="Path to transactions CSV")
    parser.add_argument("--buffer", type=float, default=50000, help="Safety buffer (INR)")
    parser.add_argument("--start", type=float, default=200000, help="Starting cash balance")
    parser.add_argument("--delay", type=int, default=0, help="Extra delay days to simulate on receivables")
    args = parser.parse_args()

    txns = load_transactions(args.csv)
    result = forecast_cashflow(
        txns,
        days=30,
        start_balance=args.start,
        safety_buffer=args.buffer,
        delay_days=args.delay
    )

    print_report(result)

    # Also dump JSON for easy AI / dashboard consumption
    print("\n--- JSON Summary (for AI layer / dashboard) ---")
    summary = {
        "end_balance": result["end_balance"],
        "alert_count": len(result["alerts"]),
        "top_chase": result["overdue_priority"][:3]
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
