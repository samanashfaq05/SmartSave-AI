"""PDF / text report generator for SmartSave AI"""
from datetime import datetime
import io

def generate_text_report(user: dict, expenses: dict, health: dict, advice: list,
                          potential: dict, risk: dict, peer: dict) -> str:
    now = datetime.now().strftime("%d %B %Y, %H:%M")
    income = user["income"]
    total_expense = sum(expenses.values())
    savings = income - total_expense

    lines = []
    lines.append("=" * 62)
    lines.append("       SmartSave AI – Monthly Financial Report")
    lines.append("=" * 62)
    lines.append(f"  Generated : {now}")
    lines.append(f"  Name      : {user['name']}")
    lines.append(f"  Age       : {user['age']}")
    lines.append(f"  Occupation: {user['occupation']}")
    lines.append("")
    lines.append("─" * 62)
    lines.append("  INCOME SUMMARY")
    lines.append("─" * 62)
    lines.append(f"  Monthly Income      : PKR {income:>12,.2f}")
    lines.append(f"  Total Expenses      : PKR {total_expense:>12,.2f}")
    lines.append(f"  Current Savings     : PKR {savings:>12,.2f}")
    lines.append(f"  Savings Ratio       : {health['savings_ratio']:>10.1f}%")
    lines.append("")
    lines.append("─" * 62)
    lines.append("  EXPENSE BREAKDOWN")
    lines.append("─" * 62)
    for cat, amt in expenses.items():
        pct = amt / income * 100
        lines.append(f"  {cat:<18}: PKR {amt:>10,.2f}   ({pct:.1f}%)")
    lines.append("")
    lines.append("─" * 62)
    lines.append("  FINANCIAL HEALTH")
    lines.append("─" * 62)
    lines.append(f"  Health Score        : {health['score']} / 100")
    lines.append(f"  Rating              : {health['label']}")
    lines.append(f"  Risk Level          : {risk['level']}")
    lines.append(f"  Peer Avg Savings    : {peer['peer_saving_pct']}% of income")
    lines.append("")
    lines.append("─" * 62)
    lines.append("  SAVING POTENTIAL")
    lines.append("─" * 62)
    lines.append(f"  Current Saving      : PKR {potential['current_saving']:>12,.2f}")
    lines.append(f"  Possible Cut (25%)  : PKR {potential['possible_cut']:>12,.2f}")
    lines.append(f"  Improved Saving     : PKR {potential['improved_saving']:>12,.2f}")
    lines.append("")
    lines.append("─" * 62)
    lines.append("  AI RECOMMENDATIONS")
    lines.append("─" * 62)
    for i, (title, text, _) in enumerate(advice, 1):
        lines.append(f"  {i}. {title}")
        lines.append(f"     {text}")
        lines.append("")
    lines.append("=" * 62)
    lines.append("  SmartSave AI © 2025  |  Powered by Python + Streamlit")
    lines.append("=" * 62)

    return "\n".join(lines)
