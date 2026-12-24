# Homekeep Lists

Shared household lists for Home Assistant, such as shopping, Costco or packing. A companion to [Homekeep Chores](https://github.com/averiehinderer/homekeep).

## Features

- **Lists page** in the sidebar: a square button for each list, with an icon you choose. It works on phones and computers, and changes show up everywhere right away.
- **On a list**: add items, check them off, tap one to rename it, or remove it. Tap something in the history to put it back.
- **Print** a list with checkboxes from the printer button. Long lists print in two columns.
- **Each list is a Home Assistant to-do list**, so automations, dashboards and voice assistants can all use it.
- **History** for each list: every different item that was checked off or removed, when, and how many times. The 500 most recent are kept.
- **No doubles**: adding something that's already on the list changes nothing.
- **Voice**, with the sentences Home Assistant already knows, or an LLM connected to Assist:
  - "Add eggs to my shopping list"
  - "Remove cheese from my Costco list"
  - "Check off milk on my Costco list"
- **Say it with or without "list"**: a list named "Costco" also answers to "Costco list", and the other way round. Two lists can't differ only by that word.
- **Read-only accounts** can look but not change anything.

## Install

1. In Home Assistant, open the Marketplace (HACS) › ⋮ › **Custom repositories**.
2. Add `https://github.com/averiehinderer/homekeep-lists` with type **Integration**.
3. Install **Homekeep Lists** and restart Home Assistant.
4. Settings › Devices & services › **Add integration** › Homekeep Lists.

Requires Home Assistant 2026.3 or newer.

## Good to know

- Checked-off items stay on the to-do list as *completed*, below the open ones, so automations can tell *completed* from *removed*. Each time Home Assistant starts, only the 50 most recent are kept there; the history is separate.
- "Remove cheese" takes the open cheese if there is one. If the only cheese is already checked off, it clears that check-off and the history keeps it.
- In Home Assistant 2026.3, the spoken sentence "remove … from …" is treated as checking the item off, so the history says *completed*.
- New lists are available to Assist unless you've turned off exposing new entities under Settings › Voice assistants.
- The printer button opens the list in a new browser tab, also from the phone apps, which can't print themselves. That tab's address works for up to an hour without signing in, so don't share it.

## Links

| Path | Opens |
| --- | --- |
| `/homekeep-lists` | All lists |
| `/homekeep-lists?list=<id>` | One list (copy the address while it's open) |

## Data

Stored in Home Assistant's `.storage/homekeep_lists.lists` (included in backups). Deleting a list deletes its history.

## Develop

Needs Python 3.14.

```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
pip install $(python tests/pinned.py)
pytest
```

The page is a plain web component in `custom_components/homekeep_lists/frontend/` with no build step.
