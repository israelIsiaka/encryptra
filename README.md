# Encryptra

**Protect the people you serve.**

A free desktop app for Windows, macOS and Linux that lets NGO staff use AI tools without exposing the people they serve, and protect sensitive files with their own keys.

Website and downloads: **[getencryptra.com](https://getencryptra.com)**

Everything happens on the staff member's computer. There is no server, no account and no internet connection involved.

## What it does

| Section | What staff do |
|---|---|
| **Hide Details** | Paste a case note, or open a Word, PDF, Excel, CSV or text file. Personal details and protected topics (see the list below) are found and listed for review. Untick anything that is safe, select anything missed, then copy the safe version, or save it as a Word, PDF, Excel, CSV or text file (the same type as the original) to upload to any AI tool. A safe PDF is a new file, so the original's metadata, attachments and form fields are not carried over. |
| **Restore Details** | Paste the AI's reply, or open it as a file of any type Hide Details opens. Codes such as `[PERSON_1]` are replaced with the real details again. Works days later, because the codes are kept in the key vault. |
| **Protect Files** | Drop any file to encrypt it (`.encryptra`), or lock a PDF with a password that opens in any PDF reader. Drop a protected file to open it again. Every file gets its own key. |
| **Safe Photos** | Open a photo to remove the hidden details phones record, such as the GPS location, camera and date. Drag across faces, name tags or signs to blur them, then save a safe copy. |
| **Shortcuts in other apps** | Copy text in Word, email or a browser and press the Hide shortcut. A small window shows the copied text. **Hide Details** replaces what was found with codes, leaving possible names unticked for staff to check, and **Copy Safe Version** copies the result. Copy the AI's reply and press the Restore shortcut to fill the real details back in. Each person picks their own keys after creating their master password, or later in **Settings › Shortcuts**. On Linux, add two system keyboard shortcuts that run `encryptra --hide` and `encryptra --restore`. **Settings › Shortcuts** shows the exact commands. |
| **Keys** | Every key, PDF password and hidden-details record, listed by file name and searchable. Copy, export, import, or show the protected file in Finder or File Explorer. Set a delete date so a key is destroyed when it is no longer needed. |
| **Tour** | A short step-by-step tour of each part of the app opens after unlocking, the first 4 times the app is opened. Skip it at any step, tick **Don't show this again** to stop it, or take it again from the **Help** menu. |

Example:

```
Original:  Hadiza Ibrahim (0803 555 1234) at Zamfara Shelter needs clean water.
Sent:      [PERSON_1] ([PHONE_1]) at [PLACE_1] needs clean water.
```

## What counts as personal and protected data

The app looks for every category of personal data that can be recognised in text. It follows the **Nigeria Data Protection Act 2023**, the **GDPR** (Articles 4, 9 and 10), the **HIPAA Safe Harbor** list of 18 identifiers, and humanitarian data guidance. Each group can be switched off in **Settings › Hiding**.

### Personal identifiers (hidden by default)

| Group | What is found | How it is checked |
|---|---|---|
| **Names** | Names from the NGO's own records (including first names or surnames on their own), names after titles (Mr, Mrs, Ms, Dr, Mallam, Alhaji, Alhaja, Hajiya, Chief, Pastor, Engr, and European titles such as Herr, Frau, Monsieur, Mme, Señora, Don, Signora, Dhr, Pani and Senhora), names after "my name is" in English, French, German, Spanish, Italian, Dutch, Polish, Portuguese, Swedish, Danish and Finnish. European spellings are recognised: accented letters ("Élodie", "Łukasz"), O'Brien and McDonald, and name particles ("van der Berg", "de la Cruz", "Seán Ó Briain"). About 370 common European first names are also suggested on their own ("Sophie said…") | Your records are matched exactly. Names after a title are ticked. Other capitalised names and common first names are listed unticked for staff to confirm |
| **Phone numbers** | Nigerian mobiles (0803…, +234 803…), international numbers, grouped numbers, and numbers written the local way in France (06 12 34 56 78), the UK (07700 900123), Germany and Austria (0151 23456789), Italy (333 1234567) and Spain (612 345 678) | Pattern |
| **Email addresses** | Any email address | Pattern |
| **Government and organisation IDs** | NIN, BVN, Nigerian passport, driver's licence, voter number (VIN), tax ID (TIN), UNHCR and refugee case numbers, US Social Security numbers, UK National Insurance numbers, passport machine-readable lines. European ID numbers: Spanish DNI and NIE, French social security number (NIR), Italian tax code (codice fiscale), Swedish personnummer and Danish CPR, Finnish personal identity code, Irish PPS number, Romanian CNP, Belgian national number, Polish PESEL and other 11-digit numbers, EU VAT numbers. Also any number written after a label such as *passport*, *case*, *file*, *ref*, *patient*, *hospital*, *MRN*, *member*, *beneficiary*, *household*, *ration card* or *tag*, or a European label such as *DNI*, *NIF*, *Personalausweis*, *carte vitale*, *codice fiscale*, *BSN*, *PESEL*, *CPR* or *PPSN* | Pattern. European numbers with a check digit or letter (DNI, NIE, NIR, CNP, PPSN, Finnish and Belgian numbers) must pass it, and a Nordic number must start with a real date. Labelled numbers must contain a digit, and a plain year is ignored |
| **Bank and payment details** | Nigerian bank accounts (NUBAN), IBANs, payment card numbers | IBANs must pass the mod-97 check, and card numbers the Luhn check |
| **Dates** | Dates in any common format, including dates of birth, and dates written in French, German, Spanish, Italian, Dutch, Portuguese and Polish ("12. März 2024", "3 de mayo de 1990") | Pattern |
| **Addresses and locations** | Street addresses ("No. 12 Adeola Odeku Street", "Hauptstraße 12", "12 rue de Rivoli", "Via Roma 10", "Calle Mayor 5"), GPS coordinates, UK postcodes, US ZIP codes, European postcodes followed by a town ("10115 Berlin", "1012 AB Amsterdam", "00-950 Warszawa"), Irish Eircodes, plus codes, and places from the NGO's records (camps, shelters, villages) | Pattern and your records. A European street address needs a house number |
| **Countries, states and regions** | Every country, and every state, province, region and county in the world (ISO 3166, about 5,000 names), including Nigeria's 36 states, the FCT and the 6 geopolitical zones, and UK councils | Listed for staff to decide, not ticked: on their own they rarely point to one person, and the AI often needs them. Names that are also ordinary words or first names (Delta, Plateau, Georgia) count only next to a word like State or Zone, or after "from" or "in" |
| **Vehicle plates** | Nigerian, French and Italian (AB-123-CD), Spanish (1234 BCD), German (B-AB 1234) and UK (AB12 CDE) number plates | Pattern |
| **Online identifiers** | Web links, social media handles, IP addresses, phone IMEIs, device MAC addresses, Bitcoin and Ethereum wallet addresses | IP addresses must be valid |

### Protected topics (listed for staff to decide)

These are the *special categories* that the law treats as sensitive: **NDPA 2023 section 30**, **GDPR Articles 9 and 10**, and safeguarding practice. They are highlighted and listed but **not ticked automatically**. The AI often needs the topic ("needs legal aid for an asylum case") once the person is hidden, so a staff member decides each time. The status bar warns when protected topics are left visible.

| Topic | Examples of what is flagged |
|---|---|
| Health | HIV status, TB, pregnancy, miscarriage, disability, mental health, fistula, sickle cell, medication, dementia, autism, dialysis, chemotherapy, infertility |
| Sexual life or orientation | LGBTQ+ terms, sexual orientation, gender identity, sex work |
| Violence and abuse | rape, sexual assault, defilement, FGM, domestic violence, GBV, child or forced marriage, trafficking |
| Religion or belief | Muslim, Christian, Catholic, Ahmadiyya, Shia, Sunni, apostate, Jewish, Orthodox, Protestant, Hindu, Buddhist, Sikh, Yazidi, Alevi |
| Ethnic origin | Hausa, Fulani, Yoruba, Igbo, Kanuri, Tiv, Ijaw, Rohingya, Roma, Sinti, Traveller, Kurdish, Amazigh, Uyghur, Hazara, tribe, indigene, ethnic minority |
| Political opinion | party membership, named parties, activist, separatist |
| Criminal record | arrested, convicted, detained, criminal record, ex-combatant, named armed groups |
| Immigration status | asylum seeker, undocumented, deported, stateless, IDP, residence permit, subsidiary protection, Dublin transfer, detention centre, sans-papiers |
| Biometric or genetic | fingerprints, biometrics, iris scan, DNA, genotype, blood group |
| Trade union | trade union, union member, NLC, ASUU |

Spreadsheet columns with headings such as *religion*, *ethnicity*, *diagnosis*, *HIV status*, *disability* or *incident* are suggested as **hide the whole value**.

### Details that can still identify someone

Hiding the name is not always enough. The app also warns about:

- **Descriptions in text** that point to one person: "the only blind woman in the camp", "the village head", "wife of the chief imam". Ages ("aged 34", "a 7-year-old", "82 años") are listed the same way, because an age narrows down who someone is. "She is 34" is left alone. They are listed unticked under *Identifying description* for staff to decide, like protected topics.
- **Spreadsheet rows that stand out.** After the columns are chosen, the app counts rows whose mix of visible columns (age, sex, number of children and so on) is shared by fewer than 3 people. Staff see which columns make people stand out and can choose **Change Columns** to hide one of them.

### What cannot be found automatically

Voice recordings, handwriting, faces in photos (staff mark them by hand in Safe Photos), and identifying descriptions worded in ways the app's list does not cover cannot be recognised automatically. This is why **a person always reviews** the highlighted text before anything is copied. The full catalogue is in [`encryptra/core/pii.py`](encryptra/core/pii.py).

### How details are found

Spreadsheets have no fixed layout, so the app does not rely on column names alone.

1. **The NGO's own records.** When a spreadsheet is opened, staff confirm which columns hold names, places, phones and so on. Suggestions are pre-filled from column names and contents. Every value in those columns is then hidden wherever it appears, including inside free-text notes. This also covers Hausa, Yoruba, Igbo and other names that general-purpose name detectors miss.
2. **Fixed patterns.** Every identifier in the table above, with validity checks where they exist.
3. **Possible names.** Names after titles such as Mr, Mrs, Mallam, Alhaji or Hajiya are ticked automatically. Other capitalised word pairs are listed unticked for staff to confirm.
4. **Staff review.** Nothing leaves the app until a person has seen the highlighted text.

Settings hold an organisation-wide "always hide" list and a "never hide" list.

### How well it finds details

Tested on 50 made-up case notes containing 142 personal details, each marked by hand ([`tests/benchmark`](tests/benchmark)). The notes are pasted text, so no spreadsheet columns are used. The ranges are 95% confidence intervals.

| | Precision | Recall | F1 | F2 |
|---|---|---|---|---|
| **Highlighted for review** (ticked or not) | 95% (89–98%) | 78% (71–84%) | 0.86 | 0.81 |
| **Hidden with no changes by staff** (ticked) | 100% (95–100%) | 51% (43–59%) | 0.68 | 0.57 |

- **Precision** is the share of highlights that really are personal details.
- **Recall** is the share of personal details that were highlighted.
- **F2** weights recall twice as much as precision, because a missed detail is a leak.

All 48 phones, emails, IDs, bank and card numbers, dates, plates and online identifiers were found. The details still missed are all names and places: 67% of names are highlighted and 21% are ticked on their own. Names after a title are ticked. Single first names with no title, and names written in lower case, are the usual misses. This is why staff review every note.

The figures are only a guide. There are few notes, the same team wrote the notes and the detector, and kinds with only a few examples (cards, plates) prove little on their own. To score the current code, run `python tests/benchmark/score.py --show`. A test fails if the scores drop below these figures.

## Security design

- **Key vault.** One file in the user's app-data folder, readable only by that user. It is encrypted with AES-256-GCM under a key derived from the master password with scrypt (N=2^17, r=8, p=1). It is written atomically and the previous copy is kept, so a crash cannot lose keys. After a password change, the kept copy is re-saved under the new password. Only one copy of the app runs per user, so two windows can never overwrite each other's keys.
- **Auto-lock.** The vault locks after a period of no activity (10 minutes by default). Open text and the key list are cleared from the screen. Locking waits for any file being encrypted to finish.
- **Delete dates.** In **Settings › Security**, hidden-details records and file keys can be destroyed automatically after a number of days (off by default). Once a hidden-details record is gone, the AI's replies can no longer be filled in, so the people in them stay hidden for good. Once a file key is gone, that file can never be opened. Expired keys are destroyed when the vault is next unlocked, from the vault and from its kept previous copy. Backups made earlier still hold them.
- **Safe photos.** A photo is redrawn into a brand-new image, so EXIF, GPS, XMP and PNG text are not carried over. The phone's rotation is applied first. Blurred areas become about 6 × 6 blocks. The original is never changed.
- **Encrypted files (`.encryptra`).** Each file has its own random 256-bit key. Contents are encrypted with AES-256-GCM in 1 MB chunks. Each chunk is authenticated together with the file header, its position and an end-of-file flag, so tampering, reordering or truncation is detected. The format is byte-identical on Windows and macOS.
- **Locked PDFs.** Standard PDF AES-256 encryption with a random 20-character password and a separate random owner password.
- **Keys are saved before files are written.** A protected file can never exist without its key. Originals are never changed or deleted.
- **Safe Word copies.** These are written as new documents, not edited copies, so tracked changes, comments and author properties from the original cannot leak.
- **Sharing.** To let a colleague open a file, send the file and, separately (by phone or SMS), its key (`ENCRYPTRA1:…`) or PDF password.
- **Clipboard.** Copied keys and passwords are removed from the clipboard after 60 seconds. On Windows they are also kept out of clipboard history and cloud clipboard sync.
- **Shortcuts in other apps.** The app registers only the two shortcuts staff choose, using `RegisterHotKey` on Windows and `RegisterEventHotKey` on macOS. It installs no keyboard hook, never sees other keys, never reads other apps' windows, and needs no Accessibility or administrator permission. Text is read from the clipboard only when a shortcut is pressed. A shortcut must use two modifier keys, so it cannot take a common key such as Ctrl+L away from other apps. If the app is locked, the window asks for the master password first. Each quick hide is saved in the key vault like any other. The safe version replaces the real text on the clipboard. The restored text is removed after 60 seconds and, on Windows, kept out of clipboard history. While shortcuts are on, closing the window keeps the app running in the menu bar or notification area. Choose Quit there to close it.
- **Untrusted files.** File names inside encrypted files are cleaned, so they cannot write outside the chosen folder. Damaged files are rejected before memory is used. Spreadsheets are parsed with `defusedxml`.
- **Checks on every change.** The tests (including tamper, wrong-key and false-alarm cases), the `ruff` linter with security rules, and `pip-audit` for known vulnerabilities in dependencies run on Windows, macOS and Linux for every push. Dependabot proposes dependency updates, and is held to Qt 6.8 for compatibility.

> If the master password is lost and there is no backup, protected files cannot be opened. Use **Settings › Security › Back Up Keys**.

## Compatibility

| | Supported |
|---|---|
| Windows | Windows 10 version 1809 or later, Windows 11, 64-bit |
| macOS | macOS 12 Monterey or later, Apple Silicon and Intel (separate downloads) |
| Linux | 64-bit (x86_64) desktop with glibc 2.35 or later, such as Ubuntu 22.04, Debian 12 or Fedora 36 and later |

The app is built on Qt 6.8 LTS on purpose: later Qt versions require macOS 14.4 or later and are dropping Windows 10, which would exclude many NGO computers.

## Installing

Download the installer for your computer from [getencryptra.com](https://getencryptra.com) or the [latest release](https://github.com/israelIsiaka/encryptra/releases/latest). The file names stay the same from one version to the next.

- **Windows.** Run `Encryptra-Windows-Setup.exe`. Administrator rights are not needed. Until the app is code-signed, Windows may show *Windows protected your PC*. Choose **More info › Run anyway**.
- **macOS.** Open the `.dmg` and drag the app to Applications. Until the app is notarised by Apple, the first launch is blocked. Open **System Settings › Privacy & Security** and choose **Open Anyway**.
- **Linux.** Unpack `Encryptra-Linux-x86_64.tar.gz` and run `./install.sh` in the unpacked folder. It installs for your user only (no `sudo`) and adds Encryptra to the applications menu. If it does not start on Ubuntu or Debian, install one missing system library: `sudo apt install libxcb-cursor0`. To remove the app, run `./install.sh --uninstall`. Your keys are kept.

## Building from source

Requires Python 3.12.

```bash
python -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt   # Windows: .venv\Scripts\python
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m ruff check .                              # lint, including security rules
.venv/bin/python run.py                                       # run the app
.venv/bin/python packaging/build.py                           # build the installer for this OS
```

PyInstaller cannot cross-build. Build the Windows installer on Windows (needs [Inno Setup 6](https://jrsoftware.org/isdl.php)), the macOS disk image on a Mac, and the Linux archive on Linux (Ubuntu 22.04, so it runs on newer systems too). The **Build installers** GitHub Action builds all four (Windows, Apple Silicon, Intel, Linux) on demand. When a `v*` tag is pushed, it also drafts a release with the installers and their SHA-256 checksums.

After editing `packaging/icon.svg`, run `python packaging/make_icons.py`.

## Project layout

```
encryptra/
  core/        PII catalogue, masking, key vault, file encryption, PDF lock, file reading (no UI code)
  ui/          one module per section, plus settings and the lock screen
  app.py       main window, menus, auto-lock, files opened from Finder or File Explorer, menu bar icon
  hotkeys.py   shortcuts that work in other apps (Windows and macOS system calls; on Linux, system shortcuts run `encryptra --hide`)
packaging/     PyInstaller recipe, Windows installer script, Linux install script, icons, build script
tests/         tests (pytest)
docs/          the website (getencryptra.com), served by GitHub Pages
```

## Known limits

- Protected-topic lists are in English, with Nigerian terms. Add local-language words to **Always hide** in Settings.
- Name detection is rule-based. It does not use a machine-learning model, which would add several hundred MB to the download. The NGO's own records and staff review cover most of the gap.
- Word and PDF formatting is not kept in safe or restored copies, by design. Only the text is.
- Scanned PDFs, which are pictures of pages, are refused because the app has no text recognition (OCR). PDFs locked with a password must be saved without the password first.
- Copying text puts it on the clipboard before the app sees it, so Windows clipboard history (Win+V) and Apple's Universal Clipboard may keep the original. Turn both off on shared computers.
- Shortcut letters follow their position on a US keyboard. On AZERTY or QWERTZ keyboards a shortcut may use a different letter from the one shown.
- Unsigned builds show a security warning on first launch. Code signing costs about USD 100 to 300 a year on Windows and USD 99 a year for Apple.

## Licence

Copyright © 2026 Israel Isiaka.

Encryptra is free for everyone, including non-profit organisations. It is free software under the [GNU General Public License v3](LICENSE). You may use, study, share and change it. If you share a changed version, you must share its source code under the same licence. It comes with no warranty.
