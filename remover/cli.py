"""Command line. `python -m remover` starts the wizard when no config exists."""

from __future__ import annotations

import argparse
import getpass
from datetime import date, datetime, timezone
from pathlib import Path

from remover.batch import count_sent_on, run_batch, select_batch
from remover.brokers import is_sendable, load_brokers, repo_root, send_units
from remover.config import config_path, load_settings
from remover.families import format_guide, load_families
from remover.mailer import SmtpSettings, build_message, send_smtp
from remover.onboard import run_wizard
from remover.progress import append_log, load_state, mark, save_state
from remover.templates import render_letter
from remover.timeline import estimate, practical_note


def _state_path() -> Path:
    return Path("state") / "progress.json"


def _log_path() -> Path:
    return Path("logs") / "sent.jsonl"


def _eligible_count(brokers) -> int:
    return sum(1 for broker in brokers if is_sendable(broker))


def _print_status(brokers, progress, daily: int) -> None:
    units = send_units(brokers)
    pending = select_batch(units, progress, daily_limit=10**9, sent_today=0)
    sent = len({row.get("to", "").lower() for row in progress.get("brokers", {}).values() if row.get("status") == "sent"})
    errors = sum(1 for row in progress.get("brokers", {}).values() if row.get("status") == "error")
    paper = estimate(_eligible_count(brokers), daily)
    print(f"Eligible brokers: {paper.eligible_brokers}")
    print(f"Distinct inboxes: {len(units)}")
    print(f"Inboxes already sent: {sent}")
    print(f"Inboxes still pending: {len(pending)}")
    print(f"Broker rows with an error: {errors}")
    print(paper.phrase)
    print(practical_note())
    print("Manual opt-outs, grouped by parent company: python3 -m remover guide")
    print("Web-form follow-ups for letters already sent: python3 -m remover followups")


def _cmd_preview(settings, brokers, limit: int) -> int:
    units = send_units(brokers)[:limit]
    if not units:
        print("No eligible brokers with an email address.")
        return 1
    for unit in units:
        letter = render_letter(settings.person, list(unit.brokers))
        print("---")
        print(f"To: {unit.to}")
        print(f"Subject: {letter.subject}")
        print(letter.body)
    return 0


def _cmd_send(settings, brokers, *, dry_run: bool, limit: int | None) -> int:
    progress_path = _state_path()
    progress = load_state(progress_path)
    today = date.today().isoformat()
    sent_today = count_sent_on(progress, today)
    units = select_batch(
        send_units(brokers),
        progress,
        daily_limit=settings.daily_batch_size,
        sent_today=sent_today,
    )
    if limit is not None:
        units = units[:limit]
    if not units:
        print("Nothing left in today's batch. Pending work is done, or today's cap is already met.")
        return 0
    print(f"{'Dry run' if dry_run else 'Sending'} {len(units)} message(s). Already sent today: {sent_today}.")

    def _deliver(unit):
        letter_message = build_message(
            SmtpSettings(
                host=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_username,
                password=settings.password(),
                from_addr=settings.smtp_from or settings.person.email,
                starttls=settings.smtp_starttls,
            ),
            unit,
            settings.person,
        )
        if dry_run:
            print("---")
            print(f"To: {unit.to}")
            print(f"Subject: {letter_message['Subject']}")
            print(letter_message.get_content())
            return
        if not settings.smtp_host or not settings.password():
            raise SystemExit("SMTP host or app password is missing. Run python3 -m remover onboard, or set REMOVER_SMTP_PASSWORD.")
        send_smtp(
            SmtpSettings(
                host=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_username,
                password=settings.password(),
                from_addr=settings.smtp_from or settings.person.email,
                starttls=settings.smtp_starttls,
            ),
            letter_message,
        )

    def _record(outcome):
        if dry_run:
            return
        status = outcome.status
        mark(
            progress,
            outcome.domains,
            status="sent" if status == "sent" else "error",
            to=outcome.unit_id,
            sent_on=today if status == "sent" else "",
            error=outcome.error,
        )
        save_state(progress_path, progress)
        append_log(
            _log_path(),
            {
                "ts": datetime.now(timezone.utc).isoformat(),
                "to": outcome.unit_id,
                "domains": list(outcome.domains),
                "status": outcome.status,
                "error": outcome.error,
            },
        )

    sleeps: list[float] = []

    def _sleep(seconds: float) -> None:
        sleeps.append(seconds)
        if not dry_run and seconds:
            import time

            time.sleep(seconds)

    outcomes = run_batch(
        units,
        _deliver,
        delay_seconds=0 if dry_run else settings.delay_seconds,
        backoff_seconds=0 if dry_run else settings.backoff_seconds,
        sleeper=_sleep,
        stop_on_error=settings.stop_on_error,
        on_each=_record,
    )
    sent = sum(1 for item in outcomes if item.status == "sent")
    failed = sum(1 for item in outcomes if item.status == "error")
    label = "Dry run, not sent" if dry_run else "Sent"
    print(f"Done. {label}: {sent}. Errors: {failed}.")
    if failed:
        print("Stopped on the first error. Fix it, then requeue that row if you want to try again.")
        return 1
    return 0


def _cmd_followups(brokers, progress) -> int:
    rows = progress.get("brokers", {})
    found = 0
    for broker in brokers:
        row = rows.get(broker["domain"])
        if not row or row.get("status") != "sent":
            continue
        url = (broker.get("opt_out_url") or "").strip()
        if not url:
            continue
        found += 1
        print(f"{broker['domain']}\t{url}")
    if not found:
        print("No sent brokers with a web form yet. Many auto-replies point at these URLs after you send.")
    else:
        print(f"{found} sent broker(s) also publish a web form. Do those by hand if the reply tells you to.")
    return 0


def _cmd_mark(domain: str, status: str) -> int:
    path = _state_path()
    state = load_state(path)
    mark(state, [domain.lower()], status=status)
    save_state(path, state)
    print(f"{domain} -> {status}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="remover", description="Ask US data brokers to delete your personal information.")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("onboard", help="Guided setup")
    sub.add_parser("status", help="Show progress and the time estimate")
    preview = sub.add_parser("preview", help="Print a few letters")
    preview.add_argument("-n", "--limit", type=int, default=2)
    send = sub.add_parser("send", help="Send the next daily batch")
    send.add_argument("--dry-run", action="store_true")
    send.add_argument("--limit", type=int)
    sub.add_parser("guide", help="People-search opt-outs grouped by parent company")
    sub.add_parser("followups", help="Sent brokers that also have a web form")
    mark_cmd = sub.add_parser("mark", help="Set one domain to skipped, manual, bounced, or pending")
    mark_cmd.add_argument("domain")
    mark_cmd.add_argument("--status", required=True, choices=["pending", "skipped", "manual", "bounced", "error"])
    requeue = sub.add_parser("requeue", help="Move error or bounced rows back to pending")
    requeue.add_argument("--status", default="error", choices=["error", "bounced"])
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = repo_root()
    brokers = load_brokers(root / "data" / "brokers.json")
    path = config_path()
    if args.cmd == "guide":
        families, others = load_families(root / "data" / "families.json")
        print(format_guide(families, others), end="")
        return 0
    if args.cmd in {None, "onboard"} and (args.cmd == "onboard" or not path.is_file()):
        return run_wizard(
            input_fn=input,
            output=print,
            config_path=path,
            eligible_brokers=_eligible_count(brokers),
            secret_fn=getpass.getpass,
        )
    if not path.is_file():
        print("No config.toml yet. Run ./start.sh or python3 -m remover")
        return 1
    settings = load_settings(path)
    if args.cmd in {None, "status"}:
        _print_status(brokers, load_state(_state_path()), settings.daily_batch_size)
        return 0
    if args.cmd == "preview":
        return _cmd_preview(settings, brokers, args.limit)
    if args.cmd == "send":
        return _cmd_send(settings, brokers, dry_run=args.dry_run, limit=args.limit)
    if args.cmd == "followups":
        return _cmd_followups(brokers, load_state(_state_path()))
    if args.cmd == "mark":
        return _cmd_mark(args.domain, args.status)
    if args.cmd == "requeue":
        state = load_state(_state_path())
        changed = 0
        for domain, row in list(state["brokers"].items()):
            if row.get("status") == args.status:
                row["status"] = "pending"
                row["error"] = ""
                changed += 1
        save_state(_state_path(), state)
        print(f"Requeued {changed} row(s).")
        return 0
    parser.print_help()
    return 0
