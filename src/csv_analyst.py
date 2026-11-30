import csv
import re
import sqlite3
from typing import Dict, Any, List
from src.llm_engine import generate_response

CSV_PATH = "data/sales_2026.csv"

FORBIDDEN_SQL_KEYWORDS = [
    "insert", "update", "delete", "drop", "alter", "create",
    "attach", "detach", "pragma", "replace", "truncate", "--", ";"
]


def is_safe_sql(sql_query: str) -> tuple[bool, str]:
    """Guardrail: allow ONLY single read-only SELECT queries."""
    cleaned = sql_query.strip().rstrip(";")
    lowered = cleaned.lower()

    if not lowered.startswith("select"):
        return False, "Only read-only SELECT queries are permitted."

    for bad in FORBIDDEN_SQL_KEYWORDS:
        if bad in lowered:
            return False, f"Blocked unsafe SQL keyword: '{bad}'"

    return True, "OK"


def extract_sql_code(raw_text: str) -> str:
    """Strip markdown ```sql ... ``` fences if present."""
    match = re.search(r"```(?:sql)?\s*(.*?)```", raw_text, re.DOTALL | re.IGNORECASE)
    code = match.group(1).strip() if match else raw_text.strip()
    return code.rstrip(";")


def load_csv_into_memory_db(csv_path: str = CSV_PATH) -> tuple[sqlite3.Connection, str]:
    """Load CSV rows into an in-memory SQLite table `sales` and return schema text."""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    cursor.execute("""
        CREATE TABLE sales (
            order_id TEXT,
            date TEXT,
            region TEXT,
            category TEXT,
            units INTEGER,
            unit_price REAL,
            discount_pct REAL,
            net_revenue REAL
        )
    """)

    for r in rows:
        cursor.execute(
            "INSERT INTO sales VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                r["order_id"], r["date"], r["region"], r["category"],
                int(r["units"]), float(r["unit_price"]),
                float(r["discount_pct"]), float(r["net_revenue"])
            )
        )
    conn.commit()

    sample_lines = [str(dict(r)) for r in rows[:3]]
    schema_info = (
        "Table name: sales\n"
        "Columns: order_id (TEXT), date (TEXT), region (TEXT), category (TEXT), "
        "units (INTEGER), unit_price (REAL), discount_pct (REAL), net_revenue (REAL)\n"
        f"Sample rows:\n" + "\n".join(sample_lines)
    )
    return conn, schema_info


def query_csv(question: str, csv_path: str = CSV_PATH) -> Dict[str, Any]:
    """Translate a business question into a safe SQL SELECT query, run it, and summarize."""
    conn, schema_info = load_csv_into_memory_db(csv_path)

    system_prompt = (
        "You are a senior SQL data analyst. Given the SQLite table `sales` and a user question, "
        "write ONLY a valid SQLite SELECT query to compute the exact answer. "
        "Do NOT include explanations, comments, or semicolons. Output ONLY the SQL query."
    )
    user_prompt = f"Database Schema:\n{schema_info}\n\nQuestion: {question}"

    sql_res = generate_response(user_prompt, system_prompt=system_prompt, temperature=0.0)
    sql_query = extract_sql_code(sql_res["content"])

    safe, reason = is_safe_sql(sql_query)
    if not safe:
        conn.close()
        return {
            "answer": f"Security Guardrail Triggered: {reason}",
            "sql": sql_query,
            "raw_result": None,
            "tokens": sql_res["prompt_tokens"] + sql_res["completion_tokens"],
        }

    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        col_names = [desc[0] for desc in cursor.description]
        records = [dict(zip(col_names, row)) for row in cursor.fetchall()]
        conn.close()
    except Exception as e:
        conn.close()
        return {
            "answer": f"SQL execution error: {e}",
            "sql": sql_query,
            "raw_result": None,
            "tokens": sql_res["prompt_tokens"] + sql_res["completion_tokens"],
        }

    summary_prompt = (
        f"User Question: {question}\n"
        f"Exact SQL Query Result:\n{records}\n\n"
        "Write a clear, concise 1-2 sentence business answer using ONLY the exact numbers above."
    )
    summary_res = generate_response(summary_prompt, temperature=0.0)
    total_tokens = (
        sql_res["prompt_tokens"] + sql_res["completion_tokens"]
        + summary_res["prompt_tokens"] + summary_res["completion_tokens"]
    )

    return {
        "answer": summary_res["content"],
        "sql": sql_query,
        "raw_result": str(records),
        "tokens": total_tokens,
    }


if __name__ == "__main__":
    test_q = "What is the total net revenue and average discount percentage for the South region?"
    out = query_csv(test_q)
    print(f"Question: {test_q}\n")
    print(f"Generated SQL Query:\n{out['sql']}\n")
    print(f"Raw Computed Value: {out['raw_result']}\n")
    print(f"Business Answer:\n{out['answer']}\n")
    print(f"Tokens used: {out['tokens']}")