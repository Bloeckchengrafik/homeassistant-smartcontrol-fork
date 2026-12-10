"""Async client for the E.ON Smart Control API."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from getpass import getpass
import time

from aiohttp import ClientError, ClientSession, ClientTimeout

AUTH_URL = "https://smartcontrol.eon.de/auth"
API_URL = "https://api.n2g-iona.net/v2"
TIMEOUT = ClientTimeout(total=5)
TOKEN_MAX_AGE = 3600


class SmartControlError(Exception):
    """The API did not return usable data."""


class SmartControlClient:
    """Share an in-memory access token between both sensors."""

    def __init__(self, session: ClientSession, username: str, password: str) -> None:
        self._session = session
        self._username = username
        self._password = password
        self._token: str | None = None
        self._token_expires = 0.0
        self._login_lock = asyncio.Lock()

    async def validate_credentials(self) -> None:
        """Check whether E.ON issues an access token for this account."""
        await self._get_token()

    async def _get_token(self) -> str:
        async with self._login_lock:
            if self._token is not None and time.monotonic() < self._token_expires:
                return self._token

            async with self._session.post(
                AUTH_URL,
                headers={"Accept": "application/json"},
                json={
                    "username": self._username,
                    "password": self._password,
                    "method": "login",
                },
                allow_redirects=False,
                timeout=TIMEOUT,
            ) as response:
                response.raise_for_status()
                if response.status != 200:
                    raise SmartControlError("Unexpected login response")
                try:
                    data = await response.json()
                    token = data["access_token"]
                except (KeyError, TypeError, ValueError) as err:
                    raise SmartControlError("Invalid login response") from err

            if not isinstance(token, str) or not token:
                raise SmartControlError("Missing access token")

            self._token = token
            self._token_expires = time.monotonic() + TOKEN_MAX_AGE
            return token

    async def _get_data(self, path: str):
        for attempt in range(2):
            token = await self._get_token()
            async with self._session.get(
                f"{API_URL}/{path}",
                headers={"Accept": "application/json", "Authorization": f"Bearer {token}"},
                timeout=TIMEOUT,
            ) as response:
                if response.status == 401:
                    if self._token == token:
                        self._token = None
                    if attempt == 0:
                        continue
                response.raise_for_status()
                try:
                    return (await response.json())["data"]
                except (KeyError, TypeError, ValueError) as err:
                    raise SmartControlError("Invalid measurement response") from err

    async def get_power(self) -> float:
        """Return the latest reading in watts."""
        now = datetime.now(UTC)
        start = (now - timedelta(minutes=5)).isoformat(timespec="milliseconds")
        end = now.isoformat(timespec="milliseconds")
        path = f"power/{start}/{end}/1".replace("+00:00", "Z")
        data = await self._get_data(path)
        try:
            return float(data["results"][-1]["power"])
        except (IndexError, KeyError, TypeError, ValueError) as err:
            raise SmartControlError("No usable power reading") from err

    async def get_energy(self) -> int:
        """Return the cumulative meter reading in kilowatt-hours."""
        data = await self._get_data("meter/info")
        try:
            return round(int(data["Electricity"]["CSD"]) / 1000)
        except (KeyError, TypeError, ValueError) as err:
            raise SmartControlError("No usable meter reading") from err


async def main() -> None:
    """Read both measurements from the command line."""
    username = input("Benutzername: ")
    password = getpass("Passwort: ")
    try:
        async with ClientSession() as session:
            client = SmartControlClient(session, username, password)
            print(await client.get_power())
            print(await client.get_energy())
    except (ClientError, TimeoutError, SmartControlError) as err:
        print(f"Ein Fehler ist aufgetreten: {type(err).__name__}")


if __name__ == "__main__":
    asyncio.run(main())
