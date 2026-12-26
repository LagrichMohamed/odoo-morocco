import re

from odoo import api, models

from .moroccan_banks import MOROCCAN_BANKS


class ResPartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    @api.onchange('account_number', 'country_id')
    def _onchange_moroccan_rib(self):
        rib = self._get_moroccan_rib()
        if rib is None:
            return
        problem = self._get_rib_problem(rib)
        if problem:
            return {'warning': {'title': self.env._("Check this RIB"), 'message': problem}}
        # Replace a name we filled in ourselves, but never one the user typed.
        if not self.bank_name or self.bank_name in MOROCCAN_BANKS.values():
            self.bank_name = MOROCCAN_BANKS.get(rib[:3])

    @api.model_create_multi
    def create(self, vals_list):
        accounts = super().create(vals_list)
        for account in accounts.filtered(lambda account: not account.bank_name):
            rib = account._get_moroccan_rib()
            if rib and rib[:3] in MOROCCAN_BANKS and not account._get_rib_problem(rib):
                account.bank_name = MOROCCAN_BANKS[rib[:3]]
        return accounts

    @api.model
    def name_create(self, name):
        """Quick create skips the form and its onchange, so warn with a notification."""
        result = super().name_create(name)
        rib = self.browse(result[0])._get_moroccan_rib()
        problem = rib is not None and self._get_rib_problem(rib)
        if problem:
            self.env.user._bus_send('simple_notification', {
                'type': 'warning',
                'title': self.env._("Check this RIB"),
                'message': problem,
                'sticky': True,
            })
        return result

    def _get_moroccan_rib(self):
        """Return the RIB without separators or its IBAN prefix, or None if this isn't a Moroccan account."""
        number = re.sub(r'[\W_]', '', self.account_number or '').upper()
        if not number or self.country_id.code != 'MA':
            return None
        is_iban = re.match(r'[A-Z]{2}[0-9]{2}', number)
        if is_iban and not number.startswith('MA'):
            return None
        # Every Moroccan IBAN is MA64 followed by the RIB.
        return number.removeprefix('MA64')

    @api.model
    def _get_rib_problem(self, rib):
        """Explain what is wrong with the RIB, or return False if it is well formed."""
        if not re.fullmatch(r'[0-9]{24}', rib):
            return self.env._("A Moroccan RIB has exactly 24 digits. This number doesn't.")
        key = 97 - int(rib[:22] + '00') % 97
        if int(rib[22:]) != key:
            return self.env._("The last two digits don't match the rest of the number, so it is probably mistyped.")
        return False
