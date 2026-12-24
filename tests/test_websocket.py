"""The API the Lists page uses."""

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType

from custom_components.homekeep_lists.const import DOMAIN


async def _ws(client, command, **args):
    await client.send_json_auto_id({"type": f"{DOMAIN}/{command}", **args})
    return await client.receive_json()


async def test_whole_life_of_a_list(hass, entry, hass_ws_client):
    client = await hass_ws_client(hass)
    lst = (await _ws(client, "list/create", name="Shopping", icon="mdi:cart"))["result"]["list"]
    lid = lst["id"]
    item = (await _ws(client, "item/add", list_id=lid, name="Eggs"))["result"]["item"]
    milk = (await _ws(client, "item/add", list_id=lid, name="Milk"))["result"]["item"]
    await _ws(client, "item/rename", list_id=lid, uid=milk["uid"], name="Oat milk")
    await _ws(client, "item/move", list_id=lid, uid=milk["uid"], previous_uid=None)
    got = (await _ws(client, "list/get", list_id=lid))["result"]["list"]
    assert [i["name"] for i in got["items"]] == ["Oat milk", "Eggs"]

    await _ws(client, "item/complete", list_id=lid, uid=item["uid"])
    await _ws(client, "item/remove", list_id=lid, uid=milk["uid"])
    got = (await _ws(client, "list/get", list_id=lid))["result"]["list"]
    assert [h["name"] for h in got["history"]] == ["Oat milk", "Eggs"]
    await _ws(client, "history/delete", list_id=lid, history_id=got["history"][0]["id"])
    assert (await _ws(client, "history/clear", list_id=lid))["success"]

    await _ws(client, "list/update", list_id=lid, name="Groceries")
    await hass.async_block_till_done()
    lists = (await _ws(client, "lists"))["result"]
    assert lists["can_edit"] is True
    assert lists["lists"] == [
        {
            "id": lid,
            "name": "Groceries",
            "icon": "mdi:cart",
            "count": 0,
            "entity_id": "todo.shopping",
        }
    ]
    assert (await _ws(client, "list/delete", list_id=lid))["success"]
    res = await _ws(client, "list/get", list_id=lid)
    assert res["error"]["message"] == "That list doesn't exist"


async def test_other_pages_are_told(hass, entry, hass_ws_client):
    phone, laptop = await hass_ws_client(hass), await hass_ws_client(hass)
    sub = await _ws(laptop, "subscribe")
    await _ws(phone, "list/create", name="Shopping")
    event = await laptop.receive_json()
    assert (event["type"], event["id"]) == ("event", sub["id"])


async def test_read_only_account(hass, entry, data, hass_ws_client, hass_read_only_access_token):
    lst = await data.async_create_list("Shopping")
    client = await hass_ws_client(hass, hass_read_only_access_token)
    assert (await _ws(client, "lists"))["result"]["can_edit"] is False
    res = await _ws(client, "item/add", list_id=lst["id"], name="Eggs")
    assert res["error"]["code"] == "unauthorized"
    assert lst["items"] == []


async def test_after_unload(hass, entry, hass_ws_client):
    client = await hass_ws_client(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert (await _ws(client, "lists"))["error"]["code"] == "not_found"


async def test_setup_from_settings_only_once(hass):
    start = lambda: hass.config_entries.flow.async_init(  # noqa: E731
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    form = await start()
    assert form["type"] is FlowResultType.FORM
    done = await hass.config_entries.flow.async_configure(form["flow_id"], {})
    assert done["type"] is FlowResultType.CREATE_ENTRY
    again = await start()
    assert again["reason"] == "single_instance_allowed"
