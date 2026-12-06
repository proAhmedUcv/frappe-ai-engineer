# Testing

Framework test APIs and runner options vary by release. Inspect the installed source and command help. Never treat a test site as safe based only on its name. Follow [`operations-safety.md`](./operations-safety.md) before executing database-backed tests.

## Test organization and base classes

Tests commonly live alongside DocTypes or in an app `tests/` package, following the repository's discovery conventions. Use the base class provided by the target Frappe version: the inspected v15.117.0 source provides `FrappeTestCase`; the inspected v16.60.2 source provides `IntegrationTestCase`. Pure logic can use an appropriate standard-library test case or the target release's supported unit-test base. Do not assume a class import is portable across major releases without checking.

Example for the inspected v16 API:

```python
import frappe
from frappe.tests import IntegrationTestCase

class TestExpense(IntegrationTestCase):
    def test_expense_creation(self):
        doc = frappe.get_doc({"doctype": "Expense", "title": "Test", "amount": 100})
        doc.insert()
        self.assertEqual(doc.amount, 100)
```

Use test records/setUp only when needed and follow the target base class's setup and cleanup contract. Test data may be committed at module/class setup boundaries; explicit commits, fixtures, external side effects, and runner behavior can outlive an individual test method. Do not promise that each method runs in a transaction that automatically rolls back or that cleanup is unnecessary.

## Isolated test environment

Database-backed tests can modify or truncate test records and may commit setup data. Use a dedicated disposable test site/database with the required app/version and no production data. Confirm its isolation independently; a `-test` suffix does not prove safety. Do not execute tests if the target cannot be verified as isolated.

Test-site creation and app installation are mutations. When authorized, use the installed Bench's supported prompts and commands; never use reusable passwords:

```bash
bench new-site <disposable-test-site>
bench --site <disposable-test-site> install-app <app-name>
```

## Test runner commands

Confirm options with the installed `bench --help` or Frappe command source. The following forms are supported in the inspected v15/v16 runner snapshots, but exact selection behavior and exit status can vary:

```bash
bench --site <isolated-test-site> run-tests --app <app-name>
bench --site <isolated-test-site> run-tests --doctype "Expense"
bench --site <isolated-test-site> run-tests --module <dotted.test.module>
```

Do not add unverified flags or infer that command launch means tests ran. In the inspected Frappe v16.60.2 runner, `--skip-test-records` exits before test execution; avoid this option. Some runner behavior depends on `CI`, `allow_tests`, and selection scope, so capture output and exit status and confirm a nonzero test count when meaningful.

## Reporting test evidence

Report framework/app revisions, site isolation evidence, exact command, output and exit status, tests selected/executed, cleanup/commit behavior, and failures. Distinguish source review and static checks from database-backed runtime tests. Never claim a skipped or unexecuted suite passed.
