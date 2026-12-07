
from datetime import datetime

VAT_RATE = 0.15


def calculate_vat(amount):
    vat = amount * VAT_RATE
    total = amount + vat

    return vat, total


def process_invoice(invoice_number, supplier, amount):

    vat, total = calculate_vat(amount)

    invoice = {
        "invoice_number": invoice_number,
        "supplier": supplier,
        "amount": amount,
        "vat": vat,
        "total": total,
        "date_processed": datetime.now().strftime("%Y-%m-%d")
    }

    return invoice


# Test invoice processing

result = process_invoice(
    invoice_number="INV-001",
    supplier="ABC Supplies",
    amount=2000
)

print("\nINVOICE PROCESSING RESULT")
print("-" * 35)

for key, value in result.items():
    print(f"{key}: {value}")
