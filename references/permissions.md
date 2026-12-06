# Permissions

## DocType-level permissions

Define in the DocType JSON under `permissions`:

```json
{
    "permissions": [
        {
            "role": "System Manager",
            "read": 1, "write": 1, "create": 1, "delete": 1, "submit": 0, "cancel": 0
        },
        {
            "role": "Expense User",
            "read": 1, "write": 1, "create": 1, "delete": 0
        }
    ]
}
```

Permission levels: `read`, `write`, `create`, `delete`, `submit`, `cancel`, `amend`, `print`, `email`, `share`, `export`, `import`, `report`.

## Custom roles

Create a Role DocType JSON:
```json
{
    "name": "Expense User",
    "doctype": "Role",
    "desk_access": 1,
    "is_custom": 0
}
```

Place at: `apps/<app>/<app>/<module>/role/expense_user/expense_user.json`

Or use fixtures in `hooks.py`:
```python
fixtures = [
    {"dt": "Role", "filters": [["name", "in", ["Expense User", "Expense Manager"]]]}
]
```

## Programmatic permission checks

```python
# Check if current user has permission
frappe.has_permission("Expense", "read")
frappe.has_permission("Expense", "write", doc="EXP-0001")

# Throw if no permission
frappe.has_permission("Expense", "write", throw=True)

# Check for specific user
frappe.has_permission("Expense", "read", user="john@example.com")
```

## Permission hooks and controller overrides

`has_permission` as a `Document` controller method is an override point, not an additive hook. A custom override that returns `True` on a business condition can bypass normal role, owner, and document permission checks. Preserve standard permission composition (usually by calling `super().has_permission(...)`) and add a narrow restriction only when the intended semantics are clear. Test both allowed and denied paths, including users who otherwise lack the DocType permission.

The `has_permission` hook configured in `hooks.py` is distinct from the controller override. Its return semantics changed between inspected snapshots: Frappe v15.117.0 selects the first non-`None` result, so `True` can prevent later hooks from running; Frappe v16.60.2 denies on a falsy result, including `None`. Do not treat one return value as neutral across versions or across multiple registered hooks. Prefer one app-owned hook that composes its conditions explicitly, verify hook order/version, and test interactions with role/User Permission and share-based access. These pinned snapshots are evidence, not a full compatibility certification.

Permission query conditions filter list queries; they do not replace document-level checks. Reports, custom APIs, direct Query Builder queries, exports, and background jobs need their own reviewed authorization behavior. Field-level permission checks may also be relevant after document access.

## Bypassing permissions

```python
# Insert without permission checks
doc.insert(ignore_permissions=True)

# flags approach
doc.flags.ignore_permissions = True
doc.save()

```

Permission bypass can be legitimate in trusted internal workflows, patches, or explicitly authorized administrative actions; it is not inherently restricted to background jobs. Keep it narrow, document the trusted caller, validate inputs, and do not let an untrusted caller choose the bypass. User-facing APIs must perform explicit authorization before any bypassed access. For document reads, `frappe.get_doc` does not universally enforce read permission; call `doc.check_permission("read")` when needed.

## User-based filtering (owner permissions)

Add `"if_owner": 1` to a permission rule to restrict users to their own documents:
```json
{
    "role": "Expense User",
    "read": 1, "write": 1,
    "if_owner": 1
}
```

## Controller override example

```python
class Expense(Document):
    def has_permission(self, permtype="read", *, debug=False, user=None):
        user = user or frappe.session.user
        standard_permission = super().has_permission(permtype, debug=debug, user=user)
        if not standard_permission:
            return False
        if permtype == "read" and self.department != get_user_department(user):
            return False
        return standard_permission
```

Use this only when the extra condition is meant to further restrict the standard decision. A business rule that grants additional access requires a deliberate design and tests proving it cannot bypass required role, ownership, sharing, and document rules. Preserve the controller method's supported keyword/default signature for the target release; the example reflects the inspected v15/v16 public override contract.

## Row-level filtering on list views (`get_query_conditions`)

To restrict which records appear in list views and `get_list` calls, define `permission_query_conditions` in `hooks.py`:

```python
# hooks.py
permission_query_conditions = {
    "Expense": "myapp.permissions.expense_query_conditions",
}
```

```python
# myapp/permissions.py
import frappe

def expense_query_conditions(user=None):
    if not user:
        user = frappe.session.user
    if "Expense Manager" in frappe.get_roles(user):
        return ""  # no restriction
    return f"`tabExpense`.`owner` = {frappe.db.escape(user)}"
```

Return a SQL WHERE clause fragment (string), or `""` only when the caller is intentionally unrestricted. To deny all rows, return a valid false predicate such as `` `tabExpense`.`name` = '' ``; do not assume a Boolean return is accepted by the query builder.

Pair list filtering with the appropriate document-level authorization, but do not assume one hook covers APIs, reports, exports, or field-level access. Query-condition hooks may use SQL fragments; parameterize or safely escape values, and avoid returning an unrestricted condition unless the user is intentionally authorized to see every row.
