# Plan: Homekeep Lists

Replace Alexa's lists with ones kept in Home Assistant, used from computers, phones and voice assistants.

1. **Foundation** (done): storage, history, a to-do entity per list, the API for the page, tests.
2. **Lists page** (done): "Lists" in the sidebar, full width, a square button per list with its icon, and a button for new lists. A list's page has its items, its history (tap to put back), name and icon editing, and delete. Live sync.
3. **Printable view** (done) for each list, checked from a computer and the phone app.
4. **Voice check** (on hold until the local voice setup is ready) on real devices, with the local LLM.

## Decisions
- Each list is a native `todo` entity, so Home Assistant's own sentences and LLM tools work and there's no voice code here.
- Everything goes through `ListsData` in `store.py`, so history is the same whoever makes the change.
- Checked-off items stay on the entity as completed, after the open ones, because Home Assistant's "remove" takes the first match by name.
- Every add gets a new id and old check-offs are only cleared at startup, so Home Assistant's added, completed and removed triggers each fire only when they should.
- History has one record per different item, so a weekly item doesn't fill it.
- The printable page is served under `/api/` with a signed link, because the phone apps can't print and hand such links to the phone's browser.
- Wake words are out of scope.
