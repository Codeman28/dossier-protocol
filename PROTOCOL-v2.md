# Dossier v2: protocol changes after test round 1

Demo: `Dossier-demo-v2.html` (one self-contained file, works offline). Source: `src/template.html`, build with `python src/build.py`.

## 1. Position in the host app

- The bank's home screen is kept as it is (VCB Digibank screenshot). Dossier is a module the bank inserts between the account block and "Chức năng ưa thích".
- Each bank function opens its own (mock) bank screen, with the Dossier hook placed inside it:

| Bank function | Dossier hook |
|---|---|
| QR (top and centre) | Block on the bank's confirm screen: category, amount left, check |
| Chuyển tiền trong nước | Asks what the transfer is for; "Chia trước khi đi" shortcut |
| Digishop, Đặt vé xem phim | Same block on the confirm screen |
| Nạp tiền ví điện tử | Asks which category the top-up is for |
| Nạp Data, Nạp tiền điện thoại | Information line only (essential) |
| Lịch sử giao dịch | User tags untagged payments; manual cash entry |
| Tài khoản & Thẻ | Surprise fund and one account per goal |
| Sản phẩm | Saving products suggested by the plan |
| Cài đặt | Dossier reminders, privacy, on/off |
| Notification bell | Dossier notification inbox |

- The bank licensing console (bank view) has been removed.

## 2. New requirements

| Requirement | v2 behaviour |
|---|---|
| More questions in Smart Analysis | 5 → 12 the first time (fixed costs, 6 categories, events this month, habits, goals, reminders, PIN); 11 every month. Money in (received this month and the usual monthly amount) is supplied by the bank app itself. The payday question was dropped after feedback: students rarely know the exact day. |
| Set up again every month | Day 1 of each month: notification, card shows "Cần làm", reminder every day until done. Until then the previous month's budget is used and labelled as such |
| No automatic analysis | Dossier no longer reads transaction history. The user enters a budget per category. Payments are tagged by the user (one tap) at checkout; untagged ones are listed in Lịch sử giao dịch; cash is entered by hand |
| Regular reminders | Start of month, money arriving with room to save, daily reminder while setup is missing, 3 days before month end, mid-month summary, category at 80 % / 100 %, untagged payments, waited item after 1 h, plus the user's chosen mode (only when off track by default / daily / weekly) and time |
| Moment check | Shown only when the payment is **non-essential AND above today's amount**. Otherwise one information line. No more A/B |
| Several saving goals | User adds any number of goals (name, amount, months). The surplus is shared by need per month; each goal gets its own product and account |
| Surprise fund | After the analysis: "Dossier suggests X (30 % of the surplus, until one month of essentials) + you add Y → save X+Y per month?" Yes/No. 1-month term, **early withdrawal at any time, money arrives instantly**, no partner hospital check |

## 3. Fixes from the test (Table 12)

| Problem (round 1) | v2 change |
|---|---|
| Check slows payment (Q09) | No modal: one block above the bank's own confirm button; one tap pays, "Đợi 1 giờ" is second |
| Privacy screen unclear (Q14) | Three plain cards first (stays on phone / bank sees / Dossier does not do); vault, key, ledger under "Chi tiết kỹ thuật" |
| Not native (Q15, Q16) | Bank colours (navy, lime), Vietnamese copy, "Dossier · từ VCB Digibank" on every block, lives inside bank screens |
| Buffer unclear (Q12) | Replaced by the surprise fund: one plain sentence, instant withdrawal, no claims |
| "Not now" neutral (Q07) | "Không sao. Bạn muốn cho biết lý do không? (không bắt buộc)" + visible "Bỏ qua"; no push to save |
| Analysis unclear (Q04) | One plain sentence on top ("You spend most on…, X left to save") |
| Setup hard (Q19) | "Câu x/n · còn y câu", PIN explanation folded away, monthly answers pre-filled |
| Nudge annoying (Q13) | Default "only when off track", user picks the time |
| Split average (Q11) | Group and head count pre-filled from the chat, message shown first |
| Small notification | Large banner: app name, bold title, body, action buttons |

## 4. What a licensing bank has to provide (changed)

- Not needed any more: read access to transaction history, MCC classification, cohort statistics.
- Still needed: accounts and saving products API, a hook in the payment confirm screen (amount, payee, merchant type), push notifications, a slot on the home screen, device key registration and the signed consent endpoint.
- New: an instant early-withdrawal rule for the surprise-fund term deposit.
- Trade-off: less data and easier compliance, but more work for the user (monthly setup, tagging). Numbers are only as good as what the user enters, so reminders carry more weight.
- New for end-to-end encryption: an ECDH P-256 key pair kept in the bank's HSM, with the public key pinned in the bank app; a device-key registration through the bank app's own logged-in session; a decrypt-and-execute step at the bank.

## 5. End-to-end encryption: the Dossier vendor cannot read spending data

Three parties: the **user's phone** (Dossier SDK inside the bank app), the **Dossier relay** (run by the vendor), the **bank core**. Only the phone and the bank hold keys.

**Envelope** (one per vault backup or money decision):

| Part | Content | Who can open it |
|---|---|---|
| `body` | AES-256-GCM(DEK, data), a fresh random 256-bit DEK each time | anyone holding the DEK |
| `bank` | DEK wrapped with KEK = HKDF-SHA-256(ECDH-P256(ephemeral key, bank public key)) | the bank only (private key in its HSM) |
| `user` | DEK wrapped with PBKDF2-SHA-256(PIN, 210,000 rounds) | the user only (vault backup) |

**Money decisions** (save the plan amount or a booster, decline, withdraw from the surprise fund, turn on or off):
1. The phone puts the action, amount, goals, a nonce and the time inside the envelope, sealed for the bank only.
2. The phone signs the whole envelope with the device key (ECDSA P-256, Secure Enclave or Android Keystore).
3. The relay checks the signature and the time, writes the envelope into a hash-chained ledger and forwards it. It sees only the device id, the time and ciphertext.
4. The bank checks the signature again (it does not trust the relay), decrypts, checks that the inner device id and time match the envelope, rejects a reused nonce, then moves the money.

**Why the vendor cannot cheat:**
- **Swap in its own key:** not possible. The bank public key comes with the bank app (pinned in the binary), never from the relay. The device key reaches the bank through the bank app's own logged-in session.
- **Alter or forge a decision:** the signature covers every field (deep canonical JSON), and AES-GCM fails on any changed byte.
- **Replay a decision:** the bank keeps used nonces, and the relay rejects envelopes older than 5 minutes.
- **Read old data:** each envelope has its own DEK and ephemeral key, so one leaked key opens only one envelope.

**In the demo:** step 8, "Máy chủ Dossier thấy gì" (key V), shows side by side everything in the vendor's database (ciphertext only) and what the bank decrypts. Tests run in the browser: the vendor database contains no amount, category, goal name or action; a tampered envelope is rejected; the vault opens with the right PIN and not with a wrong one.

**Limits to state honestly:** the bank sees the user's plan (as required). The SDK code itself comes from the vendor, so the bank should review and sign each SDK release, or build it from audited source. Otherwise a malicious update could leak data before encryption.

## 6. Saving offers from the account balance (replaces the payday question)

Dossier no longer asks for a payday. Instead, each time money comes into the account (and every few days), the Dossier engine inside the bank app works out how much can be saved:

| Step | Rule |
|---|---|
| Balance | read from the bank app on the phone |
| Keep for this month | this month's planned spending (the user's own budgets) minus what has already gone out this month |
| Cushion | 100,000 đ kept aside |
| Can save | balance − keep − cushion, rounded down to 10,000 đ |
| Plan part | this month's planned saving, if not sent yet |
| Booster part | anything left over (shown when it is at least 50,000 đ) |

Boosters work like a "speed-up" offer in a game: for each goal Dossier shows the smallest extra deposit that brings it 1 or 2 months forward, or completes it now (for example "+170,000 đ: 1 month sooner, reached 5/2027"). The user can pick one per goal or skip. A booster goes into the same term deposit as the goal, or into flexible savings if it is below that product's minimum.

**Where it runs:** the engine runs on the device inside the bank app, authorised by the bank. The balance and the plan never leave the phone in readable form. When the user agrees, the order (plan part, boosters, goals) is sealed end-to-end for the bank and signed on the device. The Dossier relay only forwards the sealed order and cannot read it.

## 7. Quick categorization and the information flow

Manual expense entry is removed. On the bank's Domestic transfer screen, the "Phân loại giao dịch" field becomes a highlighted grid of one-tap buttons (Ăn uống, Thiết yếu, Giải trí, Mua sắm, Học tập, Đi lại, Hoá đơn, Khác). Each button shows what is left in that budget, and the selected one shows the balance after this payment. Categorizing is part of paying, with no extra step.

Information flow:
1. The user enters budgets and goals; data is encrypted on the device as it is entered. Money in comes straight from the bank app (`GET /bank/inflow`), never from a Dossier server.
2. The Dossier engine, shipped inside the bank app and authorized by the bank, analyses it on the device.
3. When the user confirms a saving order, the order (amount, product, choices) is encrypted and signed on the device; the Dossier relay forwards it to the bank.
4. When the user opens savings progress, Dossier forwards a signed request to the bank; the bank replies sealed to a one-time key of that phone (`POST /relay/v2/progress`).
5. The relay only forwards encrypted packages. It holds no keys and commits not to read them.

## 8. Living first, then saving

- Day-to-day spending (meals, snacks and drinks, transport, entertainment) shares one daily amount: what is left in each of those categories, spread evenly over the days left in the month, today included. Days with less spending roll the difference into the following days. Shopping and study are monthly pockets and do not reduce the daily amount; a shopping payment is checked against what is left in shopping.
- Meals are never planned below 40,000 đ a day (two simple student meals). If the user's food budget is lower, Dossier raises it and takes the difference out of savings, so goals take longer.
- The default plan level is "Nhẹ nhàng": budgets stay as the user set them. "Cân bằng" and "Quyết tâm" cut only entertainment, shopping and snacks by 10% or 20%, never meals or transport.
- The home and hub screens show today's amount with a per-category breakdown ("Hôm nay tiêu thế nào cho hợp lý").
