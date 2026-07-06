from enum import Enum


class PaymentStatus(str, Enum):
    PAYMENT_PENDING = "pending"
    PAYMENT_SUCCEEDED = "succeeded"
    PAYMENT_FAILED = "failed"


class OutboxStatus(str, Enum):
    OUTBOX_PENDING = "pending"
    OUTBOX_PUBLISHED = "published"
    OUTBOX_FAILED = "failed"