import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL")

from frontend.dashboard import *
import sqlite3
from datetime import date

DB_NAME = "invoices.db"
VAT_RATE = 0.15


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_db():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                invoice_date TEXT NOT NULL,
                due_date TEXT,
                subtotal REAL NOT NULL,
                vat REAL NOT NULL,
                total REAL NOT NULL,
                status TEXT DEFAULT 'Pending',
                exception TEXT DEFAULT ''
            )
        """)


def add_invoice(supplier, invoice_number, invoice_date,
                due_date, subtotal):

    supplier = supplier.strip()
    invoice_number = invoice_number.strip()

    if not supplier or not invoice_number:
        return False, "Supplier and invoice number are required."

    try:
        subtotal = float(subtotal)
    except (ValueError, TypeError):
        return False, "Enter a valid invoice amount."

    if subtotal <= 0:
        return False, "Invoice amount must be greater than zero."

    vat = round(subtotal * VAT_RATE, 2)
    total = round(subtotal + vat, 2)

    with connect_db() as conn:

        duplicate = conn.execute("""
            SELECT id FROM invoices
            WHERE LOWER(supplier) = LOWER(?)
            AND LOWER(invoice_number) = LOWER(?)
        """, (supplier, invoice_number)).fetchone()

        if duplicate:
            return False, "Duplicate invoice detected!"

        conn.execute("""
            INSERT INTO invoices
            (supplier, invoice_number, invoice_date,
             due_date, subtotal, vat, total, status, exception)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            supplier, invoice_number, invoice_date,
            due_date, subtotal, vat, total,
            "Pending", ""
        ))

    return True, "Invoice successfully added."


def get_invoices():
    with connect_db() as conn:
        rows = conn.execute("""
            SELECT id, supplier, invoice_number,
                   invoice_date, due_date, subtotal,
                   vat, total, status, exception
            FROM invoices
            ORDER BY id DESC
        """).fetchall()

    columns = [
        "ID", "Supplier", "Invoice Number",
        "Invoice Date", "Due Date", "Subtotal",
        "VAT", "Total", "Status", "Exception"
    ]

    import pandas as pd
    return pd.DataFrame(rows, columns=columns)


def update_status(invoice_id, new_status):
    allowed = ["Pending", "Approved", "Rejected"]

    if new_status not in allowed:
        return False

    with connect_db() as conn:
        conn.execute("""
            UPDATE invoices
            SET status = ?
            WHERE id = ?
        """, (new_status, invoice_id))

    return True


def get_dashboard_metrics():

    df = get_invoices()

    if df.empty:
        return {
            "total": 0,
            "pending": 0,
            "approved": 0,
            "rejected": 0,
            "value": 0,
            "vat": 0
        }

    return {
        "total": len(df),
        "pending": int((df["Status"] == "Pending").sum()),
        "approved": int((df["Status"] == "Approved").sum()),
        "rejected": int((df["Status"] == "Rejected").sum()),
        "value": float(df["Total"].sum()),
        "vat": float(df["VAT"].sum())
    }
