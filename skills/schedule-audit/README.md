# schedule-audit

Audit a contractor schedule update against its baseline.

| | |
|---|---|
| **Inputs** | The baseline and the update as exported: CSV, XLSX, Microsoft Project XML or Primavera XER. |
| **Outputs** | Slip per milestone, critical-path changes, open ends, pinned dates, negative float, date anomalies and out-of-sequence progress, each as a plain question for the OAC meeting. |
| **Checker** | [`tools/validators/schedule_audit.py`](../../tools/validators/schedule_audit.py), read-only, Python standard library only |

Example: `/as:schedule-audit compare the June update with the baseline`

See [the skill](SKILL.md) for the procedure and the [construction administration records](../../docs/records/construction.md) for layouts, checks and record ownership. Works in the registers a project already has; nothing is converted.
