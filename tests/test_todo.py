"""Each list is a to-do entity that follows the list."""

import pytest
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component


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


async def _items(hass):
    res = await hass.services.async_call(
        "todo",
        "get_items",
        target={"entity_id": "todo.shopping"},
        blocking=True,
        return_response=True,
    )
    return [(i["summary"], i["status"]) for i in res["todo.shopping"]["items"]]


async def test_completed_items_stay_completed(hass, data):
    lst = await data.async_create_list("Shopping")
    await hass.async_block_till_done()
    for item in ("Eggs", "Milk"):
        await _call(hass, "add_item", item=item)
    await _call(hass, "update_item", item="Eggs", status="completed")
    assert await _items(hass) == [("Milk", "needs_action"), ("Eggs", "completed")]
    assert hass.states.get("todo.shopping").state == "1"

    # Unchecking undoes it.
    await _call(hass, "update_item", item="Eggs", status="needs_action")
    assert await _items(hass) == [("Milk", "needs_action"), ("Eggs", "needs_action")]
    assert lst["history"] == []

    # Clearing completed items leaves the history alone.
    await _call(hass, "update_item", item="Eggs", status="completed")
    await _call(hass, "remove_completed_items")
    assert await _items(hass) == [("Milk", "needs_action")]
    assert [(h["name"], h["action"]) for h in lst["history"]] == [("Eggs", "completed")]


async def test_unchecking_when_its_on_the_list_again(hass, data):
    lst = await data.async_create_list("Shopping")
    await hass.async_block_till_done()
    await _call(hass, "add_item", item="Eggs")
    await _call(hass, "update_item", item="Eggs", status="completed")
    await _call(hass, "add_item", item="Eggs")
    with pytest.raises(ServiceValidationError, match="already on the list"):
        await _call(hass, "update_item", item=lst["completed"][0]["uid"], status="needs_action")


async def test_automations_see_the_right_change(hass, data):
    """Uses Home Assistant's own to-do triggers (2026.3 doesn't have them)."""
    pytest.importorskip("homeassistant.components.todo.trigger")
    assert await async_setup_component(hass, "homeassistant", {})
    await data.async_create_list("Shopping")
    await hass.async_block_till_done()
    seen = []
    hass.bus.async_listen("saw", lambda event: seen.append(event.data["what"]))
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": [
                {
                    "alias": what,
                    "triggers": {
                        "trigger": f"todo.item_{what}",
                        "target": {"entity_id": "todo.shopping"},
                    },
                    "actions": {"event": "saw", "event_data": {"what": what}},
                }
                for what in ("added", "completed", "removed")
            ]
        },
    )
    await hass.async_block_till_done()

    async def after(service, **kwargs):
        seen.clear()
        await _call(hass, service, **kwargs)
        return list(seen)

    for _ in range(2):  # the second time round, last week's eggs are still there
        assert await after("add_item", item="Eggs") == ["added"]
        assert await after("update_item", item="Eggs", status="completed") == ["completed"]
    assert await after("add_item", item="Eggs") == ["added"]
    assert await after("remove_item", item="Eggs") == ["removed"]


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
