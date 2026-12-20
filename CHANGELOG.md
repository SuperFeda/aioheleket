## Release 2.0

Migration guide from version 1.4 to 2.0: https://superfeda.github.io/aioheleket/migration-v2/

### Refactoring

- Rewritten request handling. Previously, it was tightly coupled to `aiohttp`. The request handler is now abstracted, allowing requests to be handled using custom implementations. [Example of using an `httpx`-based session](https://github.com/SuperFeda/aioheleket/blob/v2.x/examples/httpx_session.py).
- Relaxed validation of data used to construct requests.
- `.generate_qr_code()` now returns `QrCodeImage` instead of `str`.
- `StaticWalletService.block_wallet()` now returns `BlockWalletResult`.
- `StaticWalletService.blocked_address_refund()` now returns `RefundOnBlockedAddressResult`.
- `PaymentService.refund_payment()` now requires `payout_api_key` (previously, it used the payment API key).
- Added the `theme` parameter to `PaymentService.create_invoice()`.
- Renamed `PaymentService.create_aml_link()` to `PaymentService.get_aml_links()`. It now returns `list[AmlLink]` instead of `AmlLink`.
- `FinanceService.exchange_rate()`: removed the `to_currency` parameter.
- Exceptions:
  - `AioheleketError` → `HeleketAPIError`.
  - `validation_errors` → `errors`.
  - Added `ClientDecodeError` and `WebhookError` (along with its subclasses).
- Renamed:
  - `Payout.commissions` → `Payout.commission`.
  - `AMLLinkStatus` → `AmlLinkStatus`.
  - `AMLLink` → `AmlLink`.
  - `History` → `PaymentHistory` / `PayoutHistory`.
  - `_BaseService` → `BaseService`.

### New

- Added `WebhookVerifier` for webhook verification. [Learn more](https://superfeda.github.io/aioheleket/webhooks/).
- Added documentation: https://superfeda.github.io/aioheleket/.
- Added tests.
- Expanded mypy and ruff rules.
- Enums:
  - Added `Theme`.
  - Added `CryptoCurrency.GRAM`.
  - Added the `PaymentStatus.CONFIRM_CHECK` and `PaymentStatus.WRONG_AMOUNT_WAITING` statuses.
  - Removed `CourseSource.GARANTEXIO`.
- Updated `RequestConfig`:
  - Renamed to `SessionConfig` and moved to `aioheleket/session/session_config.py`.
  - Added configuration fields:
    - `proxy_url`: proxy server URL.
    - `verify_ssl`: whether to verify SSL certificates.
    - `user_agent`: the `User-Agent` header (defaults to `aioheleket/<version>`).
    - `custom_headers`: additional HTTP headers.
  - Removed configuration fields:
    - `max_retries`.
    - `retry_backoff_s`.
- Updated `HeleketClient`:
  - Moved from `aioheleket/types/client.py` to `aioheleket/client.py`.
  - Renamed the `config` parameter to `session_config`.
  - Added two new parameters:
    - `api_url`: allows overriding the API URL.
    - `session`: allows providing a custom request handler implementation.
  - Added a new getter, `.webhook_verifier()`, which returns an instance of `WebhookVerifier`.
  - Service getters are now synchronous.

### Architecture

- New packages and files:
  - `aioheleket/session/` (`aiohttp_session.py`, `session_config.py`).
  - `aioheleket/typings/` (`aliases.py`, `base.py`, `fields.py`, `schemas.py`).
  - `aioheleket/webhooks/` (`types.py`, `verifier.py`).
  - `aioheleket/signature.py`.
  - `aioheleket/__meta__.py`.
  - `aioheleket/py.typed`.
- Removed packages:
  - `aioheleket/types/` (entire package).
  - `aioheleket/validation/` (entire package).
- Renamed and relocated:
  - `aioheleket/types/aliases.py` → `aioheleket/typings/aliases.py`.
  - `aioheleket/validation/fields.py` → `aioheleket/typings/fields.py`.
  - Split up and relocated the models previously defined in `aioheleket/validation/schemas.py`:
    - Request models → `aioheleket/services/<service>/methods.py`.
    - Service response models → `aioheleket/services/<service>/types.py`.
    - Common schemas → `aioheleket/typings/schemas.py`.
  - Moved services from flat modules into dedicated subpackages:
    - `payment_service.py` → `services/payment/`.
    - `payout_service.py` → `services/payout/`.
    - `wallet_service.py` → `services/static_wallet/`.
    - `finance_service.py` → `services/finance/`.

## Release 1.4.0

- Added the `contract_address` attribute to the `Service` type. For now, it is marked as `Optional` and defaults to `None`, since it is not documented, although it is present in API responses.
- Added the `.create_aml_link()` method to `PaymentService()`. (https://doc.heleket.com/methods/payments/aml-links)
- Reworked session handling.
- Improved exception handling and formatting.
- Enhanced type annotations.
- Removed the `data_classes.py` file. The `Response` class is now located in `aioheleket.request_builder`, and `RequestConfig` has been converted into a Pydantic model and moved to `aioheleket.validation.schemas`. Some default values in `RequestConfig` have also been changed:
  - `connector_limit`: `100` => `10`
  - `connector_limit_per_host`: `50` => `5`
- Switched the build system from `setuptools` to `hatchling`.
- Added `mypy` and `ruff`.
- Refactoring.

## Release 1.3.0

- Reworked HTTP request handling and added `RequestConfig` to configure it.
- `HeleketClient` can now be used with `async with`.
- All data classes have been rewritten to use `pydantic.BaseModel`.
- Added the `PaymentService.resend_webhook()` method.
- Docstrings now include links to the original Heleket API documentation.

## Release 1.2.0

- Added docstrings.
- Changed error messages.
- Added methods: `PayoutService.payout_history()` for retrieving payout history and `PaymentService.payment_history()` for payment history.
- The `test_webhook()` method for creating a test webhook was added to the `StaticWalletService` and `PayoutService` services.
- Renamed methods:
  - `HeleketClient.payment()` => `HeleketClient.payment_service()`
  - `HeleketClient.payout()` => `HeleketClient.payout_service()`
  - `HeleketClient.static_wallet()` => `HeleketClient.static_wallet_service()`
  - `HeleketClient.finance()` => `HeleketClient.finance_service()`
  - `PaymentService.info()` => `PaymentService.payment_info()`
  - `PaymentService.refund()` => `PaymentService.refund_payment()`
  - `PayoutService.get_info()` => `PayoutService.payout_info()`
  - `StaticWalletService.block()` => `StaticWalletService.block_wallet()`
  - `StaticWalletService.create()` => `StaticWalletService.create_wallet()`
- Renamed the `Currency` Enum to `CryptoCurrency`.
- The `FinanceService.balance()` method was changed; it now returns a single `Balance` object containing `user` and `merchant` balance data.
- Added a base parent class for all services - `_BaseService`.
- Added the alias `Currency` (`aioheleket.Currency`) to indicate that an argument can accept values for both fiat currency and cryptocurrency.
- Refactoring.
- The README was slightly modified and a Russian translation was added.

## Release 1.1.0

- Added FiatCurrency enum
- Removed installing setuptools lib with aioheleket

## Release 1.0.0

init
