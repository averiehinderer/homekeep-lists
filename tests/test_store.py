"""Lists, items and history, and that they survive a restart."""

import pytest

from custom_components.homekeep_lists import store
from custom_components.homekeep_lists.store import COMPLETED, REMOVED, ListsData


def _names(rows):
    return [r["name"] for r in rows]


async def test_names_and_icons(data):
    lst = await data.async_create_list("  Trader   Joes ")
    assert (lst["name"], lst["icon"]) == ("Trader Joes", "mdi:format-list-checks")
    await data.async_update_list(lst["id"], icon="mdi:cart")
    await data.async_update_list(lst["id"], name="TRADER JOES")  # its own name is fine
    assert (lst["name"], lst["icon"]) == ("TRADER JOES", "mdi:cart")
    await data.async_update_list(lst["id"], icon="")
    assert lst["icon"] == "mdi:format-list-checks"


@pytest.mark.parametrize("name", ["", "   ", "x" * 61, "costco", "Costco list"])
async def test_bad_or_taken_list_names(data, name):
    await data.async_create_list("Costco")
    with pytest.raises(ValueError):
        await data.async_create_list(name)
    assert len(data.lists) == 1


async def test_failed_update_changes_nothing(data):
    lst = await data.async_create_list("Costco")
    with pytest.raises(ValueError):
        await data.async_update_list(lst["id"], name="Target", icon='"><script>')
    assert (lst["name"], lst["icon"]) == ("Costco", "mdi:format-list-checks")


async def test_items_move_to_history_and_back(data):
    lst = await data.async_create_list("Shopping")
    eggs = await data.async_add_item(lst["id"], "Eggs")
    milk = await data.async_add_item(lst["id"], "Milk")
    assert await data.async_add_item(lst["id"], "eggs") == eggs  # not added twice

    await data.async_take_off(lst["id"], [eggs["uid"]], COMPLETED)
    await data.async_take_off(lst["id"], [milk["uid"]], REMOVED)
    assert lst["items"] == []
    assert [(h["name"], h["action"]) for h in lst["history"]] == [
        ("Milk", "removed"),
        ("Eggs", "completed"),
    ]

    # Buying it again updates its one history record.
    again = await data.async_add_item(lst["id"], "Eggs")
    await data.async_take_off(lst["id"], [again["uid"]], COMPLETED)
    assert _names(lst["history"]) == ["Eggs", "Milk"]
    assert lst["history"][0]["count"] == 2


async def test_taking_off_a_missing_item_changes_nothing(data):
    lst = await data.async_create_list("Shopping")
    eggs = await data.async_add_item(lst["id"], "Eggs")
    with pytest.raises(ValueError):
        await data.async_take_off(lst["id"], [eggs["uid"], "gone"], REMOVED)
    assert _names(lst["items"]) == ["Eggs"]
    assert lst["history"] == []


async def test_order(data):
    lst = await data.async_create_list("Shopping")
    a, b, c = [await data.async_add_item(lst["id"], n) for n in "ABC"]
    await data.async_move_item(lst["id"], c["uid"], None)
    assert _names(lst["items"]) == ["C", "A", "B"]
    await data.async_move_item(lst["id"], c["uid"], a["uid"])
    assert _names(lst["items"]) == ["A", "C", "B"]


async def test_rename_item(data):
    lst = await data.async_create_list("Shopping")
    eggs = await data.async_add_item(lst["id"], "Eggs")
    await data.async_add_item(lst["id"], "Milk")
    await data.async_rename_item(lst["id"], eggs["uid"], "eggs, a dozen")
    with pytest.raises(ValueError):
        await data.async_rename_item(lst["id"], eggs["uid"], "milk")
    assert _names(lst["items"]) == ["eggs, a dozen", "Milk"]


async def test_history_limit_and_forgetting(data, monkeypatch):
    monkeypatch.setattr(store, "MAX_HISTORY", 2)
    lst = await data.async_create_list("Shopping")
    for name in "ABC":
        item = await data.async_add_item(lst["id"], name)
        await data.async_take_off(lst["id"], [item["uid"]], COMPLETED)
    assert _names(lst["history"]) == ["C", "B"]
    await data.async_forget(lst["id"], lst["history"][0]["id"])
    assert _names(lst["history"]) == ["B"]
    await data.async_forget(lst["id"])
    assert lst["history"] == []


async def test_forgetting_also_clears_check_offs(data):
    lst = await data.async_create_list("Shopping")
    for name in "AB":
        item = await data.async_add_item(lst["id"], name)
        await data.async_take_off(lst["id"], [item["uid"]], COMPLETED)
    await data.async_forget(lst["id"], lst["history"][0]["id"])
    assert _names(lst["completed"]) == ["A"]
    await data.async_forget(lst["id"])
    assert lst["completed"] == []


async def test_old_check_offs_clear_at_startup(hass, data, monkeypatch):
    monkeypatch.setattr(store, "KEEP_COMPLETED", 2)
    lst = await data.async_create_list("Shopping")
    for name in "ABC":
        item = await data.async_add_item(lst["id"], name)
        await data.async_take_off(lst["id"], [item["uid"]], COMPLETED)
    assert _names(lst["completed"]) == ["C", "B", "A"]
    fresh = ListsData(hass)
    await fresh.async_load()
    assert _names(fresh.lists[lst["id"]]["completed"]) == ["C", "B"]
    assert _names(fresh.lists[lst["id"]]["history"]) == ["C", "B", "A"]


async def test_survives_restart(hass, data, hass_storage):
    lst = await data.async_create_list("Shopping", "mdi:cart")
    eggs = await data.async_add_item(lst["id"], "Eggs")
    await data.async_add_item(lst["id"], "Milk")
    await data.async_take_off(lst["id"], [eggs["uid"]], COMPLETED)
    fresh = ListsData(hass)
    await fresh.async_load()
    assert fresh.lists == data.lists
