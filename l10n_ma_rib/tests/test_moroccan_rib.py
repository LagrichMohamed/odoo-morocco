from unittest.mock import patch

from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestMoroccanRib(TransactionCase):
    # Made-up account at Attijariwafa bank (007) with a correct key (96)
    RIB = '007780000123456789012396'
    WRONG_KEY = '007780000123456789012397'

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.supplier = cls.env['res.partner'].create({
            'name': 'Atlas Fournitures',
            'country_id': cls.env.ref('base.ma').id,
        })

    def onchange(self, number, **values):
        account = self.env['res.partner.bank'].new({
            'partner_id': self.supplier.id,
            'account_number': number,
            **values,
        })
        return account, account._onchange_moroccan_rib()

    def create_account(self, number, **values):
        return self.env['res.partner.bank'].create({
            'partner_id': self.supplier.id,
            'account_number': number,
            **values,
        })

    def quick_create(self, number):
        Bank = self.env['res.partner.bank'].with_context(default_partner_id=self.supplier.id)
        with patch.object(type(self.env.user), '_bus_send') as bus_send:
            account_id, _name = Bank.name_create(number)
        return Bank.browse(account_id), bus_send

    def test_correct_rib_in_every_format(self):
        for number in (
            self.RIB,
            '007 780 0001234567890123 96',
            '007-780-0001234567890123-96',
            'MA64' + self.RIB,
            'ma64 0077 8000 0123 4567 8901 2396',
        ):
            with self.subTest(number=number):
                account, warning = self.onchange(number)
                self.assertFalse(warning)
                self.assertEqual(account.bank_name, 'Attijariwafa bank')

    def test_mistyped_rib_warns(self):
        for number in (self.WRONG_KEY, 'MA64' + self.WRONG_KEY, 'MA65' + self.RIB, self.RIB[:-1], self.RIB + '1', 'RIB'):
            with self.subTest(number=number):
                account, warning = self.onchange(number)
                self.assertTrue(warning)
                self.assertFalse(account.bank_name)

    def test_accounts_outside_morocco_are_left_alone(self):
        account, warning = self.onchange('FR7630006000011234567890189')
        self.assertFalse(warning)
        self.assertFalse(account.bank_name)
        account, warning = self.onchange('123456', country_id=self.env.ref('base.us').id)
        self.assertFalse(warning)

    def test_bank_name_typed_by_the_user_is_kept(self):
        account, _warning = self.onchange(self.RIB, bank_name='My bank')
        self.assertEqual(account.bank_name, 'My bank')
        self.assertEqual(self.create_account(self.RIB, bank_name='My bank').bank_name, 'My bank')

    def test_bank_name_follows_the_rib(self):
        account, _warning = self.onchange(self.RIB, bank_name='CIH Bank')
        self.assertEqual(account.bank_name, 'Attijariwafa bank')

    def test_create_fills_in_the_bank_name(self):
        self.assertEqual(self.create_account(self.RIB).bank_name, 'Attijariwafa bank')
        self.assertFalse(self.create_account(self.WRONG_KEY).bank_name)

    def test_quick_create_warns(self):
        _account, bus_send = self.quick_create(self.WRONG_KEY)
        bus_send.assert_called_once()
        self.assertEqual(bus_send.call_args.args[0], 'simple_notification')

    def test_quick_create_accepts_a_correct_rib(self):
        account, bus_send = self.quick_create(self.RIB)
        bus_send.assert_not_called()
        self.assertEqual(account.bank_name, 'Attijariwafa bank')
