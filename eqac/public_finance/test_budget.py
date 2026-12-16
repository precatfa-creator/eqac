from unittest import TestCase

from eqac.public_finance.budget import BudgetBalance


class TestBudgetBalance(TestCase):
	def test_build_example(self):
		unit = 1000
		balance = BudgetBalance(
			original=1_000_000 * unit,
			supplementary=100_000 * unit,
			transfers_in=50_000 * unit,
			transfers_out=75_000 * unit,
			reserved=50_000 * unit,
			committed=200_000 * unit,
			unpaid=100_000 * unit,
			disbursed=300_000 * unit,
		)
		self.assertEqual(balance.revised, 1_075_000 * unit)
		invoiced = balance.advance("committed", 50_000 * unit)
		self.assertEqual((invoiced.committed, invoiced.unpaid), (150_000 * unit, 150_000 * unit))
		paid = invoiced.advance("unpaid", 50_000 * unit)
		self.assertEqual((paid.unpaid, paid.disbursed), (100_000 * unit, 350_000 * unit))
		for snapshot in (balance, invoiced, paid):
			self.assertEqual(snapshot.available, 425_000 * unit)

	def test_partial_reservation(self):
		before = BudgetBalance(10, reserved=5, committed=2)
		after = before.advance("reserved", 1)
		self.assertEqual((after.reserved, after.committed, after.available), (4, 3, 3))
		self.assertEqual(before.reserved, 5)

	def test_funding_is_separate(self):
		balance = BudgetBalance(100, authorized=60, released=25, disbursed=20)
		self.assertEqual((balance.available, balance.remaining_release), (80, 5))

	def test_overrun_visible(self):
		self.assertEqual(BudgetBalance(10, committed=11).available, -1)

	def test_invalid_amounts(self):
		for amount in (-1, True, 0.5, "1"):
			with self.assertRaises(ValueError):
				BudgetBalance(amount)
		for amount in (-1, True, 0.5, 0, 3):
			with self.assertRaises(ValueError):
				BudgetBalance(2, unpaid=2).advance("unpaid", amount)

	def test_invalid_stage(self):
		for stage in ("original", "disbursed"):
			with self.assertRaises(ValueError):
				BudgetBalance(1).advance(stage, 1)
