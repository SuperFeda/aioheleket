"""Deterministic fake data shared by the test suite.

Values are generated at import time so they can also be used inside
``pytest.mark.parametrize`` decorators, where fixtures are not available yet.
The seed is fixed so a failing run can be reproduced from the test name alone.
"""

from __future__ import annotations

from faker import Faker

SEED = 20260729

fake = Faker()
Faker.seed(SEED)

MERCHANT_ID = str(fake.uuid4())
PAYMENT_UUID = str(fake.uuid4())
PAYOUT_UUID = str(fake.uuid4())
WALLET_UUID = str(fake.uuid4())

PAYMENT_KEY = fake.password(length=128, special_chars=False)
PAYOUT_KEY = fake.password(length=128, special_chars=False)

ORDER_ID = "order-1"
PAYOUT_ORDER_ID = "payout-1"
WALLET_ORDER_ID = "wallet-1"
