# rfi-submittal

Track contractor RFIs and submittals and catch changes hidden in them.

| | |
|---|---|
| **Inputs** | The project's RFI and submittal logs or none yet, the received RFI or submittal, and the review periods from the contract. |
| **Outputs** | Overdue items with days and holder, missing cross-references, status drift, hard flags for possible changes, and drafts that stay within design-intent review. |
| **Checker** | [`tools/validators/rfi_submittal_log.py`](../../tools/validators/rfi_submittal_log.py), read-only, Python standard library only |

Example: `/as:rfi-submittal what is overdue this week?`

See [the skill](SKILL.md) for the procedure and the [construction administration records](../../docs/records/construction.md) for layouts, checks and record ownership. Works in the registers a project already has; nothing is converted.
