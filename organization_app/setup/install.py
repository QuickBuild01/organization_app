import json
import os

import frappe

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

MASTER_FILES = {
	"Organization Type": "organization_type.json",
	"Organization Industry": "industry.json",
	"Organization Category": "organization_category.json",
	"Organization Designation": "designation.json",
	"Organization Address Type": "address_type.json",
	"Organization Social Media Platform": "social_media_platform.json",
	"Organization Document Type": "document_type.json",
}


def setup_master_data():
	for doctype, filename in MASTER_FILES.items():
		with open(os.path.join(DATA_DIR, filename)) as f:
			titles = json.load(f)

		for title in titles:
			if frappe.db.exists(doctype, title):
				continue
			frappe.get_doc({"doctype": doctype, "title": title}).insert(ignore_permissions=True)
			print(f"[organization_app setup] {doctype}: '{title}' added")

	frappe.db.commit()
