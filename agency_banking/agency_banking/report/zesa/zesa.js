// Copyright (c) 2025, tafadzwa barwa and contributors
// For license information, please see license.txt

frappe.query_reports["Zesa"] = {
	  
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
        // {
        //     "fieldname": "customer_name",
        //     "label": __("Customer"),
        //     "fieldtype": "Link",
        //     "options": "Customer",
        //     "width": "80px"
        // },
        {
            "fieldname": "branch",
            "label": __("Branch"),
            "fieldtype": "Link",
            "options": "Branch",
            "width": "80px"
        },
        {
            "fieldname": "till",
            "label": __("Till"),
            "fieldtype": "Link",
            "options": "Till",
            "width": "100px",
             
        },
        // {
        //     "fieldname": "meter_number",
        //     "label": __("Meter Number"),
        //     "fieldtype": "Data",
        //     "width": "100px"
        // },
        {
            "fieldname": "service",
            "label": __("Service"),
            "fieldtype": "Select",
            "options": "\nZESA - CBZ\nZESA - ZB",
            "width": "100px"
        },
        {
            "fieldname": "currency",
            "label": __("Currency"),
            "fieldtype": "Select",
            "options": "\nUSD\nZWIG",
            "width": "80px"
        }
    ],

    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        
        // Highlight total row
        if (data && data.is_total) {
            value = `<span style="font-weight: bold; border-top: 2px solid #333;">${value}</span>`;
        }
        
        return value;
    },

    "get_datatable_options": function(options) {
        options.footerRow = true;
        options.footerRowFormatter = function(data) {
            return [
                "<strong>Totals:</strong>",
                "",
                "",
                "",
                "",
                data.total_amount_usd || 0,
                data.total_income_usd || 0,
                data.total_amount_zwg || 0,
                data.total_income_zwg || 0
            ];
        };
        return options;
    },

    "onload": function(report) {
        // Add export button
        // report.page.add_inner_button(__("Export to Excel"), function() {
        //     var filters = report.get_values();
            
        //     // Open report in new tab with filters for export
        //     var url = frappe.urllib.get_full_url(
        //         '/api/method/your_app.your_module.report.zesa_transaction_report.zesa_transaction_report.export_excel?' +
        //         $.param(filters)
        //     );
        //     window.open(url, '_blank');
        // });
    }
};