// Copyright (c) 2026, sivakumar and contributors
// For license information, please see license.txt

frappe.ui.form.on("Organization Settings", {
	refresh: function (frm) {
		frm.set_query("document_type", "naming_format_rules", function () {
			return {
				query: "organization_app.utils.naming.get_organization_linked_doctypes",
			};
		});
	},
});
