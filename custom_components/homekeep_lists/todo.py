"""A to-do entity for each list, so automations and voice assistants can use it."""

from __future__ import annotations

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SIGNAL_UPDATED
from .store import COMPLETED, ListsData, other_spoken_name


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Keep one entity per list, adding and removing them as lists come and go."""
    data: ListsData = hass.data[DOMAIN]["data"]
    registry = er.async_get(hass)
    known: set[str] = set()

    @callback
    def sync() -> None:
        if new := [list_id for list_id in data.lists if list_id not in known]:
            known.update(new)
            async_add_entities(ListEntity(data, list_id) for list_id in new)
        for list_id in known - set(data.lists):
            known.discard(list_id)
            # Removing it from the registry also removes the entity itself.
            if entity_id := registry.async_get_entity_id("todo", DOMAIN, list_id):
                registry.async_remove(entity_id)

    sync()
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_UPDATED, sync))


class ListEntity(TodoListEntity):
    """One list: its open items, then recent check-offs as completed."""

    _attr_should_poll = False
    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.MOVE_TODO_ITEM
    )

    def __init__(self, data: ListsData, list_id: str) -> None:
        self._data = data
        self._list_id = list_id
        self._attr_unique_id = list_id
        self._load()

    @callback
    def _load(self) -> None:
        lst = self._data.lists[self._list_id]
        self._attr_name = lst["name"]
        self._attr_icon = lst["icon"]
        # Open items go first: "remove cheese" takes the first cheese it finds, and
        # that has to be the one still to buy, not one checked off last week.
        self._attr_todo_items = [
            TodoItem(uid=i["uid"], summary=i["name"], status=TodoItemStatus.NEEDS_ACTION)
            for i in lst["items"]
        ] + [
            TodoItem(
                uid=i["uid"],
                summary=i["name"],
                status=TodoItemStatus.COMPLETED,
                completed=dt_util.parse_datetime(i["completed_at"]),
            )
            for i in lst["completed"]
        ]

    async def async_added_to_hass(self) -> None:
        self._set_alias(None)
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_UPDATED, self._updated)
        )

    @callback
    def _updated(self) -> None:
        if self._list_id not in self._data.lists:
            return  # deleted; the entity is on its way out
        old_name = self._attr_name
        self._load()
        if self._attr_name != old_name:
            self._set_alias(old_name)
        self.async_write_ha_state()

    @callback
    def _set_alias(self, old_name: str | None) -> None:
        """Let people say the name with or without "list"; keep their own aliases."""
        registry = er.async_get(self.hass)
        if (entry := registry.async_get(self.entity_id)) is None:
            return
        alias = other_spoken_name(self._attr_name)
        stale = other_spoken_name(old_name) if old_name else None
        # A set in older Home Assistant versions, an ordered list in newer ones.
        aliases = [a for a in entry.aliases if a not in (stale, alias)] + [alias]
        registry.async_update_entity(self.entity_id, aliases=type(entry.aliases)(aliases))

    async def async_create_todo_item(self, item: TodoItem) -> None:
        try:
            await self._data.async_add_item(self._list_id, item.summary or "")
        except ValueError as err:
            raise ServiceValidationError(str(err)) from err

    async def async_update_todo_item(self, item: TodoItem) -> None:
        try:
            current = next(i for i in self._attr_todo_items or [] if i.uid == item.uid)
            was_done = current.status == TodoItemStatus.COMPLETED
            done = item.status == TodoItemStatus.COMPLETED
            if was_done and not done:
                await self._data.async_uncheck(self._list_id, item.uid)
            if item.summary and item.summary != current.summary:
                if was_done and done:
                    raise ValueError("Completed items can't be renamed")
                await self._data.async_rename_item(self._list_id, item.uid, item.summary)
            if done and not was_done:
                await self._data.async_take_off(self._list_id, [item.uid], COMPLETED)
        except StopIteration:
            raise ServiceValidationError("That item isn't on the list any more") from None
        except ValueError as err:
            raise ServiceValidationError(str(err)) from err

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        try:
            await self._data.async_delete_items(self._list_id, uids)
        except ValueError as err:
            raise ServiceValidationError(str(err)) from err

    async def async_move_todo_item(self, uid: str, previous_uid: str | None = None) -> None:
        try:
            await self._data.async_move_item(self._list_id, uid, previous_uid)
        except ValueError as err:
            raise ServiceValidationError(str(err)) from err
