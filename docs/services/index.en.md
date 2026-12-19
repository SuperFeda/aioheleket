# Services

A service is a thin asynchronous wrapper around one Heleket entity. Each service groups the
API methods that belong to that entity and returns typed Pydantic models.

## Getting a service

Services are created from the client:

```python
from aioheleket import HeleketClient

client = HeleketClient(
    merchant_id="<merchant_id>",
    payment_api_key="<payment_api_key>",
    payout_api_key="<payout_api_key>",
)

payment_service = client.payment_service()
payout_service = client.payout_service()
```

Service getters are synchronous. They do not perform any network calls: the default
`AiohttpSession` wrapper is created lazily when the client first needs a session, and its
`aiohttp.ClientSession` connection pool opens on the first request.

## Available services

| Service | Getter | Required key | Responsibility |
| --- | --- | --- | --- |
| [`PaymentService`](payment.md) | `client.payment_service()` | `payment_api_key` | Invoices, refunds, AML links, QR codes, payment history, discounts. |
| [`PayoutService`](payout.md) | `client.payout_service()` | `payout_api_key` | Payouts, withdrawal calculation, transfers, payout history. |
| [`StaticWalletService`](static-wallet.md) | `client.static_wallet_service()` | `payment_api_key` | Static wallets, blocking, QR codes, refunds from blocked addresses. |
| [`FinanceService`](finance.md) | `client.finance_service()` | `payment_api_key` | Balances and exchange rates. |

Mixed key routing: `PaymentService.refund_payment()` is signed with `payout_api_key`, and
`PayoutService.test_webhook()` is signed with `payment_api_key`.

## Models

Service-specific response models live in `aioheleket.services.<service>.types`; request
models (the command objects the services build internally) live in
`aioheleket.services.<service>.methods`. Shared response schemas such as `Service`,
`Pagination` and `QrCodeImage` live in `aioheleket.typings.schemas`.

All models inherit from `AioheleketObject`: they are frozen (`frozen=True`), accept unknown
fields (`extra="allow"`), and store enum values as plain strings (`use_enum_values=True`).

```python
from aioheleket.services.payment.types import Payment, PaymentHistory
from aioheleket.services.payout.types import Payout
```

## Common rules

- **One instance per client.** Repeated calls to the same getter return the same service object
  until closing a client-owned session with `close_session()`, which resets the cached services.
- **Keys are checked by getters.** If the required key was not passed to the client, calling the
  getter raises `ValueError` immediately.
- **Methods are coroutines.** Call them with `await`, for example
  `await payment_service.create_invoice(...)`.
- **Responses are immutable.** Returned Pydantic models are frozen and cannot be changed;
  methods that return collections return lists.
- **Input is validated.** Method arguments are validated by Pydantic before the request is sent.
- **You can mix services.** One client can serve payments, payouts, wallets and finance at once,
  as long as the corresponding keys are provided.
