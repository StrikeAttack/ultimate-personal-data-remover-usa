# Results so far

Counts below were measured on 2026-12-01. They are aggregate campaign statistics only. No personal identifiers are included.

This is not a complete “spam is gone” study. The Spam folder could not be read, and the visible Promotions label is mostly ordinary commercial mail, not a clean measure of unsolicited broker or loan spam.

## Visible marketing and “spam-like” email

**Window:** 2026-10-01 through 2026-12-01. Campaign markers used for comparison: people-search opt-outs around 2026-11-17; deletion letters starting 2026-11-29.

**What could not be measured.** The Gmail connector cannot see the Spam folder. Queries with `in:spam`, `label:SPAM`, and `in:anywhere` return no Spam messages and say nothing about whether Spam is empty. Gmail also auto-deletes Spam after about 30 days, so even a direct Spam check would not recover a full October baseline. A user label named “Junk Email” had **0** threads in this window. A user label named “INBOX/SPAM” had **1** thread (on 2026-12-01).

**Promotions.** Counts are Gmail *threads* matching `category:promotions`, using `after:YYYY/MM/DD` / `before:YYYY/MM/DD` with non-overlapping weeks (the start date is included; the end date is the day after the last day of the week). The connector returns at most 50 threads per query; every week and both period totals were under that cap, so these counts are complete for visible mail.

This label is a noisy proxy. Inspection of the threads shows they are mostly newsletters, store sale mail, product updates, and occasional transactional-adjacent messages from services already in use — not a dedicated unsolicited-spam folder.

| Week (UTC−6 calendar dates) | Promotions threads |
| --- | ---: |
| 2026-10-01 to 2026-10-04 (Thu–Sun, 4 days) | 9 |
| 2026-10-05 to 2026-10-11 | 5 |
| 2026-10-12 to 2026-10-18 | 3 |
| 2026-10-19 to 2026-10-25 | 6 |
| 2026-10-26 to 2026-11-01 | 12 |
| 2026-11-02 to 2026-11-08 | 8 |
| 2026-11-09 to 2026-11-15 | 4 |
| 2026-11-16 to 2026-11-22 | 15 |
| 2026-11-23 to 2026-11-29 | 5 |
| 2026-11-30 to 2026-12-01 (Mon–Tue, 2 days) | 10 |
| **Total, 2026-10-01 to 2026-12-01** | **77** |

**Before/after people-search opt-outs (same Promotions query):**

| Period | Days | Promotions threads | Threads per day |
| --- | ---: | ---: | ---: |
| 2026-10-01 through 2026-11-16 (before) | 47 | 48 | 1.02 |
| 2026-11-17 through 2026-12-01 (after) | 15 | 29 | 1.93 |

Visible Promotions volume did **not** fall after 2026-11-17. The later window includes a holiday sales period, is much shorter, and is still dominated by ordinary commercial mail. This dataset does not support a percentage reduction in spam. The Spam folder — the one described as nearly empty — could not be counted.

**Loan and credit-offer keywords.** Query: `(loan OR pre-approved OR preapproved OR "debt relief" OR "credit offer")` for 2026-10-01 through 2026-12-01, in visible Gmail (not Spam).

- 5 threads matched the keywords anywhere in the thread. None were unsolicited loan, “pre-approved,” debt-relief, or “credit offer” solicitations. Matches were things such as a mortgage-servicing notice, a credit-monitoring alert, and unrelated personal or newsletter threads that happened to contain the word “loan.”
- Tightening the same keywords to the subject line left **1** thread: a credit-monitoring alert about an installment-loan inquiry, not a loan-offer email.
- **0** messages in visible mail had a subject containing “pre-approved,” “preapproved,” “debt relief,” or “credit offer” in this window.

**Unsubscribe keyword.** A search for `unsubscribe -in:sent` over 2026-10-01 through 2026-12-01 hit the 50-thread cap (most recent first). The term is not a usable spam proxy here: it matches newsletter footers, transactional mail, and some campaign replies. No complete weekly series was produced from this query, and senders were not checked against prior outbound mail.

## People-search sites

**Source:** weekly re-check reported 2026-11-30 (UTC−6). These site outcomes were not re-verified in the browser for this write-up.

Of the 17 people-search sites in that check:

- 1 listing had been removed since the prior check
- 7 sites remained clear
- 8 sites refused the request because the requester’s state has no comprehensive consumer privacy law
- 1 site still showed a listing (its web form failed; a suppression at a related parent company was re-saved and may not cover this site)

## Caveats

- No number here is a deletion confirmation. Letters are requests. Many brokers have not yet been emailed.
- Gmail Spam was not measured. Do not treat the Promotions table, or the empty “Junk Email” label, as a Spam-folder count.
- Promotions and keyword searches cover only mail the connector can see (not Spam). Promotions is a poor proxy for unsolicited data-broker or loan spam.
- The post-2026-11-17 email window is only 15 days and includes holiday marketing, so a higher Promotions rate in that window is not evidence that the campaign increased or failed to reduce spam.
