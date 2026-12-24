"""The Lists page is in the sidebar for everyone, and goes away with the integration."""

from homeassistant.components.frontend import DATA_PANELS


async def test_panel_comes_and_goes(hass, entry, hass_client):
    panel = hass.data[DATA_PANELS]["homekeep-lists"]
    assert (panel.sidebar_title, panel.require_admin) == ("Lists", False)
    config = panel.config["_panel_custom"]
    client = await hass_client()
    script = await (await client.get(config["module_url"])).text()
    assert f'customElements.define("{config["name"]}"' in script

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "homekeep-lists" not in hass.data[DATA_PANELS]
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert "homekeep-lists" in hass.data[DATA_PANELS]
