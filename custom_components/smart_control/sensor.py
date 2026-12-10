"""YAML sensor platform for E.ON Smart Control."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
import logging

import voluptuous as vol
from aiohttp import ClientError
from homeassistant.components.sensor import (
    PLATFORM_SCHEMA as SENSOR_PLATFORM_SCHEMA,
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from . import SmartControlConfigEntry
from .smart_control_api import SmartControlClient, SmartControlError

_LOGGER = logging.getLogger(__name__)

PLATFORM_SCHEMA = SENSOR_PLATFORM_SCHEMA.extend(
    {
        vol.Required(CONF_USERNAME): cv.string,
        vol.Required(CONF_PASSWORD): cv.string,
    }
)


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    """Set up both sensors for the configured account."""
    client = SmartControlClient(
        async_get_clientsession(hass), config[CONF_USERNAME], config[CONF_PASSWORD]
    )
    async_add_entities(
        [
            SmartControlEnergyConsumptionTotalSensor(client),
            SmartControlPowerConsumptionSensor(client),
        ],
        update_before_add=True,
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SmartControlConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up sensors with stable registry IDs for the config entry."""
    async_add_entities(
        [
            SmartControlEnergyConsumptionTotalSensor(entry.runtime_data, f"{entry.entry_id}_energy"),
            SmartControlPowerConsumptionSensor(entry.runtime_data, f"{entry.entry_id}_power"),
        ],
        update_before_add=True,
    )


class SmartControlSensor(SensorEntity):
    """Poll a Smart Control measurement."""

    _attr_available = False

    def __init__(
        self, fetch_measurement: Callable[[], Awaitable[float]], unique_id: str | None
    ) -> None:
        self._fetch_measurement = fetch_measurement
        self._attr_unique_id = unique_id

    async def async_update(self) -> None:
        """Fetch a reading and mark the entity unavailable on failure."""
        try:
            self._attr_native_value = await self._fetch_measurement()
        except (ClientError, TimeoutError, SmartControlError) as err:
            if self._attr_available:
                _LOGGER.warning("Unable to update %s (%s)", self.name, type(err).__name__)
            self._attr_available = False
        else:
            self._attr_available = True


class SmartControlEnergyConsumptionTotalSensor(SmartControlSensor):
    """Total energy consumption."""

    _attr_name = "Smart Control Energy Consumption Total"
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

    def __init__(
        self, client: SmartControlClient, unique_id: str | None = None
    ) -> None:
        super().__init__(client.get_energy, unique_id)


class SmartControlPowerConsumptionSensor(SmartControlSensor):
    """Current power consumption."""

    _attr_name = "Smart Control Power Consumption"
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self, client: SmartControlClient, unique_id: str | None = None
    ) -> None:
        super().__init__(client.get_power, unique_id)
