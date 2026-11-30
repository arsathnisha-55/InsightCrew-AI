import csv
import os


def create_sample_data() -> None:
    """Create sample structured CSV sales data and unstructured policy text using built-in csv."""
    os.makedirs("data", exist_ok=True)

    sales_data = [
        {"order_id": "ORD-101", "date": "2026-08-05", "region": "South", "category": "Cloud Software", "units": 12, "unit_price": 15000, "discount_pct": 10},
        {"order_id": "ORD-102", "date": "2026-08-14", "region": "North", "category": "AI Analytics", "units": 5, "unit_price": 40000, "discount_pct": 5},
        {"order_id": "ORD-103", "date": "2026-09-02", "region": "South", "category": "Data Pipeline", "units": 8, "unit_price": 25000, "discount_pct": 15},
        {"order_id": "ORD-104", "date": "2026-09-19", "region": "West", "category": "Cloud Software", "units": 20, "unit_price": 15000, "discount_pct": 20},
        {"order_id": "ORD-105", "date": "2026-10-03", "region": "East", "category": "AI Analytics", "units": 7, "unit_price": 40000, "discount_pct": 0},
        {"order_id": "ORD-106", "date": "2026-10-21", "region": "South", "category": "AI Analytics", "units": 10, "unit_price": 40000, "discount_pct": 12},
        {"order_id": "ORD-107", "date": "2026-11-04", "region": "North", "category": "Data Pipeline", "units": 6, "unit_price": 25000, "discount_pct": 5},
        {"order_id": "ORD-108", "date": "2026-11-15", "region": "West", "category": "AI Analytics", "units": 4, "unit_price": 40000, "discount_pct": 25},
    ]

    for row in sales_data:
        row["net_revenue"] = round(row["units"] * row["unit_price"] * (1 - row["discount_pct"] / 100.0), 2)

    fieldnames = ["order_id", "date", "region", "category", "units", "unit_price", "discount_pct", "net_revenue"]
    with open("data/sales_2026.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sales_data)

    policy_text = """ACME TECH SOLUTIONS — 2026 COMMERCIAL & OPERATIONS POLICY

1. DISCOUNT APPROVAL POLICY
- Standard sales reps can approve discounts up to 15% without manager sign-off.
- Any discount strictly above 15% (such as 20% or 25%) requires Regional Director approval before invoice generation.
- Enterprise deals exceeding INR 3,00,000 net revenue qualify for a complimentary 60-day onboarding SLA.

2. REFUND & CANCELLATION RULES
- Cloud Software subscriptions are eligible for a full refund within 14 calendar days of activation if usage is under 10%.
- Custom AI Analytics and Data Pipeline deployments are non-refundable once architecture sign-off is completed.

3. REGIONAL OPERATIONS SLA
- South Region (Chennai & Bengaluru hubs) maintains a 4-hour critical support SLA.
- North, East, and West regions operate under an 8-hour standard enterprise support SLA.
"""
    with open("data/company_policy.txt", "w", encoding="utf-8") as f:
        f.write(policy_text)

    print("Sample dataset created: data/sales_2026.csv and data/company_policy.txt")


if __name__ == "__main__":
    create_sample_data()