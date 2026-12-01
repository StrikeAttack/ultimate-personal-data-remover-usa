"""Deletion-letter templates. Not legal advice."""

from __future__ import annotations

from dataclasses import dataclass

from remover.states import law_for, state_name


@dataclass(frozen=True)
class Letter:
    subject: str
    body: str
    strong: bool
    law_short: str


def render_letter(person, brokers: list[dict]) -> Letter:
    code = person.state.upper()
    law = law_for(code)
    full_state = state_name(code)
    names = ", ".join(broker["name"] for broker in brokers)
    domains = ", ".join(broker["domain"] for broker in brokers)
    urls = []
    for broker in brokers:
        url = (broker.get("opt_out_url") or "").strip()
        if url and url not in urls:
            urls.append(url)
    match_lines = [
        f"- Name: {person.full_name}",
        f"- Email: {person.email}",
        f"- City and state: {person.city}, {full_state}",
    ]
    phone = (getattr(person, "phone", "") or "").strip()
    street = (getattr(person, "street_address", "") or "").strip()
    if phone:
        match_lines.append(f"- Phone: {phone}")
    if street:
        match_lines.append(f"- Street address: {street}")
    where = "\n".join(match_lines)
    form = ""
    if urls:
        form = "\nIf you only accept this through a web form, use:\n" + "\n".join(f"- {url}" for url in urls) + "\n"
    cover = (
        f"Please apply this request to the following site or sites that use this contact: {names} ({domains}).\n"
    )
    if law:
        subject = f"Request to delete my personal information — {person.full_name}"
        body = (
            f"Hello,\n\n"
            f"I am {person.full_name}, a resident of {full_state}. Please delete the personal "
            f"information you hold or publish about me, including my name, phone number, and home "
            f"address, and stop selling or sharing it.\n\n"
            f"If the {law.name} ({law.citation}) applies to you, treat this as a request to delete "
            f"that information, to opt out of its sale or sharing, and to tell your service providers "
            f"to delete it as well. Please confirm in writing when that is done. If that law does not "
            f"apply to your business, please delete the listing as a courtesy under your privacy policy.\n\n"
            f"Do not ask me for a Social Security number, a government ID, or a copy of an identity "
            f"document. I am not including a date of birth in this email.\n\n"
            f"Details to locate the right record:\n{where}\n\n"
            f"{cover}"
            f"{form}\n"
            f"Thank you,\n{person.full_name}\n{person.email}\n"
        )
        return Letter(subject, body, True, law.short)
    subject = f"Please remove my personal information — {person.full_name}"
    body = (
        f"Hello,\n\n"
        f"I am {person.full_name} in {person.city}, {full_state}. I am asking you, as a courtesy, "
        f"to remove the personal information you publish or store about me (my name, phone number, "
        f"and home address) and to confirm when that is done.\n\n"
        f"This is a voluntary removal request. If you only process removals through a web form, "
        f"please reply with that link. Please do not ask me to send a Social Security number, a "
        f"government ID, or a photo of an identity document. I am not including a date of birth in "
        f"this email.\n\n"
        f"Details to locate the right record:\n{where}\n\n"
        f"{cover}"
        f"{form}\n"
        f"Thank you,\n{person.full_name}\n{person.email}\n"
    )
    return Letter(subject, body, False, "")
