
import streamlit as st
import pandas as pd
import plotly.express as px
import fitz
import re
import html
from datetime import datetime

st.set_page_config(
    page_title="AI Invoice Processing System",
    page_icon="📄",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background-color: #f4f6fa;
}
h1, h2, h3 {
    color: #17365D;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e1e6ef;
}
.invoice-paper {
    background: white;
    color: #202b3c;
    padding: 35px;
    border-radius: 10px;
    border: 1px solid #dce2eb;
    box-shadow: 0 5px 20px rgba(0,0,0,0.05);
}
.invoice-heading {
    color: #17365D;
    font-size: 30px;
    font-weight: bold;
}
.invoice-small {
    color: #68758a;
    font-size: 13px;
}
.invoice-total {
    background: #17365D;
    color: white;
    padding: 18px;
    border-radius: 8px;
    font-size: 22px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# PDF TEXT EXTRACTION
def extract_pdf_text(file):
    document = fitz.open(stream=file, filetype="pdf")
    text = ""

    for page in document:
        text += page.get_text() + "\n"

    document.close()
    return text


# BASIC INFORMATION EXTRACTION
def extract_invoice_details(text):

    details = {
        "Invoice Number": "",
        "Supplier": "",
        "Invoice Date": "",
        "VAT Number": "",
        "Total Amount": 0.0
    }

    patterns = {
        "Invoice Number": [
            r"invoice\s*(?:number|no\.?|#)\s*[:\-]?\s*([A-Z0-9\-\/]+)"
        ],
        "Invoice Date": [
            r"invoice\s*date\s*[:\-]?\s*([0-9]{1,2}[\/\-][0-9]{1,2}[\/\-][0-9]{2,4})",
            r"date\s*[:\-]?\s*([0-9]{1,2}[\/\-][0-9]{1,2}[\/\-][0-9]{2,4})"
        ],
        "VAT Number": [
            r"VAT\s*(?:number|no\.?|registration)?\s*[:\-]?\s*([A-Z0-9\-]+)"
        ]
    }

    for field, expressions in patterns.items():
        for expression in expressions:
            match = re.search(expression, text, re.IGNORECASE)
            if match:
                details[field] = match.group(1).strip()
                break

    # Find possible total amounts
    amount_patterns = [
        r"(?:grand\s+total|total\s+due|amount\s+due|total\s+amount|total)\s*[:\-]?\s*(?:R|ZAR)?\s*([0-9,]+\.\d{2})",
        r"(?:grand\s+total|total\s+due|amount\s+due|total\s+amount|total)\s*[:\-]?\s*(?:R|ZAR)?\s*([0-9,]+)"
    ]

    for expression in amount_patterns:
        matches = re.findall(expression, text, re.IGNORECASE)
        if matches:
            try:
                details["Total Amount"] = float(
                    matches[-1].replace(",", "")
                )
                break
            except ValueError:
                pass

    # Supplier name is difficult to identify reliably.
    # Leave it editable for the reviewer.
    return details


# SAMPLE RECORDS
if "invoices" not in st.session_state:
    st.session_state.invoices = pd.DataFrame([
        {"Invoice": "INV-1001", "Supplier": "ABC Suppliers", "Date": "2026-12-01", "Amount": 12500, "Status": "Approved"},
        {"Invoice": "INV-1002", "Supplier": "Cape Office Solutions", "Date": "2026-12-02", "Amount": 8500, "Status": "Pending"},
        {"Invoice": "INV-1003", "Supplier": "Tech Supplies SA", "Date": "2026-12-03", "Amount": 4200, "Status": "Exception"},
        {"Invoice": "INV-1004", "Supplier": "Business Solutions", "Date": "2026-12-04", "Amount": 15000, "Status": "Approved"},
        {"Invoice": "INV-1005", "Supplier": "Digital World", "Date": "2026-12-04", "Amount": 6300, "Status": "Pending"},
        {"Invoice": "INV-1006", "Supplier": "Office Essentials", "Date": "2026-12-04", "Amount": 9700, "Status": "Approved"}
    ])

df = st.session_state.invoices


# SIDEBAR
st.sidebar.title("📄 INVOICE AI")
st.sidebar.caption("Smart Invoice Management")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Invoice",
        "All Invoices",
        "Exception Review",
        "Supplier Analysis",
        "Reports"
    ]
)

st.sidebar.divider()
st.sidebar.info("AI Invoice Processing System")


# DASHBOARD
if page == "Dashboard":

    st.title("📊 Invoice Management Dashboard")
    st.write("Welcome to your invoice processing platform.")
    st.divider()

    total = len(df)
    approved = len(df[df["Status"] == "Approved"])
    pending = len(df[df["Status"] == "Pending"])
    exceptions = len(df[df["Status"] == "Exception"])

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Invoices", total)
    c2.metric("Approved", approved)
    c3.metric("Pending", pending)
    c4.metric("Exceptions", exceptions)

    st.divider()

    c1, c2 = st.columns(2)

    c1.metric("Total Invoice Value", f"R {df['Amount'].sum():,.2f}")
    c2.metric("Average Invoice Value", f"R {df['Amount'].mean():,.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        status_data = df["Status"].value_counts().reset_index()
        status_data.columns = ["Status", "Count"]

        fig = px.pie(
            status_data,
            names="Status",
            values="Count",
            title="Invoice Status Distribution",
            hole=0.45
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        supplier_data = df.groupby(
            "Supplier", as_index=False
        )["Amount"].sum()

        fig = px.bar(
            supplier_data,
            x="Supplier",
            y="Amount",
            title="Invoice Value by Supplier"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Recent Invoice Records")
    st.dataframe(df.tail(5), use_container_width=True)


# UPLOAD AND PROFESSIONAL REVIEW
elif page == "Upload Invoice":

    st.title("📄 Supplier Invoice Processing")
    st.write("Upload a supplier invoice and review the extracted information.")

    uploaded_file = st.file_uploader(
        "Upload supplier invoice (PDF)",
        type=["pdf"]
    )

    if uploaded_file:

        if st.session_state.get("uploaded_name") != uploaded_file.name:
            st.session_state.uploaded_name = uploaded_file.name
            st.session_state.invoice_text = extract_pdf_text(
                uploaded_file.getvalue()
            )
            st.session_state.invoice_details = extract_invoice_details(
                st.session_state.invoice_text
            )

        details = st.session_state.invoice_details
        invoice_text = st.session_state.invoice_text

        st.success("Invoice uploaded successfully.")

        if not invoice_text.strip():
            st.warning(
                "No selectable text was found. This may be a scanned PDF. "
                "OCR will be needed to read it."
            )

        st.divider()

        st.subheader("1. Extracted Invoice Information")
        st.caption("Check the extracted information and correct anything inaccurate.")

        col1, col2 = st.columns(2)

        with col1:
            invoice_number = st.text_input(
                "Invoice Number",
                value=details["Invoice Number"]
            )

            supplier = st.text_input(
                "Supplier Name",
                value=details["Supplier"]
            )

            invoice_date = st.text_input(
                "Invoice Date",
                value=details["Invoice Date"]
            )

        with col2:
            vat_number = st.text_input(
                "Supplier VAT Number",
                value=details["VAT Number"]
            )

            total_amount = st.number_input(
                "Invoice Total (R)",
                min_value=0.0,
                value=float(details["Total Amount"]),
                step=100.0
            )

            review_status = st.selectbox(
                "Review Status",
                ["Pending Review", "Approved", "Exception", "Rejected"]
            )

        st.divider()

        st.subheader("2. Professional Invoice Preview")

        safe_supplier = html.escape(supplier or "Supplier not identified")
        safe_invoice = html.escape(invoice_number or "Not identified")
        safe_date = html.escape(invoice_date or "Not identified")
        safe_vat = html.escape(vat_number or "Not identified")

        invoice_html = f"""
        <div class="invoice-paper">

            <div style="display:flex;justify-content:space-between;align-items:start;">
                <div>
                    <div class="invoice-heading">INVOICE</div>
                    <p class="invoice-small">SUPPLIER DOCUMENT REVIEW</p>
                </div>
                <div style="text-align:right;">
                    <h3 style="color:#17365D;margin:0;">INVOICE AI</h3>
                    <p class="invoice-small">Invoice Processing System</p>
                </div>
            </div>

            <hr style="border:1px solid #e5eaf0;">

            <div style="display:flex;justify-content:space-between;gap:20px;">
                <div>
                    <p class="invoice-small">SUPPLIER</p>
                    <h3>{safe_supplier}</h3>
                    <p class="invoice-small">VAT Number: {safe_vat}</p>
                </div>

                <div>
                    <p class="invoice-small">INVOICE DETAILS</p>
                    <p><b>Invoice No:</b> {safe_invoice}</p>
                    <p><b>Invoice Date:</b> {safe_date}</p>
                </div>
            </div>

            <hr style="border:1px solid #e5eaf0;">

            <h4 style="color:#17365D;">DOCUMENT SUMMARY</h4>

            <table style="width:100%;border-collapse:collapse;">
                <tr style="background:#17365D;color:white;">
                    <th style="padding:12px;text-align:left;">Description</th>
                    <th style="padding:12px;text-align:right;">Amount</th>
                </tr>
                <tr>
                    <td style="padding:15px;border-bottom:1px solid #ddd;">
                        Supplier invoice total
                    </td>
                    <td style="padding:15px;text-align:right;border-bottom:1px solid #ddd;">
                        R {total_amount:,.2f}
                    </td>
                </tr>
            </table>

            <br>

            <div class="invoice-total">
                TOTAL AMOUNT: R {total_amount:,.2f}
            </div>

            <br>

            <p class="invoice-small">
                This is a formatted review preview of extracted information.
                It is not the original supplier invoice.
            </p>

        </div>
        """

        st.markdown(invoice_html, unsafe_allow_html=True)

        st.divider()

        st.subheader("3. Invoice Review")

        if st.button("Save Invoice Review", type="primary"):

            new_record = {
                "Invoice": invoice_number or "Unknown",
                "Supplier": supplier or "Unknown",
                "Date": invoice_date or "Unknown",
                "Amount": total_amount,
                "Status": (
                    "Exception" if review_status == "Exception"
                    else "Approved" if review_status == "Approved"
                    else "Rejected" if review_status == "Rejected"
                    else "Pending"
                )
            }

            st.session_state.invoices = pd.concat(
                [
                    st.session_state.invoices,
                    pd.DataFrame([new_record])
                ],
                ignore_index=True
            )

            st.success("Invoice review saved successfully.")

        with st.expander("View extracted PDF text"):
            st.text(invoice_text if invoice_text else "No text extracted.")


# ALL INVOICES
elif page == "All Invoices":

    st.title("📋 All Invoice Records")

    search = st.text_input("Search invoice or supplier")

    filtered = df[
        df["Invoice"].str.contains(search, case=False, na=False) |
        df["Supplier"].str.contains(search, case=False, na=False)
    ]

    st.dataframe(filtered, use_container_width=True)

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Invoice Records",
        csv,
        "invoice_records.csv",
        "text/csv"
    )


# EXCEPTION REVIEW
elif page == "Exception Review":

    st.title("⚠️ Exception Review Centre")

    exceptions = df[df["Status"] == "Exception"]

    if exceptions.empty:
        st.success("No exceptions currently recorded.")
    else:
        st.dataframe(exceptions, use_container_width=True)

        selected = st.selectbox(
            "Select invoice",
            exceptions["Invoice"].tolist()
        )

        if st.button("Approve Invoice"):
            st.session_state.invoices.loc[
                st.session_state.invoices["Invoice"] == selected,
                "Status"
            ] = "Approved"

            st.success("Invoice approved.")
            st.rerun()


# SUPPLIER ANALYSIS
elif page == "Supplier Analysis":

    st.title("🏢 Supplier Analysis")

    supplier_data = df.groupby(
        "Supplier", as_index=False
    ).agg(
        Total_Invoices=("Invoice", "count"),
        Total_Value=("Amount", "sum")
    )

    st.dataframe(supplier_data, use_container_width=True)

    fig = px.bar(
        supplier_data,
        x="Supplier",
        y="Total_Value",
        title="Total Spending by Supplier"
    )

    st.plotly_chart(fig, use_container_width=True)


# REPORTS
elif page == "Reports":

    st.title("📈 Invoice Reports")

    approved_value = df.loc[
        df["Status"] == "Approved", "Amount"
    ].sum()

    pending_value = df.loc[
        df["Status"] == "Pending", "Amount"
    ].sum()

    exception_value = df.loc[
        df["Status"] == "Exception", "Amount"
    ].sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Approved Value", f"R {approved_value:,.2f}")
    c2.metric("Pending Value", f"R {pending_value:,.2f}")
    c3.metric("Exception Value", f"R {exception_value:,.2f}")

    report = pd.DataFrame({
        "Category": ["Approved", "Pending", "Exception"],
        "Amount": [approved_value, pending_value, exception_value]
    })

    st.dataframe(report, use_container_width=True)

    st.download_button(
        "Download Financial Report",
        report.to_csv(index=False).encode("utf-8"),
        "financial_report.csv",
        "text/csv"
    )


# FOOTER
st.divider()
st.caption("AI Invoice Processing & Exception Review System | Prototype")
