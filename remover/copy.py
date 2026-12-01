"""First-run explanation. Anonymous, and not legal advice."""

WHAT_IT_DOES = """\
What this tool will do
----------------------
On this first run it will:

1. Load a broker list compiled from other open-source opt-out projects (about 44 repositories and public posts; each row keeps its source).
2. Generate a deletion letter for each eligible broker and, only if you turn on SMTP, send those letters in throttled daily batches.
3. Walk you through people-search sites that have to be done by hand, grouped by the parent company.
4. Save progress locally so the next run continues where this one stopped.

Nothing is emailed until you run a send command. A dry run prints letters and does not contact anyone.
"""

WHAT_WE_LEARNED = """\
Why this exists / What we learned
----------------------------------
People-search sites attach a home address to a name. That is enough for a physical attack, sometimes called a $5 wrench attack: self-custody protects keys, not the front door. Public leaks have already tied names to crypto. The 2020 Ledger customer leak exposed names, addresses, and phone numbers of about 272,000 customers. A 2024 Trezor support-contact leak exposed names and emails of up to 66,000 people and was followed by seed-phrase phishing.

In testing, we found that FastPeopleSearch, CyberBackgroundChecks, AdvancedBackgroundChecks, Search People FREE, and USPhonebook use near-identical forms, and that their confirmation emails arrived late and together, so they were easy to miss. One PeopleConnect suppression covered TruthFinder, Instant Checkmate, and US Search. The Mississippi Tornado Alley sites each needed their own request. The data is bought once (public records, credit headers, marketing lists) and resold across brands the parent owns. Removal is manual, slow, temporary, and full of friction, so re-checks matter.

In testing, the Mississippi Tornado Alley family and TruePeopleSearch / FamilyTreeNow later refused removals for a resident of a state with no comprehensive privacy law (Wisconsin is the generic example), even after a page said the listing would be removed in 72 hours. California residents can use the state DROP platform, https://privacy.ca.gov/drop/, to send one request to the registered brokers.

Anecdotal user experience only: users in our testing reported their spam folders became nearly empty. The Spam folder was not measured, and that is not a percentage reduction.
"""

HOW_LONG = """\
How long it takes, and why it's slow on purpose
------------------------------------------------
Sending letters: about 1,200 brokers at 150/day is 8 to 9 days on paper, and 2 to 4 weeks in practice, because Gmail rate limits often stop a batch early. This tool sends over many days on purpose.

Brokers have up to 45 days to respond under most state laws. Some extend that to 90.
People-search removals take 72 hours to 2 weeks when a site accepts them.
Listings reappear, so re-check weekly or monthly.
Realistic total: 1 to 3 months for the bulk of it, then ongoing maintenance.

Friction we observed (patterns, not legal claims):

- Confirmation emails were delayed, then arrived together in one batch even though the requests were filed at different times, which makes them easy to miss.
- Confirmation links expire fast: 24 hours, and some in 15 minutes. Some sites text an SMS code instead.
- Near-identical forms across sites that look like competitors and are owned by the same parent. Each one still wants its own search, record pick, and captcha.
- Captchas on every step.
- Some sites demand more personal data in order to remove data: a date of birth, a full street address, an SMS code, even a government ID or a Social Security number. This tool never collects a Social Security number, a government ID, or a date of birth. If a form demands an ID or a Social Security number, skip that site.
- "Removed within 72 hours" confirmation pages were later followed by refusal emails for residents of states without a comprehensive privacy law. Wisconsin is the example of that kind of state, not a claim about any one person.
- Removal pages that move or return 404.
- Email requests that get an auto-reply pointing at a web portal. Those go on a manual follow-up list.
- Some letters bounce. Sending stops on the first error so a bad address does not burn the rest of the day's quota.
- Device-only or "do not sell" options offered instead of deletion.
- Listings that reappear after a removal.
- "Competitor" sites that are the same company, so it feels finished after one form when the sibling sites still have a copy.

Every hurdle that makes people give up keeps the data online and earning money, so this tool automates as much of it as possible.
"""

FAMILIES_SHORT = """\
Same company, many websites
---------------------------
One parent buys the data once and resells it through many branded sites. Each site keeps its own copy, so removing a record from one does not remove it from its siblings. In testing, a PeopleConnect suppression covered TruthFinder, Instant Checkmate, and US Search. The Mississippi Tornado Alley sites (FastPeopleSearch, CyberBackgroundChecks, AdvancedBackgroundChecks, FastBackgroundCheck, Search People FREE, USPhonebook, and the rest of that filing) each required a separate request. The full table, with official X accounts where one was confirmed, is in docs/broker-families.md. Run `python3 -m remover guide` to print the groups.
"""

EXPECTATIONS = """\
What to expect before you continue
-----------------------------------
- People-search sites such as FastPeopleSearch, TruePeopleSearch, USPhonebook, CyberBackgroundChecks, SearchPeopleFree, AdvancedBackgroundChecks, FamilyTreeNow, and FastBackgroundCheck often refuse removal for residents of states with no comprehensive privacy law (Wisconsin is the generic example), even after a "removed in 72 hours" page.
- Gmail per-minute and daily limits will stop batches partway. The default pace is one message about every 30 seconds, at most 150 a day, with a backoff and a stop on the first error.
- Some letters bounce. Many brokers auto-reply and tell you to use their web form. The follow-ups command lists those.
- Some confirmation links expire within 24 hours, and some codes expire in about 15 minutes, or the site sends an SMS code. Open those messages the same day.
- If a site requires a government ID or a Social Security number, skip it. This program does not ask for either, and it does not ask for a date of birth.
- Expect the bulk of the work to take 1 to 3 months, then keep re-checking.
"""

SMTP_HELP = """\
SMTP app password
-----------------
Mail is sent as you, through your provider's SMTP server. Many providers, including Gmail, reject your normal account password. Create an app password instead:

1. Turn on 2-step verification in the account security settings.
2. Create an app password (Google Account: Security, then App passwords).
3. Use port 587 and STARTTLS unless your provider says otherwise.
4. The username is the mailbox address. Paste the app password when asked.

Prefer storing the password in the REMOVER_SMTP_PASSWORD environment variable. If you store it in config.toml, that file is mode 0600 and gitignored. Do not commit it. You can skip SMTP now and only preview letters.

Gmail's per-minute limit is the usual reason a 150-message day ends early. If the server says to slow down, this tool waits and retries that one message once, then stops the batch.
"""

RESULTS_SHORT = """\
Results so far
--------------
Measured on 2026-12-01, and written up in docs/RESULTS.md: 186 brokers emailed in the first 3 days, 8 bounces, 29 brokers replied demanding a web form, and 1,164 eligible brokers were still queued. Of 17 people-search sites in that check, 1 listing was removed, 7 were still clear, 8 refused because the state has no comprehensive privacy law, and 1 still showed a listing. A sent letter is a request, not a deletion. The Spam folder was not measured.
"""


def full_explanation() -> str:
    return "\n".join(
        [
            WHAT_IT_DOES.strip(),
            "",
            WHAT_WE_LEARNED.strip(),
            "",
            HOW_LONG.strip(),
            "",
            FAMILIES_SHORT.strip(),
            "",
            EXPECTATIONS.strip(),
            "",
            RESULTS_SHORT.strip(),
            "",
        ]
    )
