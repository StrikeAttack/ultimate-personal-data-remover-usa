"""Sending-time estimates. Arithmetic is not the calendar time to wait."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Timeline:
    eligible_brokers: int
    daily_batch_size: int
    paper_days: int

    @property
    def phrase(self) -> str:
        if self.eligible_brokers <= 0:
            return "No eligible brokers are queued, so there are no sending days."
        if self.paper_days <= 1:
            span = "about 1 day"
        else:
            span = f"about {self.paper_days} to {self.paper_days + 1} days"
        return (
            f"{self.eligible_brokers:,} eligible brokers at {self.daily_batch_size}/day "
            f"is {self.paper_days} day(s) on paper, {span}."
        )


def estimate(eligible_brokers: int, daily_batch_size: int) -> Timeline:
    if daily_batch_size < 1:
        raise ValueError("Daily batch size must be at least 1.")
    if eligible_brokers < 0:
        raise ValueError("Eligible broker count cannot be negative.")
    days = math.ceil(eligible_brokers / daily_batch_size) if eligible_brokers else 0
    return Timeline(eligible_brokers, daily_batch_size, days)


def practical_note() -> str:
    return (
        "Gmail rate limits often cut a day short, so a short paper estimate still "
        "lands closer to 2 to 4 weeks of sending. Brokers have up to 45 days to "
        "respond under most state laws, and some extend that to 90. People-search "
        "removals take 72 hours to 2 weeks when a site accepts them. Listings come "
        "back, so re-check weekly or monthly. The bulk of the cleanup takes about "
        "1 to 3 months, then it is ongoing maintenance."
    )
