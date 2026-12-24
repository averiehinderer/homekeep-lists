"""Persistent storage for lists, their items and their history.

Everything that changes a list (the Lists page, automations, voice) goes through
ListsData, so history is recorded the same way whoever made the change.
"""

from __future__ import annotations

import re
from typing import Any

from homeassistant.auth.models import User
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
from homeassistant.util.ulid import ulid_now

from .const import DEFAULT_ICON, DOMAIN, SIGNAL_UPDATED

STORAGE_KEY = f"{DOMAIN}.lists"
STORAGE_VERSION = 1
MAX_LIST_NAME = 60
MAX_ITEM_NAME = 200
MAX_HISTORY = 500  # different items remembered per list; the oldest drop off

COMPLETED = "completed"
REMOVED = "removed"

_ICON_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*:[a-z0-9]+(-[a-z0-9]+)*$")
_LIST_SUFFIX_RE = re.compile(r"\s+list$", re.IGNORECASE)


def _clean(value: str, limit: int, what: str) -> str:
    value = " ".join(value.split())
    if not value:
        raise ValueError(f"{what} can't be empty")
    if len(value) > limit:
        raise ValueError(f"{what} can't be longer than {limit} characters")
    return value


def spoken_key(name: str) -> str:
    """What a list is called out loud: "Costco" and "Costco list" are the same."""
    return _LIST_SUFFIX_RE.sub("", name.strip()).casefold()


def other_spoken_name(name: str) -> str:
    """The name with "list" added, or taken off if it's already there."""
    short = _LIST_SUFFIX_RE.sub("", name)
    return short if short != name else f"{name} list"


class ListsData:
    """In-memory lists, saved to .storage/homekeep_lists.lists."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.lists: dict[str, dict[str, Any]] = {}

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.lists = {lst["id"]: lst for lst in data.get("lists", [])}

    async def async_save(self) -> None:
        await self._store.async_save({"lists": list(self.lists.values())})
        # Every change goes through here: update entities and open pages.
        async_dispatcher_send(self.hass, SIGNAL_UPDATED)

    @staticmethod
    def can_edit(user: User | None) -> bool:
        """Anyone Home Assistant lets control entities, so not read-only accounts."""
        return user is not None and (
            user.is_admin or user.permissions.access_all_entities(POLICY_CONTROL)
        )

    # Lists

    def get(self, list_id: str) -> dict[str, Any]:
        if (lst := self.lists.get(list_id)) is None:
            raise ValueError("That list doesn't exist")
        return lst

    def _list_name(self, name: str, except_id: str | None = None) -> str:
        name = _clean(name, MAX_LIST_NAME, "List name")
        if any(
            spoken_key(lst["name"]) == spoken_key(name)
            for lst in self.lists.values()
            if lst["id"] != except_id
        ):
            raise ValueError(f"There's already a list called {name}")
        return name

    async def async_create_list(self, name: str, icon: str | None = None) -> dict[str, Any]:
        lst = {
            "id": ulid_now(),
            "name": self._list_name(name),
            "icon": _icon(icon),
            "created_at": dt_util.utcnow().isoformat(),
            "items": [],
            "history": [],
        }
        self.lists[lst["id"]] = lst
        await self.async_save()
        return lst

    async def async_update_list(
        self, list_id: str, *, name: str | None = None, icon: str | None = None
    ) -> dict[str, Any]:
        """Change the name, the icon or both. An empty icon goes back to the default."""
        lst = self.get(list_id)
        changes: dict[str, Any] = {}
        if name is not None:
            changes["name"] = self._list_name(name, except_id=list_id)
        if icon is not None:
            changes["icon"] = _icon(icon)
        lst.update(changes)
        await self.async_save()
        return lst

    async def async_delete_list(self, list_id: str) -> None:
        """Delete a list with its items and history."""
        self.get(list_id)
        del self.lists[list_id]
        await self.async_save()

    # Items

    def _item(self, lst: dict[str, Any], uid: str) -> dict[str, Any]:
        for item in lst["items"]:
            if item["uid"] == uid:
                return item
        raise ValueError("That item isn't on the list any more")

    async def async_add_item(self, list_id: str, name: str) -> dict[str, Any]:
        """Add an item. One that's already on the list isn't added twice."""
        lst = self.get(list_id)
        name = _clean(name, MAX_ITEM_NAME, "Item")
        for item in lst["items"]:
            if item["name"].casefold() == name.casefold():
                return item
        item = {"uid": ulid_now(), "name": name, "added_at": dt_util.utcnow().isoformat()}
        lst["items"].append(item)
        await self.async_save()
        return item

    async def async_rename_item(self, list_id: str, uid: str, name: str) -> dict[str, Any]:
        lst = self.get(list_id)
        item = self._item(lst, uid)
        name = _clean(name, MAX_ITEM_NAME, "Item")
        if any(
            i["uid"] != uid and i["name"].casefold() == name.casefold() for i in lst["items"]
        ):
            raise ValueError(f"{name} is already on the list")
        item["name"] = name
        await self.async_save()
        return item

    async def async_take_off(self, list_id: str, uids: list[str], action: str) -> None:
        """Move items from the list to its history, as completed or removed."""
        lst = self.get(list_id)
        items = [self._item(lst, uid) for uid in dict.fromkeys(uids)]
        for item in items:
            lst["items"].remove(item)
            self._remember(lst, item["name"], action)
        await self.async_save()

    async def async_move_item(self, list_id: str, uid: str, previous_uid: str | None) -> None:
        """Put an item right after another one, or first."""
        lst = self.get(list_id)
        item = self._item(lst, uid)
        if uid == previous_uid:
            return
        previous = self._item(lst, previous_uid) if previous_uid else None
        lst["items"].remove(item)
        lst["items"].insert(lst["items"].index(previous) + 1 if previous else 0, item)
        await self.async_save()

    # History: one record per different item, most recent first

    @staticmethod
    def _remember(lst: dict[str, Any], name: str, action: str) -> None:
        key = name.casefold()
        old = next((h for h in lst["history"] if h["name"].casefold() == key), None)
        if old:
            lst["history"].remove(old)
        lst["history"].insert(
            0,
            {
                "id": old["id"] if old else ulid_now(),
                "name": name,
                "action": action,
                "at": dt_util.utcnow().isoformat(),
                "count": (old["count"] if old else 0) + 1,
            },
        )
        del lst["history"][MAX_HISTORY:]

    async def async_forget(self, list_id: str, history_id: str | None = None) -> None:
        """Delete one history record, or all of them."""
        lst = self.get(list_id)
        if history_id is None:
            lst["history"].clear()
        else:
            kept = [h for h in lst["history"] if h["id"] != history_id]
            if len(kept) == len(lst["history"]):
                raise ValueError("That isn't in the history any more")
            lst["history"][:] = kept
        await self.async_save()


def _icon(icon: str | None) -> str:
    icon = (icon or "").strip()
    if not icon:
        return DEFAULT_ICON
    if not _ICON_RE.match(icon):
        raise ValueError("Icons look like mdi:cart")
    return icon
