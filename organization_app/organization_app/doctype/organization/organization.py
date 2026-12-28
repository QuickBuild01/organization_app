# Copyright (c) 2026, sivakumar and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class Organization(Document):
	def validate(self):
		self.validate_parent_organization()

	def validate_parent_organization(self):
		if not self.parent_organization:
			return

		if self.parent_organization == self.name:
			frappe.throw(_("Organization cannot be its own Parent Organization."))

		ancestor = self.parent_organization
		visited = set()
		while ancestor:
			if ancestor == self.name or ancestor in visited:
				frappe.throw(
					_("Invalid Parent Organization: this would create a circular reference.")
				)
			visited.add(ancestor)
			ancestor = frappe.db.get_value("Organization", ancestor, "parent_organization")
