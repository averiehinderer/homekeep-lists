"""Homekeep Lists: shared household lists for Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from . import websocket
from .const import DOMAIN
from .store import ListsData

PLATFORMS = [Platform.TODO]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load the lists, register the API and add a to-do entity for each list."""
    data = ListsData(hass)
    await data.async_load()
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data["data"] = data

    # Commands can't be unregistered, so only add them once per HA run.
    if not domain_data.get("ws_registered"):
        websocket.async_register(hass)
        domain_data["ws_registered"] = True

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove the to-do entities. The lists stay in storage."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hass.data[DOMAIN].pop("data", None)
    return True
