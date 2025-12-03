// Copyright (c) 2025, tafadzwa barwa and contributors
// For license information, please see license.txt

frappe.query_reports["ZWIG Bank Statement"] = {
	 
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.month_start(),
            "reqd": 1,
            "width": "80px"
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.month_end(),
            "reqd": 1,
            "width": "80px"
        },
        {
            "fieldname": "bank",
            "label": __("Bank"),
            "fieldtype": "Select",
            "options": ["", "CBZ Bank", "ZB Bank"],
            "default": "",
            "width": "80px"
        },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Data",
            "default": "",
            "width": "80px"
        },
        {
            "fieldname": "bank_account",
            "label": __("Bank Account"),
            "fieldtype": "Data",
            "default": "",
            "width": "120px"
        },
        {
            "fieldname": "reference",
            "label": __("Transaction ID"),
            "fieldtype": "Data",
            "width": "120px"
        }
    ],
    
    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        
        if (column.fieldname == "zwg_credit" && data && data.zwg_credit > 0) {
            value = "<span style='color: green;'>" + value + "</span>";
        }
        
        if (column.fieldname == "zwg_balance" && data) {
            if (data.zwg_balance < 0) {
                value = "<span style='color: red;'>" + value + "</span>";
            } else if (data.zwg_balance > 0) {
                value = "<span style='color: green;'>" + value + "</span>";
            }
        }
        
        return value;
    }
};