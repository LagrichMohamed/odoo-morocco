# Odoo modules for Morocco

Small Odoo modules that fill gaps in Odoo for Moroccan companies.

| Module | What it does | Odoo |
| :-- | :-- | :-- |
| [`l10n_ma_rib`](l10n_ma_rib) | Warns about mistyped RIBs and fills in the bank's name | 20.0 |

![Odoo warning about a mistyped RIB on a supplier](l10n_ma_rib/docs/warning.png)

## Install

Clone this repository, add its folder to your `addons_path`, then install the module you want:

```bash
git clone https://github.com/LagrichMohamed/odoo-morocco.git
odoo-bin --addons-path=addons,odoo-morocco -d your_database -i l10n_ma_rib
```

Every module works with Odoo Community.

## Found a problem?

[Open an issue](https://github.com/LagrichMohamed/odoo-morocco/issues) with the number format that went wrong. Please use a made-up RIB, never a real one.

## License

LGPL-3.0, the same license as Odoo Community. See each module's `LICENSE` file.
