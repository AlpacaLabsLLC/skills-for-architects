# payment-certificate

Verify a contractor payment application and keep the contract cost ledger.

| | |
|---|---|
| **Inputs** | The contract Schedule of Values, the change register, the prior certificate and the current application (AIA G702/G703; US practice). |
| **Outputs** | Recomputed figures next to the stated ones, hard flags for unapproved changes in the claim, the response deadline, and a ledger row once the architect decides. |
| **Checker** | [`tools/validators/payment_certificate.py`](../../tools/validators/payment_certificate.py), read-only, Python standard library only |

Example: `/as:payment-certificate check pay application 4 before I certify`

See [the skill](SKILL.md) for the procedure and the [construction administration records](../../docs/records/construction.md) for layouts, checks and record ownership. Works in the registers a project already has; nothing is converted.
