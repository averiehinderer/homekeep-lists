# Plan: Homekeep Lists

Replace Alexa's lists with ones kept in Home Assistant, used from computers, phones and voice assistants.

1. **Foundation** (done): storage, history, a to-do entity per list, the API for the page, tests.
2. **Lists page**: "Lists" in the sidebar, full width, a square button per list with its icon, and a button for new lists. A list's page has its items, its history (tap to put back), name and icon editing, and delete. Live sync.
3. **Printable view** for each list, checked from a computer and the phone app.
4. **Voice check** on real devices, with the local LLM.

## Decisions
- Each list is a native `todo` entity, so Home Assistant's own sentences and LLM tools work and there's no voice code here.
- Everything goes through `ListsData` in `store.py`, so history is the same whoever makes the change.
- Checked-off items leave the entity instead of staying as completed. Otherwise "remove cheese" could match an old, completed cheese.
- History has one record per different item, so a weekly item doesn't fill it.
- Wake words are out of scope.
