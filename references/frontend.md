# Frontend

Frappe apps commonly have Desk UI, portal pages, and sometimes Vue/frappe-ui apps. Detect the surface before editing.

## Router

| Surface | Signal | Use |
| --- | --- | --- |
| Desk form/list | `.js` beside a DocType, custom scripts, workspace files | Admin and back-office workflows |
| Portal page | `www/*.html`, optional matching `.py` | Website and authenticated portal pages |
| Vue/frappe-ui | `frontend/`, `vite.config.*`, `src/` | App-like user interfaces |

## Desk Form Script

Path:

```text
apps/<app>/<app>/<module>/doctype/<doctype>/<doctype>.js
```

Pattern:

```javascript
frappe.ui.form.on("Service Request", {
  refresh(frm) {
    if (!frm.is_new() && frm.doc.status !== "Closed") {
      frm.add_custom_button(__("Close"), () => {
        frm.call("close", { resolution: "Resolved" }).then(() => frm.reload_doc());
      });
    }
  },
});
```

Keep security on the server. Client scripts improve UX but do not enforce permissions.

## Portal Page

Typical files:

```text
apps/<app>/<app>/www/service-requests.html
apps/<app>/<app>/www/service-requests.py
```

Context file:

```python
import frappe


def get_context(context):
    context.requests = frappe.db.get_list(
        "Service Request",
        fields=["name", "subject", "status"],
        limit=20,
    )
```

Template:

```html
{% extends "templates/web.html" %}

{% block page_content %}
  <h1>{{ _("Service Requests") }}</h1>
  {% for row in requests %}
    <p>{{ row.subject }} - {{ row.status }}</p>
  {% endfor %}
{% endblock %}
```

Portal pages must not leak data. Use permission-aware queries unless the page is intentionally public.

## Vue And frappe-ui

Use existing app patterns first. Common calls:

```javascript
import { createResource } from "frappe-ui";

const summary = createResource({
  url: "custom_app.api.get_service_summary",
  params: { status: "Open" },
  auto: true,
});
```

For complex frontends:

- Keep API response shapes stable.
- Avoid duplicating server validation in the UI.
- Use loading, empty, error, and permission states.
- Verify production build command used by the app.
