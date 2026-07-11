# Testing And Debugging

## Test Classes

Use Frappe test base classes:

```python
import frappe
from frappe.tests import IntegrationTestCase, UnitTestCase


class TestServiceRequest(IntegrationTestCase):
    def test_creates_open_request(self):
        doc = frappe.get_doc({
            "doctype": "Service Request",
            "subject": "Need support",
            "status": "Open",
        }).insert()
        self.assertEqual(doc.status, "Open")


class TestPureHelpers(UnitTestCase):
    def test_slug(self):
        self.assertEqual(make_slug("Hello World"), "hello-world")
```

## Test Location

DocType test:

```text
apps/<app>/<app>/<module>/doctype/<doctype>/test_<doctype>.py
```

Feature test:

```text
apps/<app>/<app>/tests/test_<feature>.py
```

## Test Commands

Use a test site when possible:

```bash
bench --site <test-site> run-tests --app <app>
bench --site <test-site> run-tests --doctype "Service Request"
bench --site <test-site> run-tests --module custom_app.support.doctype.service_request.test_service_request
```

## Migration Debugging

If DocType changes are not visible:

```bash
bench --site <site> migrate
bench --site <site> clear-cache
```

If a DocType is missing:

- Confirm app is installed on the site.
- Confirm module name in JSON matches a valid module.
- Confirm JSON path matches DocType snake_case folder.
- Run migrate again and read the first traceback.

## Debugging Flow

1. Reproduce with the narrowest command or UI path.
2. Read the first traceback cause.
3. Identify request context: web request, background job, patch, test, or console.
4. Check permissions and current user.
5. Check whether schema migration is needed.
6. Patch the root cause.
7. Run the same command again.

## Common Failures

| Symptom | Likely Cause |
| --- | --- |
| DocType not found | App not installed, bad module, migrate not run |
| Unknown column | JSON changed but migrate not run |
| PermissionError | Role, owner, user permissions, or query uses permission-aware API |
| Button works for admin only | Missing whitelisted method permission or role logic |
| Data visible on portal unexpectedly | `get_all`, `ignore_permissions=True`, or guest endpoint leak |
| Test data persists | Test ran on non-test site or used non-transactional side effects |
