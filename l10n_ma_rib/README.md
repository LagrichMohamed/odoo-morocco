# Morocco - RIB check

An Odoo 20 module that catches mistyped Moroccan RIBs before they reach a payment.

Odoo saves any bank account number you type. For accounts in Morocco, this module checks the RIB and tells you when it looks wrong.

![Odoo warning about a mistyped RIB on a supplier](docs/warning.png)

## What it does

- **Warns about a mistyped RIB**, in the bank account form and when you create the account straight from a contact.
- **Fills in the bank's name** from the first three digits. It never replaces a name you typed yourself.
- **Reads the usual formats**: spaces, dashes, dots, or an IBAN starting with `MA64`.
- **Leaves foreign accounts alone.** It only checks accounts whose bank country is Morocco, and skips other countries' IBANs.

It warns but doesn't block, so you can still save the account.

A correct key only means the number is well formed. It doesn't prove that the account exists or who owns it.

![The bank's name filled in from the RIB](docs/bank-name.png)

## Install

1. Copy `l10n_ma_rib` into a folder listed in your `addons_path`.
2. Restart Odoo with `-d your_database -i l10n_ma_rib`.

It only needs Odoo's `account` module, so it works with Odoo Community.

## How the check works

A RIB has 24 digits: 3 for the bank, 3 for the city, 16 for the account and 2 for the key.

The key is `97 - (first 22 digits followed by 00) mod 97`. If the last two digits are different, something was mistyped.

## Run the tests

```bash
odoo-bin -d your_database -u l10n_ma_rib --test-tags /l10n_ma_rib --stop-after-init
```

## Related

[morocco-business-kit](https://github.com/LagrichMohamed/morocco-business-kit) does the same checks, and more, for Laravel.

## License

LGPL-3.0
