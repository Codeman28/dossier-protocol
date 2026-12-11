# Dossier: Smart Spending Protocol (v2)

Dossier is a spending protocol that banks license and embed in their own apps. It helps students decide on a purchase **before** paying: it knows how much is left for today, steps in when a non-essential payment goes over that amount, and asks every payday whether to move money into savings goals.

Design Thinking project, Group 10, FTU2. Persona: Thùy An, 20.

## Run the demo

Online: https://codeman28.github.io/dossier-protocol/

Or download `Dossier-demo-v2.html` and open it in Chrome or Edge. It is a single file that works offline, with no install.

Click the steps on the left panel, or press the keys:

| Key | Step |
|---|---|
| M | New month: Dossier asks for the month to be set up again |
| P | Money comes into the account: Dossier checks the balance on the device and suggests saving, with goal boosters |
| D | Next day: reminders on schedule |
| N | Remind now, in the mode the user chose |
| Panel "Ngân hàng" | Switch white-label: Dossier, VCSave (Vietcombank), TPSwift (TPBank), Exco (Eximbank); name, colours and home background change |
| T | Quick categorization: Domestic transfer with one-tap category buttons |
| E | Online checkout with the browser extension |
| V | What the Dossier server sees (end-to-end encryption) |
| R | Start over |

## What changed in v2

- Built into the host bank app's home screen; each bank function shows where Dossier appears.
- Smart setup: 12 analysis questions the first time (no income question: money in comes straight from the bank, which runs the Dossier protocol; nothing goes to a Dossier data centre). A demo "Tự động điền thiết lập" button fills sample answers, set up again at the start of every month. Dossier does not read transaction history; the user enters a budget per category.
- Moment check only when the payment is non-essential **and** above today's amount.
- No payday question. When the account holds more than this month's plan still needs, Dossier suggests saving the plan amount and offers boosters ("add 170,000 đ and the concert goal is reached a month sooner"). The check runs on the phone inside the bank app.
- Before any money moves, Dossier shows which term deposit each goal goes into, the rate and the maturity date. A savings tracker shows how much is saved and when each goal is reached.
- Reminders: pick several at once (off track, daily, weekly, goal milestones).
- Several savings goals, plus a surprise fund that can be withdrawn instantly, even before the term ends.
- End-to-end encryption: only the user and the bank can read spending data, not the Dossier vendor.

Details, including the fixes from test round 1 and the encryption design: [PROTOCOL-v2.md](PROTOCOL-v2.md).

## Code layout

```
Dossier-demo-v2.html   built file (the background image is inlined)
src/template.html      source: UI, SAGE v2 engine, E2E, bank core, relay
src/vcb-home.webp      host app background (personal details masked)
src/build.py           inlines the image -> Dossier-demo-v2.html
```

To rebuild after editing: `python src/build.py`

## Disclaimer

Student project. Data is simulated. The bank app backgrounds (Vietcombank, Eximbank, TPBank) only illustrate where the protocol would sit; the product names VCSave, TPSwift and Exco are mock white-label names. This is not an official app of any bank and it is not affiliated with them.
