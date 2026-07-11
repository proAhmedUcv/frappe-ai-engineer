# Server-Side Logic

## Controller Placement

Path:

```text
apps/<app>/<app>/<module>/doctype/<doctype_snake>/<doctype_snake>.py
```

Pattern:

```python
import frappe
from frappe.model.document import Document


class ServiceRequest(Document):
    def validate(self):
        self.validate_status()

    def validate_status(self):
        if self.status == "Closed" and not self.resolution:
            frappe.throw("Resolution is required before closing.")
```

## Lifecycle Methods

Use the narrowest lifecycle hook:

| Need | Method |
| --- | --- |
| Validate data before write | `validate` |
| Set defaults before first insert | `before_insert` |
| Act after insert | `after_insert` |
| Act before every save | `before_save` |
| Act after database update | `on_update` |
| Validate before submit | `before_submit` |
| Act on submit | `on_submit` |
| Act on cancel | `on_cancel` |
| Clean linked resources before delete | `on_trash` |

## Good Controller Rules

- Keep invariants in controller methods, not only client scripts.
- Use `frappe.throw` for user-facing validation failures.
- Avoid `self.save()` inside lifecycle methods unless you fully understand recursion risk.
- Avoid `frappe.db.set_value` for business state transitions that need validation.
- Use explicit helper methods when validation gets complex.
- For submitted documents, respect `docstatus` behavior instead of silently editing records.

## Hooks

Use `hooks.py` for cross-cutting registration:

```python
doc_events = {
    "Service Request": {
        "on_update": "custom_app.support.events.handle_service_request_update"
    }
}
```

Prefer controller methods when the logic belongs to one DocType. Prefer hooks when:

- The DocType is owned by another app.
- Multiple apps need to attach behavior.
- The behavior is integration-like rather than core document logic.

## Permissions

Permission logic can live in:

- DocType permissions for role-level CRUD.
- `has_permission` for document-level decisions.
- `permission_query_conditions` for list/report filtering.
- API methods for explicit endpoint checks.

Never rely on client-side visibility as security.
