from unittest import TestCase

from eqac.public_finance.budget import BudgetBalance
from eqac.public_finance.execution import Allocation, InvalidEvent


class TestAllocation(TestCase):
	def setUp(self):
		self.state = Allocation(BudgetBalance(original=100))
		self.post = self.state.apply
		self.post("R", "Reserve", 90)
		self.post("C", "Commit", 60, "R")

	def test_reversal_order(self):
		with self.assertRaises(InvalidEvent):
			self.post("bad", "Reverse", 90, "R")
		self.post("undo-C", "Reverse", 60, "C")
		self.post("undo-R", "Reverse", 90, "R")
		self.assertEqual(self.state.balance.available, 100)
		for source in ("R", "undo-R"):
			with self.assertRaises(InvalidEvent):
				self.post("bad", "Reverse", 90, source)

	def test_release_and_reuse(self):
		self.post("L", "Release Commitment", 40, "C")
		self.assertEqual(self.state.balance.available, 50)
		self.post("R2", "Reserve", 50)
		with self.assertRaises(InvalidEvent):
			self.post("bad", "Reverse", 40, "L")
		self.assertEqual(self.state.balance.available, 0)
		self.post("F", "Release Reservation", 30, "R")
		self.assertEqual(self.state.balance.available, 30)

	def test_invalid_posts_do_not_consume(self):
		for args in [
			("Reserve", 11),
			("Commit", 31, "R"),
			("Commit", 1, "C"),
			("Release Commitment", 61, "C"),
			("Reverse", 1, "C"),
		]:
			with self.assertRaises(InvalidEvent):
				self.post("bad", *args)
		self.assertEqual(self.state.balance.available, 10)
		self.assertEqual(self.state.open_amounts, {"R": 30, "C": 60})

	def test_partial_funding_and_reversal(self):
		self.post("A", "Financial Authorization", 80)
		with self.assertRaises(InvalidEvent):
			self.post("too much", "Financial Authorization", 21)
		self.post("F1", "Funding Release", 30, "A")
		self.post("F2", "Funding Release", 20, "A")
		self.assertEqual(self.state.balance.released, 50)
		self.assertEqual(self.state.balance.available, 10)
		with self.assertRaises(InvalidEvent):
			self.post("over", "Funding Release", 31, "A")
		with self.assertRaises(InvalidEvent):
			self.post("bad", "Reverse", 80, "A")
		self.post("cancel-2", "Reverse", 20, "F2")
		self.post("cancel-1", "Reverse", 30, "F1")
		self.post("cancel-A", "Reverse", 80, "A")
		self.assertEqual(self.state.balance.authorized, 0)
		self.assertEqual(self.state.balance.released, 0)

	def test_payment_order_requires_unused_release(self):
		self.post("I", "Recognize Invoice", 50, "C")
		self.post("A", "Financial Authorization", 40)
		self.post("F", "Funding Release", 20, "A")
		with self.assertRaises(InvalidEvent):
			self.post("too high", "Payment Order", 21, "I")
		self.post("O", "Payment Order", 20, "I")
		with self.assertRaises(InvalidEvent):
			self.post("duplicate", "Payment Order", 1, "I")
		with self.assertRaises(InvalidEvent):
			self.post("bad", "Reverse", 20, "F")
		self.post("pay", "Disburse", 15, "O")
		self.assertEqual(self.state.balance.ordered, 5)
		self.assertEqual(self.state.balance.available, 10)
		with self.assertRaises(InvalidEvent):
			self.post("over", "Disburse", 6, "O")
