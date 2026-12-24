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
# Check-offs kept as completed on the to-do entity. Home Assistant tells automations
# that an item was removed when it disappears, so old ones are only cleared out at
# startup, when nothing is watching yet. The hard limit is for very long uptimes.
KEEP_COMPLETED = 50
MAX_COMPLETED = 500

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
        for lst in self.lists.values():
            lst["completed"] = lst.get("completed", [])[:KEEP_COMPLETED]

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
            "completed": [],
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

    def _item(self, lst: dict[str, Any], uid: str, where: str = "items") -> dict[str, Any]:
        for item in lst[where]:
            if item["uid"] == uid:
                return item
        raise ValueError("That item isn't on the list any more")

    @staticmethod
    def _open_named(lst: dict[str, Any], name: str) -> dict[str, Any] | None:
        return next((i for i in lst["items"] if i["name"].casefold() == name.casefold()), None)

    async def async_add_item(self, list_id: str, name: str) -> dict[str, Any]:
        """Add an item. One that's already on the list isn't added twice."""
        lst = self.get(list_id)
        name = _clean(name, MAX_ITEM_NAME, "Item")
        if item := self._open_named(lst, name):
            return item
        item = {"uid": ulid_now(), "name": name, "added_at": dt_util.utcnow().isoformat()}
        lst["items"].append(item)
        await self.async_save()
        return item

    async def async_rename_item(self, list_id: str, uid: str, name: str) -> dict[str, Any]:
        lst = self.get(list_id)
        item = self._item(lst, uid)
        name = _clean(name, MAX_ITEM_NAME, "Item")
        if self._open_named(lst, name) not in (None, item):
            raise ValueError(f"{name} is already on the list")
        item["name"] = name
        await self.async_save()
        return item

    async def async_take_off(self, list_id: str, uids: list[str], action: str) -> None:
        """Move open items to the history, as completed or removed."""
        lst = self.get(list_id)
        self._take_off(lst, [self._item(lst, uid) for uid in dict.fromkeys(uids)], action)
        await self.async_save()

    def _take_off(self, lst: dict[str, Any], items: list[dict[str, Any]], action: str) -> None:
        for item in items:
            lst["items"].remove(item)
            self._remember(lst, item["name"], action)
            if action == COMPLETED:
                done = {**item, "completed_at": dt_util.utcnow().isoformat()}
                lst["completed"].insert(0, done)
        del lst["completed"][MAX_COMPLETED:]

    async def async_delete_items(self, list_id: str, uids: list[str]) -> None:
        """Remove open items, or clear completed ones, which stay in the history."""
        lst = self.get(list_id)
        wanted = dict.fromkeys(uids)
        done = [i for i in lst["completed"] if i["uid"] in wanted]
        done_uids = {i["uid"] for i in done}
        still_open = [self._item(lst, uid) for uid in wanted if uid not in done_uids]
        self._take_off(lst, still_open, REMOVED)
        for item in done:
            lst["completed"].remove(item)
        await self.async_save()

    async def async_uncheck(self, list_id: str, uid: str) -> None:
        """Undo a check-off: back on the list, and that time isn't counted."""
        lst = self.get(list_id)
        item = self._item(lst, uid, "completed")
        if self._open_named(lst, item["name"]):
            raise ValueError(f"{item['name']} is already on the list")
        lst["completed"].remove(item)
        lst["items"].append({k: v for k, v in item.items() if k != "completed_at"})
        for record in lst["history"]:
            if record["name"].casefold() == item["name"].casefold():
                record["count"] -= 1
                if not record["count"]:
                    lst["history"].remove(record)
                break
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
        """Delete one history record, or all of them, and the check-offs behind them."""
        lst = self.get(list_id)
        if history_id is None:
            lst["history"].clear()
            lst["completed"].clear()
        else:
            record = next((h for h in lst["history"] if h["id"] == history_id), None)
            if record is None:
                raise ValueError("That isn't in the history any more")
            lst["history"].remove(record)
            key = record["name"].casefold()
            lst["completed"][:] = [i for i in lst["completed"] if i["name"].casefold() != key]
        await self.async_save()


def _icon(icon: str | None) -> str:
    icon = (icon or "").strip()
    if not icon:
        return DEFAULT_ICON
    if not _ICON_RE.match(icon):
        raise ValueError("Icons look like mdi:cart")
    return icon
