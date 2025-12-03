import frappe
from frappe import _
from frappe.utils import flt, getdate

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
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
        # USD Columns Only
        {
            "fieldname": "usd_debit",
            "label": _("Debit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "usd_credit", 
            "label": _("Credit"),
            "fieldtype": "Currency",
            "width": 120,
            "options": "USD"
        },
        {
            "fieldname": "usd_balance",
            "label": _("Balance"),
            "fieldtype": "Currency", 
            "width": 120,
            "options": "USD"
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
    # Set currency filter to USD only
    filters['currency'] = 'USD'
    
    # Get transactions from all modules
    bdc_data = get_bdc_transactions(filters)
    expense_data = get_expense_transactions(filters)
    ab_data = get_ab_transactions(filters)
    
    # Combine and sort all transactions by date
    all_data = bdc_data + expense_data + ab_data
    all_data.sort(key=lambda x: x['posting_date'])
    
    # Calculate running balance for USD only
    usd_balance = flt(filters.get("usd_opening_balance", 0))
    
    for row in all_data:
        # Initialize USD columns
        row['usd_debit'] = 0
        row['usd_credit'] = 0
        row['usd_balance'] = usd_balance
        
        # Assign amounts to USD columns
        row['usd_debit'] = flt(row.get('debit', 0))
        row['usd_credit'] = flt(row.get('credit', 0))
        usd_balance += flt(row['usd_credit']) - flt(row['usd_debit'])
        row['usd_balance'] = usd_balance
        
        # Get bank account number based on bank, branch and currency
        row['bank_account'] = get_bank_account_number(
            row.get('bank'), 
            row.get('branch'), 
            'USD'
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
            usd_account = frappe.db.get_value("Bank", 
                filters={
                    "parent": branch,
                    "parenttype": "Branch", 
                    "bank_name": "CBZ"
                },
                fieldname="usd_account_number"  
            )
             
            return usd_account or ""
        
        elif bank == "ZB Bank":
            user_company = frappe.defaults.get_user_default("company")
            if not user_company:
                user_company = frappe.db.get_value("User", "Administrator", "company")
            
            if user_company:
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
        AND selling_currency = 'USD'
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
        AND currency = 'USD'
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
                WHEN (service IN ('CBZ Bank', 'ZB Bank', 'CRZ Bank') 
                      AND reference_number IS NOT NULL 
                      AND reference_number != '') THEN amount
                ELSE 0 
            END as debit,
            CASE 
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
        AND currency = 'USD'
        {conditions}
    """.format(conditions=conditions)
    
    return frappe.db.sql(ab_query, filters, as_dict=1)

def get_conditions(filters, module):
    conditions = []
    
    if filters.get("bank"):
        if module == "ab":
            # For AB Transactions, check if service contains the bank name
            # FIXED: Escaped % characters by doubling them to %%
            if filters.get("bank") == "CBZ Bank":
                conditions.append("(service LIKE '%%CBZ%%' OR service = 'CBZ Bank')")
            elif filters.get("bank") == "ZB Bank":
                conditions.append("(service LIKE '%%ZB%%' OR service = 'ZB Bank')")
        else:
            # For BDC and Expense, direct bank match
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
    
    return " AND " + " AND ".join(conditions) if conditions else ""

def get_report_summary(data):
    if not data:
        return []
    
    # Calculate totals for USD only
    usd_debits = sum(flt(row.get('usd_debit', 0)) for row in data)
    usd_credits = sum(flt(row.get('usd_credit', 0)) for row in data)
    usd_balance = data[-1].get('usd_balance', 0) if data else 0
    
    total_transactions = len(data)
    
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
            "value": total_transactions,
            "indicator": "Gray",
            "label": _("Total Transactions"),
            "datatype": "Int"
        }
    ]