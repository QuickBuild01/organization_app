# Copyright (c) 2026, sivakumar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.naming import make_autoname


def get_organization_fieldname(doctype):
	"""Return the fieldname on `doctype` that links to Organization, or None.

	A document can only be matched to an Organization Setting record if it
	carries this link, so this is also what the naming hook relies on to
	decide whether a rule can apply at all.
	"""
	for df in frappe.get_meta(doctype).fields:
		if df.fieldtype == "Link" and df.options == "Organization":
			return df.fieldname
	return None


@frappe.whitelist()
def get_organization_linked_doctypes(doctype, txt, searchfield, start, page_len, filters):
	"""Link query for Organization Naming Format Rule.document_type.

	Only offers doctypes that carry a field linking to Organization, since a
	rule on any other doctype could never be matched to an organization at
	naming time.
	"""
	condition = ""
	values = {"start": start, "page_len": page_len, "txt": f"%{txt}%"}
	if txt:
		condition = "AND dt.name LIKE %(txt)s"

	return frappe.db.sql(
		f"""
		SELECT DISTINCT dt.name
		FROM `tabDocType` dt
		INNER JOIN `tabDocField` df ON df.parent = dt.name
		WHERE dt.istable = 0
			AND dt.name NOT IN ('Organization', 'Organization Setting', 'Organization Naming Format Rule')
			AND df.fieldtype = 'Link'
			AND df.options = 'Organization'
			{condition}
		ORDER BY dt.name
		LIMIT %(page_len)s OFFSET %(start)s
		""",
		values,
	)


def apply_organization_naming_rule(doc, method=None):
	"""`autoname` hook, registered for every doctype in hooks.py.

	Overrides a new document's name when the organization it belongs to has
	configured a Naming Format Rule for doc.doctype. Leaves the doctype's own
	naming untouched whenever no organization link, no Organization Setting,
	or no matching rule is found.

	Runs on every single insert across the site, so a failure here must never
	block document creation generally.
	"""
	try:
		if doc.doctype in ("Organization", "Organization Setting", "Organization Naming Format Rule"):
			return

		fieldname = get_organization_fieldname(doc.doctype)
		if not fieldname:
			return

		organization = doc.get(fieldname)
		if not organization:
			return

		settings_name = frappe.db.get_value("Organization Setting", {"organization": organization})
		if not settings_name:
			return

		id_format = frappe.db.get_value(
			"Organization Naming Format Rule",
			{"parent": settings_name, "document_type": doc.doctype},
			"id_format",
		)
		if not id_format:
			return

		doc.name = make_autoname(id_format, doctype=doc.doctype, doc=doc)
	except Exception:
		frappe.log_error(title="Organization naming rule failed")
