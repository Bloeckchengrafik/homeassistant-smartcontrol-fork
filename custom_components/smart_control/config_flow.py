"""Config flow for E.ON Smart Control."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError, ClientResponseError
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import voluptuous as vol

from .smart_control_api import SmartControlClient, SmartControlError

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): TextSelector(
            TextSelectorConfig(type=TextSelectorType.EMAIL)
        ),
        vol.Required(CONF_PASSWORD): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        ),
    }
)


class SmartControlConfigFlow(ConfigFlow, domain="smart_control"):
    """Set up a Smart Control account."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Prompt for and validate the user's E.ON credentials."""
        errors: dict[str, str] = {}
        if user_input is not None:
            username = user_input[CONF_USERNAME].strip()
            await self.async_set_unique_id(username.casefold())
            self._abort_if_unique_id_configured()

            credentials = {**user_input, CONF_USERNAME: username}
            client = SmartControlClient(
                async_get_clientsession(self.hass), **credentials
            )
            try:
                await client.validate_credentials()
            except ClientResponseError as err:
                errors["base"] = {401: "invalid_auth", 403: "login_forbidden"}.get(
                    err.status, "cannot_connect"
                )
            except (ClientError, TimeoutError, SmartControlError):
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title="Smart Control", data=credentials)

        return self.async_show_form(
            step_id="user", data_schema=DATA_SCHEMA, errors=errors
        )
