# Testing And Debugging

Test base-class names, runner options, and cleanup behavior are version-sensitive. Use [`testing.md`](./testing.md) for the v15/v16 evidence and execute database tests only on a verified isolated site.

## Test Classes

For the inspected Frappe v16 API, use its database integration base class; use the target release's documented class on other lines:

```python
import frappe
from frappe.tests import IntegrationTestCase


class TestServiceRequest(IntegrationTestCase):
    def test_creates_open_request(self):
        doc = frappe.get_doc({
            "doctype": "Service Request",
            "subject": "Need support",
            "status": "Open",
        }).insert()
        self.assertEqual(doc.status, "Open")


```

For pure helpers, use the target release's documented unit-test base or Python's standard `unittest`; do not assume a Frappe test helper is available across releases.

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

Database-backed commands require a verified isolated test site. Do not infer isolation from a site's name. See [testing.md](./testing.md) and [operations-safety.md](./operations-safety.md).

```bash
bench --site <isolated-test-site> run-tests --app <app>
bench --site <isolated-test-site> run-tests --doctype "Service Request"
bench --site <isolated-test-site> run-tests --module <dotted.test.module>
```

Verify options using the installed runner help/source. Capture the exit status and confirm that tests actually executed; runner flags can make a command return before running tests.

## Migration Debugging

If DocType changes are not visible, first inspect source paths, app installation, installed version, and migration logs. A migration may be needed, but it applies patches/data changes and is not an automatic debugging step. Run only on an explicitly selected, authorized site.

If a DocType is missing:

- Confirm app is installed on the explicitly selected site.
- Confirm module name in JSON matches a valid module.
- Confirm JSON path matches DocType snake_case folder.
- Review the first traceback. If migration is required, establish target/environment and authorization first.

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
| Test data persists | Test setup/module commits, explicit commits, fixtures, external side effects, or an unsuitable test environment; inspect the target runner/base-class cleanup behavior |
