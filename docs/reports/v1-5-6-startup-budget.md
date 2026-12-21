# 1.5.6 startup description budget

Measured with `scripts/audit-skill-context.sh`, which reports UTF-8 byte lengths and estimates tokens by rounding each description up to one token per four characters. All current descriptions are ASCII, so byte and character counts agree.

| Metric | Before (1.5.5) | After (1.5.6 Workstream A) | 1.5.6 with Construction Administration | Integrated 1.5.6 (A + B + C) |
|---|---:|---:|---:|---:|
| Skills | 69 | 62 | 66 | 67 |
| Description characters | 16,629 | 8,883 | 9,445 | 9,580 |
| Estimated description tokens | 4,185 | 2,243 | 2,385 | 2,419 |
| Average characters per skill | 241.00 | 143.27 | 143.11 | 142.99 |

The Construction Administration column adds the four Construction Administration skills (`change-order`, `payment-certificate`, `schedule-audit`, `rfi-submittal`), whose descriptions are 139, 142, 142 and 139 characters: 562 characters in total. The integrated column adds `connect-mcp` at 135 characters and 34 estimated tokens, bringing the catalog to 67 skills across 10 clusters.

Seven deprecated commands and their discovery entries were removed. Active help references and their hash manifest moved to `skills/start/`; the image-resizing helper had no remaining active consumer and was removed with its standalone contract. Existing dated audit reports and execution receipts remain historical evidence.

Descriptions retain positive task routing and exclusions for adjacent skills, including workplace versus code occupancy, EPD search/extraction/comparison/specification, product evidence versus adoption, and NYC base zoning versus relief. Skill bodies remain the authority for execution.

The review follow-up restores explicit beginner host-learning, countable FF&E/luminaire, start/help and research-landscape routing cues. The longest description is 159 characters. The unused geographic rendering profile was removed; schema, implementation and active declarations must now expose the same profiles.

`tests/test-context-audit.sh` uses the audit output to enforce a 12,000-character total and 220-character individual cap in CI. `tests/test-context-budget.sh` checks both exact boundaries and rejects a 221-character description and a 12,001-character total through the same audit. The integrated total is 9,580 characters, 2,420 below the cap; it leaves 420 characters below 10,000, enough for two additional descriptions of 150 characters each. YAML parsing fixtures and locale comparisons remain in the context audit suite.
