# AI Cash-Flow Forecaster for Indian MSMEs

**Practical AI-assisted tool to predict 30-day cash position, highlight delayed-payment risks, and support better working-capital decisions.**

## The Problem

Indian MSMEs face chronic cash-flow stress:

- Buyers are legally required to pay micro & small enterprises within **45 days** (MSMED Act), yet the average settlement time is **~73 days**.
- Estimates suggest **₹8+ lakh crore** remains locked in delayed receivables.
- Owners juggle UPI inflows, GST cycles, recurring expenses, and one-off invoices with little visibility into the next 30 days.
- Most lack dedicated finance teams or expensive FP&A software.

Result: unexpected shortfalls, missed supplier payments, and stalled growth.

## The Solution

`ai-cashflow-forecaster-msme` is a lightweight, transparent Python starter that:

1. Accepts simple transaction data (CSV or inline).
2. Separates inflows, outflows, and receivables with due dates.
3. Projects daily cash balance for the next 30 days using historical patterns + explicit delayed-payment assumptions.
4. Flags days where balance falls below a safety buffer.
5. Prioritizes overdue invoices to chase.
6. Supports basic scenario analysis (e.g., “what if customers pay 10 days later?”).

It is designed as a practical demo / foundation for founders building AI cash-flow systems—easy to extend with real bank/UPI exports, Tally/Zoho connectors, or LLM-based narration.

## Quick Start

```bash
# Clone
git clone https://github.com/ShihaiSuru/ai-cashflow-forecaster-msme-2026-12-17.git
cd ai-cashflow-forecaster-msme-2026-12-17

# Run the demo (uses built-in sample data)
python cashflow_forecaster.py

# Or with your own CSV
python cashflow_forecaster.py --csv sample_transactions.csv --buffer 50000
```

### Expected CSV format

```csv
date,type,amount,category,due_date,description
2026-12-01,inflow,150000,sales,,Customer A - Invoice 1042
2026-12-05,outflow,45000,rent,,Office rent
2026-12-10,receivable,80000,invoice,2026-12-25,Pending from Customer B
```

- `type`: `inflow`, `outflow`, or `receivable`
- `due_date`: optional, used for receivables / payables
- Amounts in INR

## Features in the Starter

- 30-day rolling forecast
- Safety-buffer alerts
- Overdue invoice ranking
- Simple delay-scenario simulation
- Clean CLI output + JSON summary (easy to feed into an AI layer later)

## Roadmap Ideas (for profile / product)

- UPI / bank statement parsers
- GST return cross-check for expected ITC / outflows
- WhatsApp / email reminder drafts for overdue invoices
- LLM layer that explains “Why is cash low on the 18th?” in plain language
- Integration with Tally, Zoho Books, or Razorpay

## License

MIT — free for founders and MSME builders to fork and extend.

---

Built as a practical demo of AI cash-flow tools for Indian MSMEs by [ShihaiSuru](https://github.com/ShihaiSuru).
