# claim-letter

A plain-text damage or loss claim for a courier consignment, filled in from your own facts: who you are, the AWB, what was inside, what you paid, what went wrong, and what you want.

One Python file, no dependencies, no network, no clock reads, and it never sends anything.

## The problem

Razorpay's Fix My Itch list carries this one in **Logistics**: "Why do courier companies lose or damage 5% of packages?", itch score 75.2. Checked on the live list on **2026-12-30** (`razorpay.com/m/fix-my-itch`, ALL PROBLEMS, Logistics filter).

The list is curated by Razorpay from what people submitted. The score is theirs, not a demand survey, and this repo does not claim the problem is big or that anyone asked for this tool.

The first reply from a courier's support desk is usually a form asking for details in a fixed order. A claim that arrives in that order gets answered faster than one written as a paragraph of frustration. This tool writes the letter, with the facts in a fixed order, and leaves the sending to you.

## What it does

```
python3 claim_letter.py letter --name "..." --place "..." --email "..." --phone "..." \
  --courier "Delhivery" --awb "AWB-4471209" --booked 2026-12-20 \
  --item "one wireless mouse" --value 4200 \
  --what "the box arrived crushed" --ask refund --days 15 [--out claim.txt]
```

It prints the letter, or writes it to a file with `--out`. Nothing else: no sending, no templates for other complaints, no legal citation.

## Quick start

```
$ python3 claim_letter.py letter --name "Asha Rao" --place "Pune" --email "asha.rao@example.com" --phone "+91 90000 00000" --courier "Delhivery" --awb "AWB-4471209" --booked 2026-12-20 --item "one wireless mouse and a phone case" --value 4200 --what "the box arrived crushed and the mouse inside was broken" --days 15
Subject: claim for consignment AWB-4471209 booked 2026-12-20 with Delhivery

To: Delhivery customer care

I am writing about consignment AWB-4471209, booked with Delhivery on 2026-12-20 and addressed to me.

What was in it: one wireless mouse and a phone case.
Value declared and paid for: Rs 4200.00.
What happened: the box arrived crushed and the mouse inside was broken.

What I am asking for: refund of Rs 4200.00 within 15 days of this letter.

I can provide the invoice, the packaging as received, photographs of the
consignment on arrival, and the booking receipt. Please tell me which of
these you need and where to send them.

Please reply on asha.rao@example.com or +91 90000 00000.

Asha Rao
Pune
```

## What is in the letter

- A subject line with the consignment number, the booking date and the courier.
- The addressee as `<courier> customer care`.
- One paragraph naming the consignment.
- The facts as labelled lines: what was in it, the value, what happened.
- The ask: refund or replacement, of the stated value, within the number of days you set.
- A list of the evidence you can supply, and a request for the reply address.
- Your reply contacts, your name and your place.

## Limits

- **It is a letter, not legal advice.** It cites no rule, no regulation and no term of carriage, and it does not tell you whether you are entitled to anything. What you are owed depends on the courier's terms, the declared value, and what you can prove.
- Every fact comes from you. The value is what you type, not what the courier will accept, and the days are a deadline you choose, not one the law gives you.
- It does not send, post, upload or email anything. You copy the text into the courier's form or your mail client.
- It refuses to overwrite an existing `--out` file, so a second run cannot silently replace a letter you already edited.
- One letter at a time, no history, no list of claims.
- Python 3.9 or newer. No third-party packages.

## Landscape, checked 2026-12-30

None of these were used, tested or compared; they are what a search for this problem turns up, so that nobody mistakes this repo for the only option.

- **Courier and e-commerce dispute desks** themselves, which publish the claim form and the documents they want.
- **Consumer complaint portals** in India, which take a complaint and forward it.
- **Legal-letter templates and paid drafting services**, which cover a much wider range of disputes.

Those either take your complaint through their own flow or sell you a template set. This repo writes one kind of letter offline, from your facts, in a fixed order, with no account.

## Tests

```
python -m unittest -v
```

13 tests, standard library only. They cover the printed letter and its first and last lines, the replacement ask with a different deadline, a bad ask, days out of range, a value with a comma, a zero value, a bad date, an impossible date, a blank field, a missing required flag, writing to a file, refusing to overwrite, and no command at all.

CI runs the same suite on ubuntu-24.04 and windows-latest with Python 3.9 and 3.13.

## License

MIT. Copyright (c) 2026 Mehul Jhabak.
