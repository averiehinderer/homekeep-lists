"""Websocket API for the Lists page."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, SIGNAL_UPDATED
from .store import COMPLETED, REMOVED, ListsData

type Msg = dict[str, Any]


def _entity_id(hass: HomeAssistant, list_id: str) -> str | None:
    return er.async_get(hass).async_get_entity_id("todo", DOMAIN, list_id)


def _summary(hass: HomeAssistant, lst: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": lst["id"],
        "name": lst["name"],
        "icon": lst["icon"],
        "count": len(lst["items"]),
        "entity_id": _entity_id(hass, lst["id"]),
    }


def _read(command: str, schema: dict[Any, Any], func: Callable[..., Msg]):
    """A command anyone signed in can use."""

    @websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/{command}", **schema})
    @callback
    def handle(
        hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: Msg
    ) -> None:
        if (data := hass.data[DOMAIN].get("data")) is None:
            connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Lists isn't set up")
            return
        try:
            result = func(hass, data, msg, connection)
        except ValueError as err:
            connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, str(err))
            return
        connection.send_result(msg["id"], result)

    return handle


def _write(command: str, schema: dict[Any, Any], func: Callable[..., Awaitable[Msg | None]]):
    """A command that changes something, so not for read-only accounts."""

    @websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/{command}", **schema})
    @websocket_api.async_response
    async def handle(
        hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: Msg
    ) -> None:
        if not ListsData.can_edit(connection.user):
            raise Unauthorized
        if (data := hass.data[DOMAIN].get("data")) is None:
            connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Lists isn't set up")
            return
        try:
            result = await func(hass, data, msg)
        except ValueError as err:
            connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
            return
        connection.send_result(msg["id"], result or {})

    return handle


def _lists(hass: HomeAssistant, data: ListsData, msg: Msg, connection) -> Msg:
    lists = sorted(data.lists.values(), key=lambda lst: lst["name"].casefold())
    return {
        "lists": [_summary(hass, lst) for lst in lists],
        "can_edit": data.can_edit(connection.user),
    }


def _get(hass: HomeAssistant, data: ListsData, msg: Msg, connection) -> Msg:
    lst = data.get(msg["list_id"])
    return {
        "list": {**_summary(hass, lst), "items": lst["items"], "history": lst["history"]},
        "can_edit": data.can_edit(connection.user),
    }


async def _create(hass: HomeAssistant, data: ListsData, msg: Msg) -> Msg:
    lst = await data.async_create_list(msg["name"], msg.get("icon"))
    return {"list": _summary(hass, lst)}


async def _update(hass: HomeAssistant, data: ListsData, msg: Msg) -> Msg:
    lst = await data.async_update_list(
        msg["list_id"], name=msg.get("name"), icon=msg.get("icon")
    )
    return {"list": _summary(hass, lst)}


async def _delete(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_delete_list(msg["list_id"])


async def _item_add(hass: HomeAssistant, data: ListsData, msg: Msg) -> Msg:
    return {"item": await data.async_add_item(msg["list_id"], msg["name"])}


async def _item_rename(hass: HomeAssistant, data: ListsData, msg: Msg) -> Msg:
    return {"item": await data.async_rename_item(msg["list_id"], msg["uid"], msg["name"])}


async def _item_complete(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_take_off(msg["list_id"], [msg["uid"]], COMPLETED)


async def _item_remove(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_take_off(msg["list_id"], [msg["uid"]], REMOVED)


async def _item_move(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_move_item(msg["list_id"], msg["uid"], msg.get("previous_uid"))


async def _history_delete(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_forget(msg["list_id"], msg["history_id"])


async def _history_clear(hass: HomeAssistant, data: ListsData, msg: Msg) -> None:
    await data.async_forget(msg["list_id"])


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: Msg
) -> None:
    """Send an event whenever a list changes, so pages can refresh."""

    @callback
    def forward() -> None:
        connection.send_message(websocket_api.event_message(msg["id"], {"changed": True}))

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SIGNAL_UPDATED, forward)
    connection.send_result(msg["id"])


_LIST = {vol.Required("list_id"): str}
_ITEM = {**_LIST, vol.Required("uid"): str}
_NAME = {vol.Required("name"): str}


@callback
def async_register(hass: HomeAssistant) -> None:
    for command in (
        _read("lists", {}, _lists),
        _read("list/get", _LIST, _get),
        _write("list/create", {**_NAME, vol.Optional("icon"): str}, _create),
        _write(
            "list/update", {**_LIST, vol.Optional("name"): str, vol.Optional("icon"): str}, _update
        ),
        _write("list/delete", _LIST, _delete),
        _write("item/add", {**_LIST, **_NAME}, _item_add),
        _write("item/rename", {**_ITEM, **_NAME}, _item_rename),
        _write("item/complete", _ITEM, _item_complete),
        _write("item/remove", _ITEM, _item_remove),
        _write("item/move", {**_ITEM, vol.Optional("previous_uid"): vol.Any(str, None)}, _item_move),
        _write("history/delete", {**_LIST, vol.Required("history_id"): str}, _history_delete),
        _write("history/clear", _LIST, _history_clear),
        ws_subscribe,
    ):
        websocket_api.async_register_command(hass, command)
