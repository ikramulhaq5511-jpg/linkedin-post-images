# LinkedIn accounting system v2 (ikramulhaq-accountant)

Two posts a week, with research and analytics every day. This applies to Ikram Ul Haq's personal LinkedIn profile only. The NOORIX workflows in this repo (`images/noorix/`, `.github/workflows/noorix.yml`, `assets/noorix-products/`) are separate and must not be touched.

Set up on 30 Dec 2026. Configuration, the performance database, research notes, weekly reports and the backup of the old daily task are kept privately in the owner's Google Drive, not in this public repo.

## What runs

One scheduled task runs every day at 06:20 Dubai:

| Day | Analytics snapshot | Research note | Post |
|---|---|---|---|
| Mon | yes | yes | Monday post (interview / Q&A / career) scheduled for the Monday slot |
| Tue-Thu, Sat | yes | yes | none |
| Fri | yes | yes | Friday post (challenge / journal entries / VAT / Excel / ERP / PDF carousel) scheduled for the Friday slot |
| Sun | yes | yes | none; weekly report written |

The cap is two posts per Monday-to-Sunday week. Nothing is ever posted on other days without the owner's explicit approval in a conversation.

## What is in this public repo

| Path | Purpose |
|---|---|
| `images/accounting/YYYY-MM-DD-<slug>.png` / `.pdf` | Post assets (PDF carousels also get a `-cover.png`) |
| `images/accounting/samples/` | The two approved-for-review samples of 30 Dec 2026 |
| `tools/lint_caption.py` | Caption checks: length, hashtag count, banned AI patterns and generic calls to action |
| `tools/templates/` | Reference HTML/Playwright builders for the brand layouts |
| `post-log.md` | Public log of published posts (date, topic, file) |
