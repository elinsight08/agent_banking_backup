import frappe
from frappe import _
from frappe.utils import flt, getdate

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    # chart = get_chart(data)
    chart = ""
    report_summary = get_report_summary(data)
    
    return columns, data, None, chart, report_summary

def get_columns():
    return [
        {
            "fieldname": "posting_date",
            "label": _("Date"),
            "fieldtype": "Date",
            "width": 100
        },
        {
            "fieldname": "reference",
            "label": _("Transaction ID"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "description",
            "label": _("Description"),
            "fieldtype": "Data",
            "width": 180
        },
        # USD Columns
        {
            "fieldname": "usd_debit",
            "label": _("USD Debit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "usd_credit", 
            "label": _("USD Credit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "usd_balance",
            "label": _("USD Balance"),
            "fieldtype": "Currency", 
            "width": 120,
            "options": "USD"
        },
        # ZWG Columns
        {
            "fieldname": "zwg_debit",
            "label": _("ZWG Debit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "ZWIG"
        },
        {
            "fieldname": "zwg_credit",
            "label": _("ZWG Credit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "ZWIG"
        },
        {
            "fieldname": "zwg_balance",
            "label": _("ZWG Balance"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "ZWIbeG"
        },
        {
            "fieldname": "bank",
            "label": _("Bank"),
            "fieldtype": "Data",
            "width": 100
        },
        {
            "fieldname": "branch",
            "label": _("Branch"),
            "fieldtype": "Data",
            "width": 120
        },
        {
            "fieldname": "bank_account",
            "label": _("Bank Account"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "doctype",
            "label": _("Module"),
            "fieldtype": "Data",
            "width": 100
        }
    ]

def get_data(filters):
    # Get transactions from all modules
    bdc_data = get_bdc_transactions(filters)
    expense_data = get_expense_transactions(filters)
    ab_data = get_ab_transactions(filters)
    
    # Combine and sort all transactions by date
    all_data = bdc_data + expense_data + ab_data
    all_data.sort(key=lambda x: x['posting_date'])
    
    # Calculate running balances for each currency
    usd_balance = flt(filters.get("usd_opening_balance", 0))
    zwg_balance = flt(filters.get("zwg_opening_balance", 0))
    
    for row in all_data:
        currency = row.get('currency', 'USD')
        
        # Initialize all currency columns
        row['usd_debit'] = 0
        row['usd_credit'] = 0
        row['usd_balance'] = usd_balance
        row['zwg_debit'] = 0
        row['zwg_credit'] = 0
        row['zwg_balance'] = zwg_balance
        
        # Assign amounts to appropriate currency columns
        if currency == 'USD':
            row['usd_debit'] = flt(row.get('debit', 0))
            row['usd_credit'] = flt(row.get('credit', 0))
            usd_balance += flt(row['usd_credit']) - flt(row['usd_debit'])
            row['usd_balance'] = usd_balance
        elif currency == 'ZWIG':
            row['zwg_debit'] = flt(row.get('debit', 0))
            row['zwg_credit'] = flt(row.get('credit', 0))
            zwg_balance += flt(row['zwg_credit']) - flt(row['zwg_debit'])
            row['zwg_balance'] = zwg_balance
        
        # Get bank account number based on bank, branch and currency
        row['bank_account'] = get_bank_account_number(
            row.get('bank'), 
            row.get('branch'), 
            currency
        )
        
        # Remove the original debit/credit/currency fields
        row.pop('debit', None)
        row.pop('credit', None)
        row.pop('currency', None)
    
    # Apply post-query filtering for branch and bank_account
    if filters.get("branch") or filters.get("bank_account"):
        all_data = apply_post_filters(all_data, filters)
    
    return all_data

def apply_post_filters(data, filters):
    """Apply filters that can't be done in SQL due to computed bank_account field"""
    filtered_data = []
    
    branch_filter = filters.get("branch", "").lower()
    account_filter = filters.get("bank_account", "").lower()
    
    for row in data:
        branch_match = True
        account_match = True
        
        # Apply branch filter (partial match)
        if branch_filter:
            row_branch = (row.get('branch') or '').lower()
            if branch_filter not in row_branch:
                branch_match = False
        
        # Apply bank account filter (partial match)
        if account_filter:
            row_account = (row.get('bank_account') or '').lower()
            if account_filter not in row_account:
                account_match = False
        
        if branch_match and account_match:
            filtered_data.append(row)
    
    return filtered_data

def get_bank_account_number(bank, branch, currency):
    """
    Get bank account number based on bank, branch and currency
    """
    if not bank or not branch:
        return ""
     
    try:
        if bank == "CBZ Bank":
            # Get the Bank account numbers directly using get_value
            if currency == "ZWIG":
                zig_account = frappe.db.get_value("Bank", 
                    filters={
                        "parent": branch,
                        "parenttype": "Branch", 
                        "bank": "CBZ"  # or "bank_name": "CBZ" depending on your field name
                    },
                    fieldname="zig_account_number"
                )
                return zig_account or ""
                
            elif currency == "USD":
                usd_account = frappe.db.get_value("Bank", 
                    filters={
                        "parent": branch,
                        "parenttype": "Branch", 
                        "bank": "CBZ"
                    },
                    fieldname="usd_account_number"
                )
                return usd_account or ""
            return ""
        
        elif bank == "ZB Bank":
            # Get user's company or default to Administrator's company
            user_company = frappe.defaults.get_user_default("company")
            if not user_company:
                user_company = frappe.db.get_value("User", "Administrator", "company")
            
            if user_company:
                if currency == "ZWIG":
                    zig_account = frappe.db.get_value("Company Banks", 
                        filters={
                            "parent": user_company,
                            "parenttype": "Company",
                            "bank_name": "ZB"
                        },
                        fieldname="zig_account_number"
                    )
                    return zig_account or ""
                    
                elif currency == "USD":
                    usd_account = frappe.db.get_value("Company Banks", 
                        filters={
                            "parent": user_company,
                            "parenttype": "Company",
                            "bank_name": "ZB"
                        },
                        fieldname="usd_account_number"
                    )
                    return usd_account or ""
            return ""
        
        else:
            return ""
            
    except Exception as e:
        frappe.log_error(f"Error getting bank account for {bank}, {branch}, {currency}: {str(e)}")
        return ""

def get_bdc_transactions(filters):
    conditions = get_conditions(filters, "bdc")
    
    bdc_query = """
        SELECT 
            posting_date,
            reference as reference,
            'BDC Payment' as description,
            0 as debit,
            amount as credit,
            bank,
            branch,
            selling_currency as currency,
            'BDC' as doctype
        FROM `tabBDC Mode of Payment`
        WHERE docstatus = 1 
        AND mode_of_payment = 'Bank Transfer'
        {conditions}
    """.format(conditions=conditions)
    
    return frappe.db.sql(bdc_query, filters, as_dict=1)

def get_expense_transactions(filters):
    conditions = get_conditions(filters, "expense")
    
    expense_query = """
        SELECT 
            expense_date as posting_date,
            name as reference,
            'Expense Payment' as description,
            expense_amount as debit,
            0 as credit,
            bank,
            branch,
            currency,
            'Expense' as doctype
        FROM `tabExpense Management`
        WHERE docstatus = 1 
        AND mode_of_payment = 'Bank Transfer'
        {conditions}
    """.format(conditions=conditions)
    
    return frappe.db.sql(expense_query, filters, as_dict=1)

def get_ab_transactions(filters):
    conditions = get_conditions(filters, "ab")
    
    ab_query = """
        SELECT 
            posting_date,
            name as reference,
            service as description,
            CASE 
                -- Outflow: CBZ Bank/ZB Bank WITH reference_number
                WHEN (service IN ('CBZ Bank', 'ZB Bank', 'CRZ Bank') 
                      AND reference_number IS NOT NULL 
                      AND reference_number != '') THEN amount
                ELSE 0 
            END as debit,
            CASE 
                -- Inflow: Service payments OR CBZ Bank/ZB Bank WITHOUT reference_number
                WHEN (service LIKE '%%ZESA%%' OR 
                     service LIKE '%%DSTV%%' OR 
                     service LIKE '%%School Fees%%' OR
                     (service IN ('CBZ Bank', 'ZB Bank', 'CRZ Bank') 
                      AND (reference_number IS NULL OR reference_number = ''))
                ) THEN amount
                ELSE 0 
            END as credit,
            CASE 
                WHEN service LIKE '%%ZB%%' THEN 'ZB Bank'
                WHEN service LIKE '%%CBZ%%' THEN 'CBZ Bank'
                WHEN service LIKE '%%CRZ%%' THEN 'CRZ Bank'
                ELSE 'Unknown Bank'
            END as bank,
            branch,
            currency,
            'AB Transaction' as doctype
        FROM `tabAB Transaction`
        WHERE docstatus = 1 
        {conditions}
    """.format(conditions=conditions)
    
    return frappe.db.sql(ab_query, filters, as_dict=1)

def get_conditions(filters, module):
    conditions = []
    
    if filters.get("bank"):
        if module == "ab":
            conditions.append("service LIKE CONCAT('%%', %(bank)s, '%%')")
        else:
            conditions.append("bank = %(bank)s")
    
    # Note: Branch filter is now applied in post-processing due to computed bank_account field
    # if filters.get("branch"):
    #     conditions.append("branch = %(branch)s")
    
    if filters.get("from_date"):
        if module == "bdc":
            conditions.append("posting_date >= %(from_date)s")
        elif module == "expense":
            conditions.append("expense_date >= %(from_date)s")
        else:
            conditions.append("posting_date >= %(from_date)s")
    
    if filters.get("to_date"):
        if module == "bdc":
            conditions.append("posting_date <= %(to_date)s")
        elif module == "expense":
            conditions.append("expense_date <= %(to_date)s")
        else:
            conditions.append("posting_date <= %(to_date)s")
    
    if filters.get("currency"):
        if module == "bdc":
            conditions.append("selling_currency = %(currency)s")
        else:
            conditions.append("currency = %(currency)s")
    
    if filters.get("reference"):
        conditions.append("LOWER(name) LIKE LOWER(%(reference)s)")
        filters["reference"] = f"%{filters['reference']}%"
    
    if filters.get("module"):
        if filters.get("module") == "BDC":
            conditions.append("'BDC' = 'BDC'")
        elif filters.get("module") == "Expense":
            conditions.append("'Expense' = 'Expense'")
        elif filters.get("module") == "AB Transaction":
            conditions.append("'AB Transaction' = 'AB Transaction'")
    
    return " AND " + " AND ".join(conditions) if conditions else ""

def get_chart(data):
    if not data:
        return None
        
    # Create charts for both currencies
    usd_balances = [flt(row.get('usd_balance', 0)) for row in data if row.get('usd_balance') is not None]
    zwg_balances = [flt(row.get('zwg_balance', 0)) for row in data if row.get('zwg_balance') is not None]
    
    # Use last 15 entries or all if less
    chart_data = {
        "labels": [f"Txn {i+1}" for i in range(max(len(usd_balances), len(zwg_balances)))],
        "datasets": [
            {
                "name": "USD Balance",
                "values": usd_balances[-15:] if len(usd_balances) > 15 else usd_balances
            },
            {
                "name": "ZWG Balance",
                "values": zwg_balances[-15:] if len(zwg_balances) > 15 else zwg_balances
            }
        ]
    }
    
    return {
        "data": chart_data,
        "type": "line",
        "height": 300
    }

def get_report_summary(data):
    if not data:
        return []
    
    # Calculate totals for each currency
    usd_debits = sum(flt(row.get('usd_debit', 0)) for row in data)
    usd_credits = sum(flt(row.get('usd_credit', 0)) for row in data)
    usd_balance = data[-1].get('usd_balance', 0) if data else 0
    
    zwg_debits = sum(flt(row.get('zwg_debit', 0)) for row in data)
    zwg_credits = sum(flt(row.get('zwg_credit', 0)) for row in data)
    zwg_balance = data[-1].get('zwg_balance', 0) if data else 0
    
    total_transactions = len(data)
    
    # Count transactions by module
    bdc_count = len([row for row in data if row.get('doctype') == 'BDC'])
    expense_count = len([row for row in data if row.get('doctype') == 'Expense'])
    ab_count = len([row for row in data if row.get('doctype') == 'AB Transaction'])
    
    return [
        {
            "value": usd_debits,
            "indicator": "Red",
            "label": _("USD Debits"),
            "datatype": "Currency"
        },
        {
            "value": usd_credits,
            "indicator": "Green",
            "label": _("USD Credits"),
            "datatype": "Currency"
        },
        {
            "value": usd_balance,
            "indicator": "Blue",
            "label": _("USD Balance"),
            "datatype": "Currency"
        },
        {
            "value": zwg_debits,
            "indicator": "Red",
            "label": _("ZWG Debits"),
            "datatype": "Currency"
        },
        {
            "value": zwg_credits,
            "indicator": "Green",
            "label": _("ZWG Credits"),
            "datatype": "Currency"
        },
        {
            "value": zwg_balance,
            "indicator": "Blue",
            "label": _("ZWG Balance"),
            "datatype": "Currency"
        },
        {
            "value": total_transactions,
            "indicator": "Gray",
            "label": _("Total Transactions"),
            "datatype": "Int"
        }
    ]