"""E.ON Smart Control custom integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .smart_control_api import SmartControlClient

PLATFORMS = (Platform.SENSOR,)
type SmartControlConfigEntry = ConfigEntry[SmartControlClient]


async def async_setup_entry(
    hass: HomeAssistant, entry: SmartControlConfigEntry
) -> bool:
    """Set up Smart Control from a config entry."""
    entry.runtime_data = SmartControlClient(async_get_clientsession(hass), **entry.data)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: SmartControlConfigEntry
) -> bool:
    """Unload the sensors for this account."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
