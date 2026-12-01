# Same company, many websites

Ownership below is from 2026 California data-broker registry filings and the companies' own sites. The registry is published by the California Privacy Protection Agency at [privacy.ca.gov](https://privacy.ca.gov/). An X handle is linked only when a public profile matched the company: the profile name and website, or a brand account the parent profile says it runs. A blank cell was not guessed.

`x_handle` in [`data/families.json`](../data/families.json) is the same list. The `guide` command reads that file and groups the manual opt-outs.

## Parent companies

| Parent | Brands | What we observed | Official X |
| --- | --- | --- | --- |
| PeopleConnect | Intelius, TruthFinder, Instant Checkmate, US Search, Classmates, Addresses.com, ZabaSearch | One suppression covered TruthFinder, Instant Checkmate, and US Search. Re-check Classmates, Addresses.com, and ZabaSearch. | [@Intelius](https://x.com/Intelius), [@TruthFinder](https://x.com/TruthFinder), [@classmates](https://x.com/classmates). No confirmed parent handle. |
| The Lifetime Value Co. | BeenVerified, PeopleLooker, PeopleSmart, NeighborWho, NumberGuru, Ownerly, Bumper, ReversePhone | Each site needs its own opt-out. | [@theltvco](https://x.com/theltvco), [@BeenVerified](https://x.com/BeenVerified), [@PeopleLooker](https://x.com/PeopleLooker), [@PeopleSmart](https://x.com/PeopleSmart), [@UseNeighborWho](https://x.com/UseNeighborWho), [@numberguru](https://x.com/numberguru), [@useownerly](https://x.com/useownerly), [@Bumperdotcom](https://x.com/Bumperdotcom). ReversePhone: none confirmed. |
| Mississippi Tornado Alley, LLC | FastPeopleSearch, CyberBackgroundChecks, AdvancedBackgroundChecks, FastBackgroundCheck, PeopleSearchNow, Phonebooks, Search People FREE, SmartBackgroundChecks, USA-People-Search, USPhonebook | Each site required a separate request. | None confirmed. |
| Spokeo, Inc. | Spokeo, ThatsThem, AnyWho | Spokeo and That's Them take separate requests. Re-check AnyWho. | [@Spokeo](https://x.com/Spokeo). That's Them and AnyWho: none confirmed (unrelated accounts use similar names). |
| Peoplefinders, LLC | PeopleFinders, PublicRecordsNOW, PrivateEye, Veromi | Separate sites, separate requests. | [@peoplefinders](https://x.com/peoplefinders). |
| Whitepages, Inc. | Whitepages | One site in this filing. | [@Whitepages](https://x.com/Whitepages). |
| Insightbridge LLC | MyLife | One site. The form asks for a birth year. This tool does not collect that. | None confirmed. |
| Free Data Services, LLC | TruePeopleSearch | One site in this filing. FamilyTreeNow is a different form. | None confirmed. |

## Multiple websites, separate databases

One parent buys the data once. The usual inputs are public records, credit-header files, and marketing lists. It then resells that data through many branded sites. Each site keeps its own copy or its own index, so removing a record from one does not remove it from its siblings.

Each site still wants its own search, its own record match, a captcha, and an email confirmation. Record identifiers differ: the same person is a different URL on each site. After a removal, the listing can be filled again from the shared upstream data. That is why a weekly or monthly re-check is part of the process, not a sign that the first request was typed wrong.

## How the process is subverted

These are patterns observed while filing requests, not legal accusations.

- Confirmation emails were delayed, then arrived together in one batch even though the requests were filed at different times. That makes them easy to miss.
- Confirmation links expire fast: 24 hours, and some in 15 minutes.
- Near-identical forms on sites that look like competitors and share a parent. Each one still requires a search, a record pick, and a captcha.
- Captchas on every step.
- Some sites demand more personal data in order to remove data: a date of birth, a full street address, an SMS code, even a government ID or a Social Security number. Skip any form that demands a government ID or a Social Security number. This tool never collects those, and it does not ask for a date of birth.
- "Removed within 72 hours" confirmation pages were later followed by refusal emails for residents of states without a comprehensive privacy law. Wisconsin is the generic example of such a state.
- Removal pages that move or return 404.
- Email requests that get an automatic reply redirecting to a web portal.
- A device-only choice, or a "do not sell" choice, offered instead of deletion.
- Listings that reappear after a removal.
- Sites presented as competitors that are the same company, so it feels finished after one form while the other brands still have a copy.

Every hurdle that makes people give up keeps the data online and earning money, so this tool automates as much of the letter-writing as possible and groups the manual forms by parent.
