#!/usr/bin/env python3
"""claim-letter - a plain-text damage or loss claim, filled in from your facts.

You give it what the courier needs to answer: who you are, the consignment,
what was inside, what it cost, what went wrong, and what you want. It writes
the letter, in a fixed order, so the facts are not buried in prose. No
dependencies, no network, no clock reads, and it never sends anything.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date

MONEY_RE = re.compile(r"^\d+(\.\d{1,2})?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ASKS = ("refund", "replacement")


class UserError(Exception):
    """Something the person running the tool can fix."""


def money(text, what):
    value = (text or "").strip()
    if not MONEY_RE.match(value):
        raise UserError("error: %s needs an amount like 4200 or 4200.50, got %r" % (what, text))
    whole, _, frac = value.partition(".")
    paise = int(whole) * 100 + int((frac + "00")[:2])
    if paise <= 0:
        raise UserError("error: %s must be more than zero, got %r" % (what, text))
    return "Rs %d.%02d" % (paise // 100, paise % 100)


def text(value, what):
    cleaned = (value or "").strip()
    if not cleaned:
        raise UserError("error: %s is required" % what)
    return cleaned


def checked_date(value, what):
    cleaned = (value or "").strip()
    if not DATE_RE.match(cleaned):
        raise UserError("error: %s needs a date as YYYY-MM-DD, got %r" % (what, value))
    try:
        date.fromisoformat(cleaned)
    except ValueError:
        raise UserError("error: %s is not a real date: %r" % (what, value))
    return cleaned


def build_letter(facts):
    lines = [
        "Subject: claim for consignment %s booked %s with %s"
        % (facts["awb"], facts["booked"], facts["courier"]),
        "",
        "To: %s customer care" % facts["courier"],
        "",
        "I am writing about consignment %s, booked with %s on %s and addressed to me."
        % (facts["awb"], facts["courier"], facts["booked"]),
        "",
        "What was in it: %s." % facts["item"],
        "Value declared and paid for: %s." % facts["value"],
        "What happened: %s." % facts["what"],
        "",
        "What I am asking for: %s of %s within %d days of this letter."
        % (facts["ask"], facts["value"], facts["days"]),
        "",
        "I can provide the invoice, the packaging as received, photographs of the",
        "consignment on arrival, and the booking receipt. Please tell me which of",
        "these you need and where to send them.",
        "",
        "Please reply on %s or %s." % (facts["email"], facts["phone"]),
        "",
        facts["name"],
        facts["place"],
    ]
    return lines


def cmd_letter(args):
    facts = {
        "name": text(args.name, "--name"),
        "place": text(args.place, "--place"),
        "email": text(args.email, "--email"),
        "phone": text(args.phone, "--phone"),
        "courier": text(args.courier, "--courier"),
        "awb": text(args.awb, "--awb"),
        "booked": checked_date(args.booked, "--booked"),
        "item": text(args.item, "--item"),
        "value": money(args.value, "--value"),
        "what": text(args.what, "--what"),
        "ask": args.ask,
        "days": args.days,
    }
    if args.ask not in ASKS:
        raise UserError("error: --ask must be one of %s" % ", ".join(ASKS))
    if args.days < 1 or args.days > 90:
        raise UserError("error: --days must be between 1 and 90, got %d" % args.days)
    lines = build_letter(facts)
    if args.out:
        if os.path.exists(args.out):
            raise UserError("error: %s already exists; pick another name" % args.out)
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        return ["wrote %d lines to %s" % (len(lines), args.out)]
    return lines


def build_parser():
    parser = argparse.ArgumentParser(
        prog="claim-letter",
        description="A plain-text damage or loss claim, filled in from your facts.",
    )
    sub = parser.add_subparsers(dest="command")
    letter = sub.add_parser("letter", help="write the claim")
    letter.add_argument("--name", required=True)
    letter.add_argument("--place", required=True)
    letter.add_argument("--email", required=True)
    letter.add_argument("--phone", required=True)
    letter.add_argument("--courier", required=True)
    letter.add_argument("--awb", required=True, help="the consignment or AWB number")
    letter.add_argument("--booked", required=True, help="booking date, YYYY-MM-DD")
    letter.add_argument("--item", required=True, help="what was in the parcel")
    letter.add_argument("--value", required=True, help="what you paid, in rupees")
    letter.add_argument("--what", required=True, help="what happened, in your words")
    letter.add_argument("--ask", default="refund", help="refund or replacement (default refund)")
    letter.add_argument("--days", type=int, default=15, help="days you are giving them to reply")
    letter.add_argument("--out", help="write the letter to this file instead of printing it")
    letter.set_defaults(func=cmd_letter)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help(sys.stderr)
        return 2
    try:
        for line in args.func(args):
            print(line)
    except UserError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
