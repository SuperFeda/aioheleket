"""Configure the default HTTP session with ``SessionConfig``."""

import asyncio

from aioheleket import HeleketClient, SessionConfig


async def main() -> None:
    async with HeleketClient(
        merchant_id="<merchant_id>",
        payment_api_key="<payment_api_key>",
        session_config=SessionConfig(
            timeout_s=30.0,
            connector_limit=20,
            connector_limit_per_host=10,
            ttl_dns_cache=600,
            proxy_url="http://127.0.0.1:8080",
            verify_ssl=True,
            user_agent="my-service/1.0",
        ),
    ) as client:
        services = await client.payment_service().services_info()
        for service in services:
            print(service)


if __name__ == "__main__":
    asyncio.run(main())
