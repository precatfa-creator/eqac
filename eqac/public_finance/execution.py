"""Replay allocation events in publication order, using integer minor units."""

from dataclasses import dataclass, field, replace

from eqac.public_finance.budget import BudgetBalance


class InvalidEvent(ValueError):
	pass


@dataclass
class Allocation:
	balance: BudgetBalance
	open_amounts: dict = field(default_factory=dict)
	history: dict = field(default_factory=dict)
	reversed_names: set = field(default_factory=set)

	def apply(self, name, kind, amount, source=None):
		if name in self.history or type(amount) is not int or amount <= 0:
			raise InvalidEvent("Invalid or duplicate event.")
		source = source or None
		if kind == "Reverse":
			original = self.history.get(source)
			if (
				not original
				or source in self.reversed_names
				or original[0] == "Reverse"
				or amount != original[1]
			):
				raise InvalidEvent("Invalid reversal.")
			self._post(source, original[0], -amount, original[2])
			self.reversed_names.add(source)
		else:
			self._post(name, kind, amount, source)
		self.history[name] = kind, amount, source

	def _post(self, name, kind, delta, source):
		# Negative deltas unwind an original event. Spent parents must be restored last.
		parents = {
			"Commit": "Reserve",
			"Release Reservation": "Reserve",
			"Recognize Invoice": "Commit",
			"Payment Order": "Recognize Invoice",
			"Disburse": "Payment Order",
			"Release Commitment": "Commit",
			"Funding Release": "Financial Authorization",
		}
		if kind == "Payment Order" and delta > self.balance.remaining_release - self.balance.ordered:
			raise InvalidEvent("Order exceeds unallocated funding.")
		if kind == "Disburse" and delta > self.balance.remaining_release:
			raise InvalidEvent("Payment exceeds released funding.")
		if kind == "Funding Release" and self.balance.remaining_release + delta < self.balance.ordered:
			raise InvalidEvent("Funding has already been used.")
		adjustments = {
			"Transfer In": "transfers_in",
			"Transfer Out": "transfers_out",
			"Supplementary Appropriation": "supplementary",
		}
		if kind in adjustments:
			if source:
				raise InvalidEvent("Unexpected adjustment source.")
			fieldname = adjustments[kind]
			candidate = replace(self.balance, **{fieldname: getattr(self.balance, fieldname) + delta})
			if candidate.available < 0 or candidate.revised < candidate.authorized:
				raise InvalidEvent(
					"The adjustment would leave insufficient balance for existing obligations or authorizations."
				)
			self.balance = candidate
			return
		if kind == "Reserve":
			if source or delta > self.balance.available:
				raise InvalidEvent("Insufficient appropriation or unexpected source.")
		elif kind == "Financial Authorization":
			if source or self.balance.authorized + delta > self.balance.revised:
				raise InvalidEvent("Authorization exceeds the appropriation or has an unexpected source.")
		elif kind in parents:
			if source in self.reversed_names or self.history.get(source, (None,))[0] != parents[kind]:
				raise InvalidEvent("Invalid source event.")
			if delta > self.open_amounts[source]:
				raise InvalidEvent("Insufficient remaining source amount.")
		else:
			raise InvalidEvent("Unknown event.")
		if kind.startswith("Release") and -delta > self.balance.available:
			raise InvalidEvent("Released balance already reused.")
		if kind in ("Reserve", "Commit", "Financial Authorization", "Recognize Invoice", "Payment Order"):
			if delta < 0 and self.open_amounts[name] != -delta:
				raise InvalidEvent("Reverse dependent events first.")
			self.open_amounts[name] = max(delta, 0)
		if source:
			self.open_amounts[source] -= delta
		reserved = {"Reserve": delta, "Commit": -delta, "Release Reservation": -delta}.get(kind, 0)
		committed = {"Commit": delta, "Release Commitment": -delta, "Recognize Invoice": -delta}.get(kind, 0)
		self.balance = replace(
			self.balance,
			reserved=self.balance.reserved + reserved,
			committed=self.balance.committed + committed,
			ordered=self.balance.ordered + {"Payment Order": delta, "Disburse": -delta}.get(kind, 0),
			unpaid=self.balance.unpaid + {"Recognize Invoice": delta, "Disburse": -delta}.get(kind, 0),
			disbursed=self.balance.disbursed + (delta if kind == "Disburse" else 0),
			authorized=self.balance.authorized + (delta if kind == "Financial Authorization" else 0),
			released=self.balance.released + (delta if kind == "Funding Release" else 0),
		)
