# change-order

Review contractor change quotes and keep the construction change register.

| | |
|---|---|
| **Inputs** | A contractor quote (PCO or COR) with its backup, the project's change register or none yet, and optionally the changes listed on a contractor bill. |
| **Outputs** | Recomputed quote with every difference, a register row with approval evidence, per-currency totals, and a hard flag on any billed change without a recorded approval. |
| **Checker** | [`tools/validators/change_orders.py`](../../tools/validators/change_orders.py), read-only, Python standard library only |

Example: `/as:change-order review the contractor's quote for PCO-014`

See [the skill](SKILL.md) for the procedure and the [construction administration records](../../docs/records/construction.md) for layouts, checks and record ownership. Works in the registers a project already has; nothing is converted.
