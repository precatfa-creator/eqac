"""Read-only projection for one allocation in integer currency minor units."""

from dataclasses import dataclass, fields, replace
from typing import ClassVar


@dataclass(frozen=True)
class BudgetBalance:
	"""Mutually exclusive spending stages. Negative availability flags an exception."""

	original: int
	supplementary: int = 0
	transfers_in: int = 0
	transfers_out: int = 0
	reserved: int = 0
	committed: int = 0
	unpaid: int = 0
	disbursed: int = 0
	authorized: int = 0
	released: int = 0
	ordered: int = 0

	_next: ClassVar = {"reserved": "committed", "committed": "unpaid", "unpaid": "disbursed"}

	def __post_init__(self):
		for field in fields(self):
			value = getattr(self, field.name)
			if type(value) is not int or value < 0:
				raise ValueError(f"{field.name} must be a nonnegative integer")

	@property
	def revised(self) -> int:
		return self.original + self.supplementary + self.transfers_in - self.transfers_out

	@property
	def available(self) -> int:
		return self.revised - self.reserved - self.committed - self.unpaid - self.disbursed

	@property
	def remaining_release(self) -> int:
		"""Assumes all disbursements draw on this release pool."""
		return self.released - self.disbursed

	def advance(self, stage: str, amount: int) -> "BudgetBalance":
		"""Preview a stage transition. Does not grant approval or post a payment."""
		if stage not in self._next:
			raise ValueError("Unknown or terminal spending stage")
		source = getattr(self, stage)
		if type(amount) is not int or not 0 < amount <= source:
			raise ValueError("Invalid transition amount")
		target = self._next[stage]
		return replace(self, **{stage: source - amount, target: getattr(self, target) + amount})
