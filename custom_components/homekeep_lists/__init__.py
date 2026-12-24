"""Homekeep Lists: shared household lists for Home Assistant."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from . import websocket
from .const import DEFAULT_ICON, DOMAIN, PANEL_ELEMENT, PANEL_URL_PATH, STATIC_URL, TITLE
from .print_view import PrintView
from .store import ListsData

PLATFORMS = [Platform.TODO]
FRONTEND_DIR = Path(__file__).parent / "frontend"
PANEL_JS = "homekeep-lists-panel.js"


def _panel_js_hash() -> str:
    return hashlib.sha256((FRONTEND_DIR / PANEL_JS).read_bytes()).hexdigest()[:10]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load the lists, add a to-do entity for each one, and the Lists page."""
    data = ListsData(hass)
    await data.async_load()
    domain_data = hass.data.setdefault(DOMAIN, {})
    domain_data["data"] = data

    # Commands, views and static paths can't be unregistered, so only add them once per HA run.
    if not domain_data.get("registered"):
        websocket.async_register(hass)
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(FRONTEND_DIR), cache_headers=False)]
        )
        hass.http.register_view(PrintView())
        domain_data["registered"] = True

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Cache-bust on every change to the page's script, so phones pick up updates.
    version = await hass.async_add_executor_job(_panel_js_hash)
    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_ELEMENT,
        frontend_url_path=PANEL_URL_PATH,
        sidebar_title=TITLE,
        sidebar_icon=DEFAULT_ICON,
        module_url=f"{STATIC_URL}/{PANEL_JS}?v={version}",
        embed_iframe=False,
        require_admin=False,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove the page and the to-do entities. The lists stay in storage."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.async_remove_panel(hass, PANEL_URL_PATH)
    hass.data[DOMAIN].pop("data", None)
    return True
