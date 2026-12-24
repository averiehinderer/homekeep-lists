"""The printable page: what's on it, and who can open it."""

from custom_components.homekeep_lists.print_view import TWO_COLUMNS_FROM, render


async def test_signed_link_works_without_signing_in(
    hass, data, hass_ws_client, hass_client_no_auth
):
    lst = await data.async_create_list("Shopping")
    await data.async_add_item(lst["id"], "Mac & <b>cheese</b>")
    done = await data.async_add_item(lst["id"], "Eggs")
    await data.async_take_off(lst["id"], [done["uid"]], "completed")
    path = f"/api/homekeep_lists/print/{lst['id']}"

    browser = await hass_client_no_auth()
    assert (await browser.get(path)).status == 401

    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": "auth/sign_path", "path": path, "expires": 3600})
    signed = (await ws.receive_json())["result"]["path"]
    resp = await browser.get(signed)
    assert resp.status == 200
    page = await resp.text()
    assert "<h1>Shopping</h1>" in page
    assert "Mac &amp; &lt;b&gt;cheese&lt;/b&gt;" in page
    assert "Eggs" not in page

    # The signature is for this list only.
    other = await data.async_create_list("Gifts")
    assert (await browser.get(signed.replace(lst["id"], other["id"]))).status == 401


async def test_missing_list(data, hass_client):
    client = await hass_client()
    assert (await client.get("/api/homekeep_lists/print/nope")).status == 404


def test_layout():
    assert 'class="two"' not in render("Short", ["a"] * (TWO_COLUMNS_FROM - 1))
    assert 'class="two"' in render("Long", ["a"] * TWO_COLUMNS_FROM)
    assert "<button>" not in render("Empty", [])
