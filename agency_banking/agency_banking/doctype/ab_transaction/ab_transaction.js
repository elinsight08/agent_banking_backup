// Copyright (c) 2025, tafadzwa barwa and contributors
// For license information, please see license.txt

frappe.ui.form.on("AB Transaction", {
	  refresh(frm) {
        handle_field_visibility(frm);

        if (frm.is_new() && !frm.doc.posting_date) {
            frm.set_value('posting_date', frappe.datetime.get_today());
        }

		frm.add_custom_button(__("Reverse Transaction"), function() {
			frappe.confirm(
				__("Are you sure you want to reverse this transaction?"),
				function() {
					// User confirmed
					frappe.call({
						method: 'agency_banking.agency_banking.doctype.ab_transaction.ab_transaction.reverse_transactions',
						args: {
							docname: docname
						},
						freeze: true,
						callback: (r) => {
							frappe.msgprint({
								title: __("Request Sent"),
								message: __("Your request for reversal transaction has been sent successfully. We will notify you once it is processed."),
								indicator: 'green'
							});
							// Refresh dashboard after request
							setTimeout(() => updateDashboardData(), 2000);
						}
					});
				},
				function() {
					// User canceled
					frappe.show_alert({
						message: __('Your request for reversal transaction has been canceled.'),
						indicator: 'red'
					}, 5);
				}
			);
		}).addClass('btn btn-danger');
    },

    hidden_service(frm) {
        handle_field_visibility(frm);
    }


});

function handle_field_visibility(frm) {
    const hideFieldsForServices = ['World Remit', 'Ria', 'MamaMoney', 'DSTV'];
    const ecocashServices = ['Ecocash', 'ZESA', 'InnBucks', 'Omari', 'CBZ Bank', 'Steward Remit', 'ZB Bank'];
    const schoolFeesServices = ['School Fees'];

    // First hide all special fields by default
    frm.toggle_display('phone_number', false);
    frm.toggle_display('meter_number', false);
    frm.toggle_display('collageschool', false);
    frm.toggle_display('reference_number', false);

    if (hideFieldsForServices.includes(frm.doc.hidden_service)) {
        // Hide both fields for these services

		frm.toggle_display('bank_transaction_type', false);
		frm.toggle_reqd('bank_transaction_type', false);
        frm.toggle_display('region', false);
		frm.toggle_reqd('meter_number', false);

        // frm.toggle_reqd('transaction_type', false);
        // frm.toggle_reqd('region', false);

    } else if (ecocashServices.includes(frm.doc.hidden_service)) {
        // Show transaction_type, hide region for these services

        frm.toggle_display('region', false);
        frm.toggle_reqd('region', false);
		frm.toggle_display('bank_transaction_type', false);
		frm.toggle_display('collageschool', false);
		frm.toggle_reqd('collageschool', false);
		frm.toggle_reqd('meter_number', false);

        // Show specific fields based on service
        if (frm.doc.hidden_service === 'Ecocash') {
            frm.toggle_display('phone_number', true);
            frm.toggle_reqd('phone_number', true);
        } else if (frm.doc.hidden_service === 'ZESA') {
            frm.toggle_display('meter_number', true);
            frm.toggle_reqd('meter_number', true);
			frm.toggle_display('bank_transaction_type', false);
        } else if (frm.doc.hidden_service === 'CBZ Bank') {
            frm.toggle_display('reference_number', false);
            frm.toggle_reqd('reference_number', false);
			frm.toggle_display('bank_transaction_type', true);
			frm.toggle_reqd('bank_transaction_type', true);
		} else if (frm.doc.hidden_service === 'ZB Bank') {
			frm.toggle_display('bank_transaction_type', false);
			frm.toggle_reqd('bank_transaction_type', false);
			frm.toggle_reqd('meter_number', false);
            frm.toggle_reqd('reference_number', false);


        } else{
			frm.toggle_reqd('meter_number', false);
        }

    } else if (schoolFeesServices.includes(frm.doc.hidden_service)) {
        // Handle School Fees separately
		frm.toggle_display('bank_transaction_type', false);
		frm.toggle_reqd('bank_transaction_type', false);
        frm.toggle_display('region', false);
        frm.toggle_display('collageschool', true);
		frm.toggle_reqd('meter_number', false);

        // frm.toggle_reqd('transaction_type', false);
        frm.toggle_reqd('region', false);
        frm.toggle_reqd('collageschool', true);

    } else {
        // Show both fields for all other services
        frm.toggle_display('region', true);
        // frm.toggle_reqd('transaction_type', true);
        frm.toggle_reqd('region', true);
    }
}
