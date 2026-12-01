# US personal-data removal toolkit

Ask data brokers to delete your name, phone, and address, and work through people-search forms with a map of which sites are the same company.

## Quick start

```bash
./start.sh
```

Or, from this directory:

```bash
python3 -m remover
```

The first run is a guided setup. It explains what will happen, how long it takes, and asks you to confirm before it writes anything. Examples in this repo use Jane Doe and jane@example.com. Your answers go in `config.toml`, which is gitignored, along with `state/` and `logs/`.

Python 3.11 or newer is enough. The program uses the standard library.

```bash
python3 -m remover preview
python3 -m remover send --dry-run
python3 -m remover send
python3 -m remover guide
```

`preview` prints letters. `send --dry-run` does the same for the next batch and does not record them as sent. `send` delivers the next daily batch and stops on the first SMTP error. `guide` lists people-search opt-outs grouped by parent company.

## What this tool will do

1. Load the curated broker list in `data/brokers.json`.
2. Generate a deletion letter per broker, using a stronger request in states with a comprehensive privacy law and a polite request everywhere else.
3. Send those letters in daily batches through your own SMTP account, with a delay between messages, a backoff if the server says to slow down, and a full stop on the first error.
4. Point you at the manual people-search forms, grouped so one parent company is not treated as a dozen unrelated sites.
5. Remember what was sent so the next run resumes.

It does not submit web forms, solve captchas, or collect a date of birth, a Social Security number, or a government ID.

## Why this exists / What we learned

People-search sites attach a home address to a name. That address is what makes a physical attack possible. A common name for it is a $5 wrench attack: self-custody protects keys, not the front door. Public leaks have already tied names to crypto. The 2020 Ledger customer leak exposed names, addresses, and phone numbers of about 272,000 customers. A 2024 Trezor support-contact leak exposed names and emails of up to 66,000 people and was followed by seed-phrase phishing.

In testing, we found:

- FastPeopleSearch, CyberBackgroundChecks, AdvancedBackgroundChecks, Search People FREE, and USPhonebook use near-identical forms. Their confirmation emails arrived late and in one batch, so they were easy to miss.
- One PeopleConnect suppression covered TruthFinder, Instant Checkmate, and US Search. The Mississippi Tornado Alley sites each needed their own request. The ownership table is in [Same company, many websites](#same-company-many-websites).
- The business buys data once (public records, credit-header files, marketing lists) and resells it across brands it owns. Removal is manual, slow, temporary, and full of friction by design, so re-checks matter.
- The Mississippi Tornado Alley family, TruePeopleSearch, and FamilyTreeNow later refused removals for a resident of a state with no comprehensive privacy law. Wisconsin is the generic example of that kind of state. The refusal came after a page said the listing would be removed in 72 hours.
- California residents can send one request to the brokers registered with the state through [DROP](https://privacy.ca.gov/drop/), the Delete Request and Opt-out Platform. It does not replace the public-listing forms.

Anecdotal user experience only: users in our testing reported their spam folders became nearly empty. The Spam folder was not measured, and nothing here is a percentage reduction. The measured counts, and the reasons they cannot be read as a spam study, are in [Results so far](#results-so-far) and [docs/RESULTS.md](docs/RESULTS.md).

A related project worth reading on its own: [k7cfo/remove-your-data](https://github.com/k7cfo/remove-your-data).

## How long it takes, and why it's slow on purpose

Sending letters: about 1,200 brokers at 150/day is 8 to 9 days on paper, and 2 to 4 weeks in practice, because Gmail rate limits often stop a batch early. The wizard prints the same kind of estimate from the catalog and the daily batch you choose: eligible brokers divided by that batch size.

Brokers have up to 45 days to respond under most state laws. Some extend that to 90. People-search removals take 72 hours to 2 weeks when a site accepts them. Listings reappear, so re-check weekly or monthly. The bulk of the cleanup takes about 1 to 3 months, then it is ongoing maintenance.

Friction we observed, described as patterns rather than legal claims:

- Confirmation emails were delayed, then arrived together in one batch even though the requests were filed at different times, which makes them easy to miss.
- Confirmation links expire fast: 24 hours, and some in 15 minutes.
- Near-identical forms across sites that look like competitors and are owned by the same parent. Each one still wants its own search, record pick, and captcha.
- Captchas on every step.
- Some sites demand more personal data in order to remove data: a date of birth, a full street address, an SMS code, even a government ID or a Social Security number.
- "Removed within 72 hours" confirmation pages were later followed by refusal emails for residents of states without a comprehensive privacy law.
- Removal pages that move or return 404.
- Email requests that get an auto-reply redirecting to a web portal.
- Device-only or "do not sell" options offered instead of deletion.
- Listings that reappear after a removal.
- "Competitor" sites that are the same company, so it feels finished after one form.

Every hurdle that makes people give up keeps the data online and earning money, so this tool automates as much of it as possible.

## Same company, many websites

The 2026 California data-broker registry (California Privacy Protection Agency, [privacy.ca.gov](https://privacy.ca.gov/)) and the companies' own sites put these brands under one parent. An X handle is shown only when the official account was confirmed. Blank means it was not. The tool reads the same data from `data/families.json`.

| Parent | Brands | One suppression or separate | Official X |
| --- | --- | --- | --- |
| PeopleConnect | Intelius, TruthFinder, Instant Checkmate, US Search, Classmates, Addresses.com, ZabaSearch | In testing, one suppression covered TruthFinder, Instant Checkmate, and US Search. Re-check the other brands. | [@Intelius](https://x.com/Intelius), [@TruthFinder](https://x.com/TruthFinder), [@classmates](https://x.com/classmates) |
| The Lifetime Value Co. | BeenVerified, PeopleLooker, PeopleSmart, NeighborWho, NumberGuru, Ownerly, Bumper, ReversePhone | Each site needs its own opt-out. | [@theltvco](https://x.com/theltvco), [@BeenVerified](https://x.com/BeenVerified), [@PeopleLooker](https://x.com/PeopleLooker), [@PeopleSmart](https://x.com/PeopleSmart), [@UseNeighborWho](https://x.com/UseNeighborWho), [@numberguru](https://x.com/numberguru), [@useownerly](https://x.com/useownerly), [@Bumperdotcom](https://x.com/Bumperdotcom) |
| Mississippi Tornado Alley, LLC | FastPeopleSearch, CyberBackgroundChecks, AdvancedBackgroundChecks, FastBackgroundCheck, PeopleSearchNow, Phonebooks, Search People FREE, SmartBackgroundChecks, USA-People-Search, USPhonebook | Each site required a separate request. | None confirmed |
| Spokeo, Inc. | Spokeo, ThatsThem, AnyWho | Separate requests. That's Them is not covered by Spokeo's form. | [@Spokeo](https://x.com/Spokeo) |
| Peoplefinders, LLC | PeopleFinders, PublicRecordsNOW, PrivateEye, Veromi | Separate requests. | [@peoplefinders](https://x.com/peoplefinders) |
| Whitepages, Inc. | Whitepages | One site in the filing. | [@Whitepages](https://x.com/Whitepages) |
| Insightbridge LLC | MyLife | One site. | None confirmed |
| Free Data Services, LLC | TruePeopleSearch | One site. FamilyTreeNow is separate. | None confirmed |

### Multiple websites, separate databases

One parent buys the data once (public records, credit-header files, marketing lists) and resells it through many branded sites. Each site keeps its own copy or index, so removing a record from one does not remove it from its siblings. Each needs its own search, record match, captcha, and email confirmation. The same person has different record IDs and URLs on each site, and a removed record can be filled again from the shared upstream data.

### How the process is subverted

Observed patterns, not legal accusations: delayed and batched confirmation emails; short-expiry links; captchas at each step; demands for more personal data (a date of birth, a street address, an SMS code, a government ID, or a Social Security number) in order to remove data; "removed in 72 hours" pages later reversed by a refusal for residents of states without a privacy law; removal pages that move or 404; email requests auto-redirected to web portals; device-only or "do not sell" options offered instead of deletion; listings reappearing; "competitor" sites that are the same company.

The long form, including every opt-out URL the guide prints, is [docs/broker-families.md](docs/broker-families.md). Site-by-site steps are in [docs/people-search-sites.md](docs/people-search-sites.md).

## Results so far

Measured on 2026-12-01. Full tables and methods are in [docs/RESULTS.md](docs/RESULTS.md).

- 186 brokers were emailed in the first 3 days.
- 8 of those later logged as bounces.
- 29 brokers replied demanding a web form.
- 1,164 eligible brokers were still queued.
- Of 17 people-search sites in that check: 1 listing removed, 7 still clear, 8 refused because the state has no comprehensive privacy law, and 1 still listed.

A sent letter is a request, not proof of deletion. Brokers typically have weeks to respond.

Anecdotal user experience only: users in our testing reported their spam folders became nearly empty. The Spam folder was not measured. The mailbox view used for the write-up cannot see it, and Gmail deletes Spam on its own schedule. Visible Promotions mail did not fall, and it is mostly ordinary commercial mail. Do not treat any of this as a percentage reduction in spam.

Other caveats, all in the results doc: bounce notices for the 8 logged bounces were not found in visible mail; subject-line reply searches are lower bounds; the 29 web-form demands are the better count for that category; many eligible brokers have not been emailed yet.

## Setup

```bash
chmod +x start.sh   # once, if the file is not already executable
./start.sh
```

The wizard asks for:

- Full name, email, city, and state. These identify the record.
- Phone, optional. Included in the letter only if you supply it, because some listings are tied to a phone number and a few forms text a code.
- Street address, optional. It helps a broker distinguish you from someone else with the same name, and it also puts your address in the email. Leave it blank to leave it out.
- A daily batch size. The default is 150.
- SMTP, optional. Skip it if you only want to read letters.

It does not ask for a date of birth. A few people-search forms ask for one to match a listing. Enter that only on that site, if you choose to.

### SMTP app password

The program sends as you. Providers such as Gmail reject the normal account password for SMTP.

1. Turn on 2-step verification in the account security settings.
2. Create an app password. On a Google account that page is under Security, then App passwords.
3. Use port 587 and STARTTLS unless the provider says otherwise. The host in `config.example.toml` is `smtp.example.com`. Use your provider's real host in the local file.
4. The username is the mailbox. Paste the app password when asked, or leave it unset and export `REMOVER_SMTP_PASSWORD` before `send`.

The password is stored only if you say so, in `config.toml`, mode 0600. That file is gitignored. A delay of 30 seconds sits between messages. If the server returns a rate-limit or temporary error, the tool waits (default 180 seconds), retries that one message once, and then stops the batch. Any other error stops immediately. Already-sent rows are saved after each success, so a stop is resumable the next day.

Gmail's per-minute limit is why a planned day of 150 often ends early. Lower `daily_batch_size` or raise `delay_seconds` in `config.toml` if that keeps happening.

## Usage

| Command | What it does |
| --- | --- |
| `./start.sh` | Wizard if `config.toml` is missing, otherwise status |
| `python3 -m remover onboard` | Run the wizard again |
| `python3 -m remover status` | Eligible count, progress, and the time estimate |
| `python3 -m remover preview` | Print two letters for your state |
| `python3 -m remover send --dry-run` | Print the next batch, write nothing |
| `python3 -m remover send` | Send the next batch |
| `python3 -m remover guide` | Manual opt-outs grouped by parent |
| `python3 -m remover followups` | Sent brokers that also publish a web form |
| `python3 -m remover mark example.com --status skipped` | Skip a domain |
| `python3 -m remover requeue --status error` | Try error rows again |

Letters to several sites that share one address are combined into one message. EU/UK-only rows live in `data/brokers_eu_uk.json` and are not mailed. The US file also keeps global rows and rows the sources did not tag with a country (`scope` is `unspecified`).

State templates: California, Virginia, Colorado, Connecticut, Utah, Oregon, Texas, Montana, Delaware, Iowa, Nebraska, New Hampshire, New Jersey, Tennessee, Minnesota, Maryland, Indiana, Kentucky, and Rhode Island get a letter that names that state's comprehensive privacy law and asks for deletion if the law applies. Other states, including Wisconsin and Florida, get a polite request. Florida's Digital Bill of Rights covers only a narrow set of very large companies, so it is not treated as a general consumer law here. Thresholds, exemptions, and public-record rules vary. These letters are a starting point, not legal advice.

## Phone spam

Removing a people-search listing does not block calls by itself.

- On an iPhone, Settings, Phone, Silence Unknown Callers.
- On Android, turn on the phone app's spam protection.
- Carrier tools: AT&T ActiveArmor, Verizon Call Filter, T-Mobile Scam Shield. Some are free and some are paid.
- Register the number on the National Do Not Call Registry at https://www.donotcall.gov or by calling 1-888-382-1222 from that phone. The registry tells legitimate telemarketers not to call. It does not stop scammers. Political, charitable, and informational calls can still come through.
- Report unwanted calls at https://reportfraud.ftc.gov. If you lost money, use the same site. Forward spam texts to 7726 (SPAM).
- Do not press a key to "be removed" from a robocall. That can mark the number as live and increase calls.

## Safety

- Read `preview` and `send --dry-run` before the first real send.
- Do not email a Social Security number, a photo of an ID, or a date of birth. If a site demands an ID or a Social Security number, skip it.
- `config.toml`, `state/`, and `logs/` are gitignored. Do not force-add them.
- Broker addresses came from other public lists. They were not each re-checked. Some will bounce. The batch stops when one does.
- A letter asks a company to delete data. It does not guarantee they will, and it is not a threat of a lawsuit.
- This is not legal advice, and it is not affiliated with any broker or with any state agency.

## Credits

The catalog was compiled from a sweep of about 44 open-source opt-out repositories and public posts. The repositories actually named on the rows are listed in [CREDITS.md](CREDITS.md). This project does not copy their code.

## License

MIT. See [LICENSE](LICENSE).
