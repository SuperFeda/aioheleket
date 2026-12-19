"""Response payloads shaped like the Heleket API.

They are deliberately kept as JSON-compatible primitives: the recording
server serializes them unchanged, while the session parses them into the
Pydantic models under test.
"""

from __future__ import annotations

from typing import Any, Dict, List

from tests.factories import (
    MERCHANT_ID,
    ORDER_ID,
    PAYMENT_UUID,
    PAYOUT_UUID,
    WALLET_ORDER_ID,
    WALLET_UUID,
)

PAGINATION: Dict[str, Any] = {
    "count": 0,
    "hasPages": False,
    "nextCursor": None,
    "previousCursor": None,
    "perPage": 10,
}

COURSE_PAYLOAD: Dict[str, Any] = {
    "from": "USDT",
    "to": "USD",
    "course": "1.0",
}
COURSE_LIST: List[Dict[str, Any]] = [COURSE_PAYLOAD]

BALANCE_PAYLOAD: Dict[str, Any] = {
    "merchant": [
        {
            "currency_code": "USDT",
            "balance": "100.5",
            "balance_usd": "100.5",
            "uuid": WALLET_UUID,
        }
    ],
    "user": [],
}
BALANCE_RESULT_LIST: List[Dict[str, Any]] = [{"balance": BALANCE_PAYLOAD}]

PAYMENT_PAYLOAD: Dict[str, Any] = {
    "uuid": PAYMENT_UUID,
    "order_id": ORDER_ID,
    "amount": "10.50",
    "status": "paid",
    "commission": "0.1",
    "payment_amount": "10.50",
    "payment_amount_usd": "10.50",
    "discount_percent": 0,
    "discount": "0",
    "payer_amount": "10.50",
    "payer_currency": "USDT",
    "payer_amount_exchange_rate": "1",
    "currency": "USDT",
    "merchant_amount": "10.4",
    "network": "TRON",
    "address": "TWalletAddress",
    "from": "TPayerAddress",
    "txid": "0xtx",
    "payment_status": "paid",
    "url": "https://pay.heleket.com/invoice",
    "expired_at": 1767225600,
    "is_final": True,
    "additional_data": "order-1",
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-01T00:01:00Z",
    "comments": "paid",
    "address_qr_code": "base64-qr",
    "convert": {
        "to_currency": "USDT",
        "commission": "0.1",
        "rate": "1",
        "amount": "10.4",
    },
}

PAYMENT_HISTORY_PAYLOAD: Dict[str, Any] = {
    "items": [],
    "paginate": PAGINATION,
}

AML_LINK_LIST: List[Dict[str, Any]] = [
    {
        "link": "https://aml.heleket.com/questionnaire",
        "expired_at": "2026-01-01T00:00:00Z",
        "status": "init",
    }
]

QR_CODE_PAYLOAD: Dict[str, Any] = {"image": "base64-image"}

SERVICE_PAYLOAD: Dict[str, Any] = {
    "network": "TRON",
    "currency": "USDT",
    "contract_address": "TContractAddress",
    "is_available": True,
    "limit": {"min_amount": "1", "max_amount": "1000"},
    "commission": {"fee_amount": "0.1", "percent": "1.5"},
}
SERVICE_LIST: List[Dict[str, Any]] = [SERVICE_PAYLOAD]

DISCOUNT_PAYLOAD: Dict[str, Any] = {
    "currency": "USDT",
    "network": "TRON",
    "discount": 5,
}
DISCOUNT_LIST: List[Dict[str, Any]] = [DISCOUNT_PAYLOAD]

PAYOUT_PAYLOAD: Dict[str, Any] = {
    "uuid": PAYOUT_UUID,
    "amount": "15",
    "currency": "USDT",
    "commission": "0.1",
    "merchant_amount": "15.1",
    "network": "TRON",
    "address": "TWalletAddress",
    "txid": "0xtx",
    "status": "paid",
    "is_final": True,
    "balance": "100",
    "payer_currency": "USDT",
    "payer_amount": "15",
    "convert": {
        "to_currency": "USDT",
        "from_currency": "USDT",
        "from_amount": "15.1",
        "commission": "0.1",
        "rate": "1",
    },
}

PAYOUT_WITHDRAWAL_PAYLOAD: Dict[str, Any] = {
    "commission": "0.1",
    "merchant_amount": "10.1",
    "payout_amount": "10",
}

TRANSFER_PAYLOAD: Dict[str, Any] = {
    "user_wallet_transaction_uuid": PAYOUT_UUID,
    "user_wallet_balance": "100",
    "merchant_transaction_uuid": PAYMENT_UUID,
    "merchant_balance": "200",
}

PAYOUT_HISTORY_PAYLOAD: Dict[str, Any] = {
    "merchant_uuid": MERCHANT_ID,
    "items": [],
    "paginate": PAGINATION,
}

STATIC_WALLET_PAYLOAD: Dict[str, Any] = {
    "wallet_uuid": WALLET_UUID,
    "uuid": WALLET_UUID,
    "address": "TWalletAddress",
    "order_id": WALLET_ORDER_ID,
    "network": "TRON",
    "currency": "USDT",
    "url": "https://pay.heleket.com/wallet",
}

BLOCK_WALLET_PAYLOAD: Dict[str, Any] = {
    "uuid": WALLET_UUID,
    "status": "blocked",
}

REFUND_BLOCKED_PAYLOAD: Dict[str, Any] = {
    "commission": "0.1",
    "amount": "5",
}

EMPTY_LIST: List[Any] = []
