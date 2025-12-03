# Copyright (c) 2025, Your Company
# License: MIT

import frappe
from frappe import _
from frappe.utils import flt

def execute(filters=None):
    """
    ZESA Transaction Report
    Shows ZESA transactions with amounts in USD and ZWG
    """
    columns = get_columns()
    data = get_data(filters)
    
    return columns, data


def get_columns():
    """Define report columns"""
    return [
        {
            "fieldname": "posting_date",
            "label": _("Date"),
            "fieldtype": "Date",
            "width": 100
        },
        {
            "fieldname": "customer_name",
            "label": _("Name"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "meter_number",
            "label": _("Meter Number"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "branch",
            "label": _("Branch"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "service",
            "label": _("Service"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "amount_usd",
            "label": _("Amount USD"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "income_usd",
            "label": _("Income USD"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "amount_zwg",
            "label": _("Amount ZWG"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "ZWIG"
        },
        {
            "fieldname": "income_zwg",
            "label": _("Income ZWG"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "ZWIG"
        }
    ]


def get_data(filters):
    """Fetch and process data"""
    if not filters:
        filters = {}
    
    # Get user's assigned till from Teller doctype
    current_user = frappe.session.user
    assigned_till = frappe.db.get_value(
        "Teller",
        {"name": current_user},
        ["select_till", "branch"],
        as_dict=True
    )
    
    # Build conditions
    conditions = ["docstatus = 1", "(service = 'ZESA - CBZ' OR service = 'ZESA - ZB')"]
    if assigned_till and assigned_till.get("select_till") and not filters.get("till"):
        conditions.append("till = %(auto_till)s")
        filters["auto_till"] = assigned_till.get("select_till")
    # Auto-filter by assigned branch if user has one and no manual branch filter
    if assigned_till and assigned_till.get("branch") and not filters.get("branch"):
        conditions.append("branch = %(auto_branch)s")
        filters["auto_branch"] = assigned_till.get("branch")
    
    # Apply filters from the filter configuration
    if filters.get("from_date"):
        conditions.append("posting_date >= %(from_date)s")
    
    if filters.get("to_date"):
        conditions.append("posting_date <= %(to_date)s")
    
    if filters.get("branch"):
        conditions.append("branch = %(branch)s")
    
    if filters.get("service"):
        conditions.append("service = %(service)s")
    
    if filters.get("currency"):
        conditions.append("currency = %(currency)s")
    
    where_clause = " AND ".join(conditions)
    
    # Query to get all ZESA transactions
    query = """
        SELECT 
            posting_date,
            customer_name,
            meter_number,
            branch,
            service,
            currency,
            amount,
            income,
            transaction_type
        FROM 
            `tabAB Transaction`
        WHERE 
            {where_clause}
        ORDER BY 
            posting_date, customer_name
    """.format(where_clause=where_clause)
    
    raw_data = frappe.db.sql(query, filters, as_dict=1)
    
    # Process data
    processed_data = []
    
    # Initialize totals
    total_amount_usd = 0
    total_income_usd = 0
    total_amount_zwg = 0
    total_income_zwg = 0
    
    for row in raw_data:
        currency = row.get('currency')
        amount = row.get('amount', 0)
        income = row.get('income', 0)
        
        # Initialize amounts for this row
        amount_usd = 0
        income_usd = 0
        amount_zwg = 0
        income_zwg = 0
        
        # Assign amounts based on currency
        if currency == 'USD':
            amount_usd = amount
            income_usd = income
        elif currency == 'ZWIG':
            amount_zwg = amount
            income_zwg = income
        
        # Update totals
        total_amount_usd += amount_usd
        total_income_usd += income_usd
        total_amount_zwg += amount_zwg
        total_income_zwg += income_zwg
        
        # Add row to processed data
        processed_data.append({
            'posting_date': row.get('posting_date'),
            'customer_name': row.get('customer_name'),
            'meter_number': row.get('meter_number'),
            'branch': row.get('branch'),
            'service': row.get('service'),
            'amount_usd': amount_usd if amount_usd > 0 else None,
            'income_usd': income_usd if income_usd > 0 else None,
            'amount_zwg': amount_zwg if amount_zwg > 0 else None,
            'income_zwg': income_zwg if income_zwg > 0 else None
        })
    
    # Add totals row at the end
    if processed_data:
        processed_data.append({
            'posting_date': None,
            'customer_name': 'Totals',
            'meter_number': None,
            'branch': None,
            'service': None,
            'amount_usd': total_amount_usd,
            'income_usd': total_income_usd,
            'amount_zwg': total_amount_zwg,
            'income_zwg': total_income_zwg,
            'is_total': True,
            'total_amount_usd': total_amount_usd,
            'total_income_usd': total_income_usd,
            'total_amount_zwg': total_amount_zwg,
            'total_income_zwg': total_income_zwg
        })
    
    return processed_data


def get_report_summary(data, filters):
    """
    Add summary cards at the top of the report
    """
    if not data:
        return []
    
    # Get totals from the totals row or calculate manually
    totals_row = None
    for row in data:
        if row.get('is_total'):
            totals_row = row
            break
    
    if totals_row:
        total_amount_usd = totals_row.get('amount_usd', 0)
        total_income_usd = totals_row.get('income_usd', 0)
        total_amount_zwg = totals_row.get('amount_zwg', 0)
        total_income_zwg = totals_row.get('income_zwg', 0)
    else:
        # Calculate manually if no totals row
        total_amount_usd = sum([d.get('amount_usd', 0) or 0 for d in data if not d.get('is_total')])
        total_income_usd = sum([d.get('income_usd', 0) or 0 for d in data if not d.get('is_total')])
        total_amount_zwg = sum([d.get('amount_zwg', 0) or 0 for d in data if not d.get('is_total')])
        total_income_zwg = sum([d.get('income_zwg', 0) or 0 for d in data if not d.get('is_total')])
    
    summary = [
        {
            "value": total_amount_usd,
            "label": _("Total Amount USD"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_income_usd,
            "label": _("Total Income USD"),
            "datatype": "Currency",
            "currency": "USD"
        },
        {
            "value": total_amount_zwg,
            "label": _("Total Amount ZWG"),
            "datatype": "Currency",
            "currency": "ZWIG"
        },
        {
            "value": total_income_zwg,
            "label": _("Total Income ZWG"),
            "datatype": "Currency",
            "currency": "ZWIG"
        }
    ]
    
    return summary