# Copyright (c) 2026, Frappe and contributors
# For license information, please see license.txt

import frappe


def has_wiki_document_permission(doc, ptype, user=None):
	"""
	Custom permission check for Wiki Document based on custom_reader_role and custom_editor_role.
	
	Only applies custom logic if roles are set, otherwise falls back to default permissions.
	
	Args:
		doc: Wiki Document instance or document name
		ptype: Permission type ('read', 'write', 'create', 'delete', etc.)
		user: User to check permissions for (defaults to current user)
	
	Returns:
		True if user has permission, False if denied, None to fall back to default
	"""
	if not user:
		user = frappe.session.user
	
	# Get the document if we have a name
	if isinstance(doc, str):
		doc = frappe.get_cached_doc("Wiki Document", doc)
	
	# Get custom roles from the document
	reader_role = doc.get("custom_reader_role")
	editor_role = doc.get("custom_editor_role")
	
	# If no custom roles are set, fall back to default permissions
	if not reader_role and not editor_role:
		return None
	
	# Custom roles are set, apply custom logic
	user_roles = frappe.get_roles(user)
	
	# Administrator and System Manager always have access
	if "System Manager" in user_roles or user == "Administrator":
		return True
	
	# Wiki Manager always has access
	if "Wiki Manager" in user_roles:
		return True
	
	# Check based on permission type
	if ptype in ("read", "print", "email", "export", "report"):
		# Read permissions: allowed if user has reader_role OR editor_role
		if reader_role and reader_role in user_roles:
			return True
		if editor_role and editor_role in user_roles:
			return True
		
		# User doesn't have required roles, deny access
		return False
	
	elif ptype in ("write", "create", "delete", "submit", "cancel", "amend"):
		# Write permissions: only allowed if user has editor_role
		if editor_role and editor_role in user_roles:
			return True
		
		# User doesn't have editor role, deny access
		return False
	
	# For other permission types, fall back to default
	return None


def get_wiki_document_permission_query_conditions(user=None):
	"""
	Return SQL conditions to filter Wiki Documents based on custom roles.
	This is used in list views and queries to hide documents user can't access.
	
	Documents without custom roles set will use default Frappe permissions.
	Documents with custom roles will only show if user has the appropriate role.
	"""
	if not user:
		user = frappe.session.user
	
	user_roles = frappe.get_roles(user)
	
	# Administrator and System Manager can see all
	if "System Manager" in user_roles or user == "Administrator":
		return ""
	
	# Wiki Manager can see all
	if "Wiki Manager" in user_roles:
		return ""
	
	# Build conditions:
	# Show documents where:
	# 1. No custom roles are set (both NULL)
	# 2. OR user has the reader role
	# 3. OR user has the editor role
	conditions = []
	
	# Documents without custom roles (fall back to default permissions)
	conditions.append(
		"(`tabWiki Document`.`custom_reader_role` IS NULL AND `tabWiki Document`.`custom_editor_role` IS NULL)"
	)
	
	# Documents where user has reader or editor role
	for role in user_roles:
		role_escaped = frappe.db.escape(role)
		conditions.append(
			f"(`tabWiki Document`.`custom_reader_role` = {role_escaped})"
		)
		conditions.append(
			f"(`tabWiki Document`.`custom_editor_role` = {role_escaped})"
		)
	
	return "(" + " OR ".join(conditions) + ")"


def has_wiki_sidebar_permission(doc, ptype, user=None):
	"""
	Custom permission check for Wiki Sidebar.
	Wiki Sidebar inherits permissions from the parent document/table it belongs to.
	
	Since Wiki Sidebar is a child table (istable=1), permissions are typically
	controlled by the parent doctype. We return None to use default behavior.
	"""
	# Let Frappe handle child table permissions through parent
	return None


def get_wiki_sidebar_permission_query_conditions(user=None):
	"""
	Return SQL conditions to filter Wiki Sidebars.
	Since it's a child table, let Frappe handle default filtering.
	"""
	# Let Frappe handle child table permissions
	return ""
