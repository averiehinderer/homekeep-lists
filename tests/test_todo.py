"""Each list is a to-do entity that follows the list."""

import pytest
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er


async def _call(hass, service, entity_id="todo.shopping", **kwargs):
    await hass.services.async_call(
        "todo", service, kwargs, target={"entity_id": entity_id}, blocking=True
    )
    await hass.async_block_till_done()


async def test_entity_follows_list(hass, data):
    lst = await data.async_create_list("Shopping", "mdi:cart")
    await hass.async_block_till_done()
    state = hass.states.get("todo.shopping")
    assert (state.state, state.name) == ("0", "Shopping")
    assert state.attributes["icon"] == "mdi:cart"

    await data.async_add_item(lst["id"], "Eggs")
    await data.async_update_list(lst["id"], name="Groceries", icon="mdi:food")
    state = hass.states.get("todo.shopping")
    assert (state.state, state.name) == ("1", "Groceries")
    assert state.attributes["icon"] == "mdi:food"

    await data.async_delete_list(lst["id"])
    await hass.async_block_till_done()
    assert hass.states.get("todo.shopping") is None
    assert er.async_get(hass).async_get("todo.shopping") is None


async def test_actions_share_history(hass, data):
    lst = await data.async_create_list("Shopping")
    await hass.async_block_till_done()
    for item in ("Eggs", "Milk", "Tea"):
        await _call(hass, "add_item", item=item)
    await _call(hass, "update_item", item="Tea", rename="Green tea")
    await _call(hass, "update_item", item="Eggs", status="completed")
    await _call(hass, "remove_item", item="Milk")
    assert hass.states.get("todo.shopping").state == "1"
    assert [i["name"] for i in lst["items"]] == ["Green tea"]
    assert [(h["name"], h["action"]) for h in lst["history"]] == [
        ("Milk", "removed"),
        ("Eggs", "completed"),
    ]


async def test_errors_are_readable(hass, data):
    await data.async_create_list("Shopping")
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError, match="longer than"):
        await _call(hass, "add_item", item="x" * 201)


async def test_reload_keeps_lists_and_own_aliases(hass, entry, data):
    await data.async_create_list("Costco")
    await hass.async_block_till_done()
    registry = er.async_get(hass)
    aliases = registry.async_get("todo.costco").aliases
    registry.async_update_entity(
        "todo.costco", aliases=type(aliases)([*aliases, "warehouse"])
    )
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("todo.costco").state == "0"

    lst = next(iter(hass.data["homekeep_lists"]["data"].lists.values()))
    await hass.data["homekeep_lists"]["data"].async_update_list(lst["id"], name="Target")
    aliases = registry.async_get("todo.costco").aliases
    assert {"warehouse", "Target list"} <= set(aliases)
    assert "Costco list" not in aliases
    assert len(aliases) == len(set(aliases))
