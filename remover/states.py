"""US state names and comprehensive consumer privacy laws in force.

Florida's Digital Bill of Rights covers only a narrow set of very large
companies, so Florida uses the polite template. Laws that are enacted but not
yet in force are not treated as applicable. This module is a mailing aid, not
legal advice.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PrivacyLaw:
    code: str
    state: str
    short: str
    name: str
    citation: str


LAWS: dict[str, PrivacyLaw] = {
    "CA": PrivacyLaw("CA", "California", "CCPA/CPRA", "California Consumer Privacy Act, as amended by the California Privacy Rights Act", "Cal. Civ. Code §§ 1798.100 et seq."),
    "VA": PrivacyLaw("VA", "Virginia", "VCDPA", "Virginia Consumer Data Protection Act", "Va. Code Ann. §§ 59.1-575 et seq."),
    "CO": PrivacyLaw("CO", "Colorado", "CPA", "Colorado Privacy Act", "Colo. Rev. Stat. §§ 6-1-1301 et seq."),
    "CT": PrivacyLaw("CT", "Connecticut", "CTDPA", "Connecticut Data Privacy Act", "Conn. Gen. Stat. §§ 42-515 et seq."),
    "UT": PrivacyLaw("UT", "Utah", "UCPA", "Utah Consumer Privacy Act", "Utah Code Ann. §§ 13-61-101 et seq."),
    "OR": PrivacyLaw("OR", "Oregon", "OCPA", "Oregon Consumer Privacy Act", "Or. Rev. Stat. §§ 646A.570 et seq."),
    "TX": PrivacyLaw("TX", "Texas", "TDPSA", "Texas Data Privacy and Security Act", "Tex. Bus. & Com. Code §§ 541.001 et seq."),
    "MT": PrivacyLaw("MT", "Montana", "MCDPA", "Montana Consumer Data Privacy Act", "Mont. Code Ann. §§ 30-14-2801 et seq."),
    "DE": PrivacyLaw("DE", "Delaware", "DPDPA", "Delaware Personal Data Privacy Act", "Del. Code Ann. tit. 6, §§ 12D-101 et seq."),
    "IA": PrivacyLaw("IA", "Iowa", "Iowa CDPA", "Iowa Consumer Data Protection Act", "Iowa Code §§ 715D.1 et seq."),
    "NE": PrivacyLaw("NE", "Nebraska", "NDPA", "Nebraska Data Privacy Act", "Neb. Rev. Stat. §§ 87-1101 et seq."),
    "NH": PrivacyLaw("NH", "New Hampshire", "NHPA", "New Hampshire Privacy Act", "N.H. Rev. Stat. Ann. §§ 507-H:1 et seq."),
    "NJ": PrivacyLaw("NJ", "New Jersey", "NJDPA", "New Jersey Data Privacy Act", "N.J.S.A. 56:8-166.4 et seq."),
    "TN": PrivacyLaw("TN", "Tennessee", "TIPA", "Tennessee Information Protection Act", "Tenn. Code Ann. §§ 47-18-3301 et seq."),
    "MN": PrivacyLaw("MN", "Minnesota", "MNCDPA", "Minnesota Consumer Data Privacy Act", "Minn. Stat. §§ 325M.10 et seq."),
    "MD": PrivacyLaw("MD", "Maryland", "MODPA", "Maryland Online Data Privacy Act", "Md. Code Ann., Com. Law §§ 14-4701 et seq."),
    "IN": PrivacyLaw("IN", "Indiana", "INCDPA", "Indiana Consumer Data Protection Act", "Ind. Code §§ 24-15-1-1 et seq."),
    "KY": PrivacyLaw("KY", "Kentucky", "KCDPA", "Kentucky Consumer Data Protection Act", "Ky. Rev. Stat. §§ 367.3611 et seq."),
    "RI": PrivacyLaw("RI", "Rhode Island", "RIDTPPA", "Rhode Island Data Transparency and Privacy Protection Act", "R.I. Gen. Laws §§ 6-48.1-1 et seq."),
}

STATE_NAMES: dict[str, str] = {
    "AL": "Alabama",
    "AK": "Alaska",
    "AZ": "Arizona",
    "AR": "Arkansas",
    "CA": "California",
    "CO": "Colorado",
    "CT": "Connecticut",
    "DE": "Delaware",
    "DC": "District of Columbia",
    "FL": "Florida",
    "GA": "Georgia",
    "HI": "Hawaii",
    "ID": "Idaho",
    "IL": "Illinois",
    "IN": "Indiana",
    "IA": "Iowa",
    "KS": "Kansas",
    "KY": "Kentucky",
    "LA": "Louisiana",
    "ME": "Maine",
    "MD": "Maryland",
    "MA": "Massachusetts",
    "MI": "Michigan",
    "MN": "Minnesota",
    "MS": "Mississippi",
    "MO": "Missouri",
    "MT": "Montana",
    "NE": "Nebraska",
    "NV": "Nevada",
    "NH": "New Hampshire",
    "NJ": "New Jersey",
    "NM": "New Mexico",
    "NY": "New York",
    "NC": "North Carolina",
    "ND": "North Dakota",
    "OH": "Ohio",
    "OK": "Oklahoma",
    "OR": "Oregon",
    "PA": "Pennsylvania",
    "RI": "Rhode Island",
    "SC": "South Carolina",
    "SD": "South Dakota",
    "TN": "Tennessee",
    "TX": "Texas",
    "UT": "Utah",
    "VT": "Vermont",
    "VA": "Virginia",
    "WA": "Washington",
    "WV": "West Virginia",
    "WI": "Wisconsin",
    "WY": "Wyoming",
}

_BY_NAME = {name.lower(): code for code, name in STATE_NAMES.items()}


def parse_state(value: str) -> str:
    text = (value or "").strip()
    if not text:
        raise ValueError("Enter a US state.")
    upper = text.upper()
    if upper in STATE_NAMES:
        return upper
    code = _BY_NAME.get(text.lower())
    if code:
        return code
    raise ValueError("Enter a US state name or two-letter code, such as OH or Ohio.")


def law_for(state_code: str) -> PrivacyLaw | None:
    return LAWS.get(state_code.upper())


def state_name(state_code: str) -> str:
    return STATE_NAMES[state_code.upper()]
