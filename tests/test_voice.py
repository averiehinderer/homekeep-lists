"""Spoken sentences, and the tools Assist hands to an LLM, reach our lists."""

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import llm
from homeassistant.setup import async_setup_component


@pytest.fixture
async def lists(hass, data):
    assert await async_setup_component(hass, "conversation", {})
    assert await async_setup_component(hass, "intent", {})
    shopping = await data.async_create_list("Shopping list")
    costco = await data.async_create_list("Costco")
    await hass.async_block_till_done()
    return shopping, costco


async def _say(hass, text):
    result = await conversation.async_converse(hass, text, None, Context(), language="en")
    await hass.async_block_till_done()
    assert result.response.response_type.value == "action_done", result.response.as_dict()


async def test_sentences(hass, data, lists):
    shopping, costco = lists
    await _say(hass, "add eggs to my shopping list")
    await _say(hass, "add cheese to my Costco list")
    await _say(hass, "put milk on the costco list")
    assert [i["name"].casefold() for i in shopping["items"]] == ["eggs"]
    assert [i["name"].casefold() for i in costco["items"]] == ["cheese", "milk"]

    await _say(hass, "remove cheese from my Costco list")
    await _say(hass, "check off milk on my costco list")
    assert costco["items"] == []
    assert [h["name"].casefold() for h in costco["history"]] == ["milk", "cheese"]
    # The sentences in Home Assistant 2026.3 treat "remove" as checking off.
    assert costco["history"][1]["action"] in ("removed", "completed")


async def test_remove_takes_the_open_one(hass, data, lists):
    """Last week's checked-off cheese doesn't get in the way of today's."""
    _, costco = lists
    await _say(hass, "add cheese to my Costco list")
    await _say(hass, "check off cheese on my costco list")
    await _say(hass, "add cheese to my Costco list")
    assert (len(costco["items"]), len(costco["completed"])) == (1, 1)
    await _say(hass, "remove cheese from my Costco list")
    assert costco["items"] == []
    assert costco["history"][0]["count"] == 2


async def test_new_name_works_right_away(hass, data, lists):
    _, costco = lists
    await data.async_update_list(costco["id"], name="Hardware store")
    await _say(hass, "add nails to my hardware store list")
    assert [i["name"].casefold() for i in costco["items"]] == ["nails"]


async def test_llm_tools(hass, data, lists):
    """What a local LLM does with "add eggs", "what's on it" and "remove eggs"."""
    shopping, _ = lists
    context = llm.LLMContext(
        platform="test",
        context=Context(),
        language="en",
        assistant=conversation.DOMAIN,
        device_id=None,
    )
    api = await llm.async_get_api(hass, llm.LLM_API_ASSIST, context)

    async def use(suffix, **args):
        # Newer Home Assistant versions put "todo__" in front of tool names.
        tool = next(t.name for t in api.tools if t.name.endswith(suffix))
        return await api.async_call_tool(llm.ToolInput(tool_name=tool, tool_args=args))

    # An LLM may use the name with or without "list".
    await use("HassListAddItem", item="eggs", name="Shopping")
    await use("HassListAddItem", item="tea", name="Shopping list")
    assert "eggs" in str(await use("get_items", todo_list="Shopping list")).casefold()
    await use("HassListRemoveItem", item="eggs", name="Shopping list")
    await use("HassListCompleteItem", item="tea", name="Shopping")
    assert shopping["items"] == []
    assert [h["action"] for h in shopping["history"]] == ["completed", "removed"]
