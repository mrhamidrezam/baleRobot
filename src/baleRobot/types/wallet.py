"""Wallet responses. Money is in rials and timestamps are milliseconds."""

from dataclasses import dataclass, field

from .base import BaleObject


@dataclass
class Refund(BaleObject):
    id: str
    user_id: int
    amount: int


@dataclass
class WalletRecord(BaleObject):
    amount: int = 0
    transaction_type: int = 0
    date: int = 0
    credit_debit: int = field(default=0, metadata={"api": "creditDebit"})
    approval_code: int | None = None


@dataclass
class WalletTransactions(BaleObject):
    records: list[WalletRecord] = field(default_factory=list)


@dataclass
class WalletBalance(BaleObject):
    balance: int = 0
    currency: str = "IRR"
    iban: str | None = field(default=None, repr=False)
    daily_cashout_enabled: bool = False


@dataclass
class Settlement(BaleObject):
    reference_id: str
    amount: int
    fee_amount: int = 0
    currency: str = "IRR"
    iban: str | None = field(default=None, repr=False)


@dataclass
class SettlementStatus(BaleObject):
    status: str
    reference_id: str
    amount: int
    currency: str = "IRR"
    created_at_unix_ms: int | None = None


@dataclass
class DailyCashout(BaleObject):
    enabled: bool
