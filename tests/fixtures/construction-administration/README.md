# Construction Administration fixtures

Synthetic data for `tests/test-construction-administration.py`. The project, parties, amounts, dates and
activity names are invented for these tests. They describe no real project, firm, contractor or client.

| Folder | Contents |
|---|---|
| `changes/` | A change register in the construction layout, one contractor quote and the changes claimed on a bill |
| `payment/` | A contract Schedule of Values, two consecutive payment applications in USD, and one certificate in EUR written with decimal commas that exercises the optional inputs (retainage cap, another deduction, a tax rate) |
| `schedule/` | A baseline and an update as CSV, plus a small Microsoft Project XML and a Primavera XER export |
| `logs/` | Clean RFI and submittal logs, and versions with the problems the checker reports |
