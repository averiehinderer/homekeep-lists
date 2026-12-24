"""The printable page for one list.

It's a page of its own, not part of the Lists panel, because the Home Assistant phone
apps can't print. They hand links to /api/ pages to the phone's browser, which can.
The browser isn't signed in, so the panel links here with a signed address that works
for an hour (see `_signPrint` in the panel).
"""

from __future__ import annotations

from html import escape
from http import HTTPStatus

from aiohttp import web

from homeassistant.components.http import KEY_HASS, HomeAssistantView

from .const import DOMAIN

TWO_COLUMNS_FROM = 25  # items; about what fits on one page in a single column

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<style>
  :root {{ color-scheme: light; }}
  body {{ font: 16px/1.35 system-ui, sans-serif; color: #000; background: #fff; max-width: 720px; margin: 0 auto; padding: 24px; }}
  header {{ display: flex; align-items: flex-start; gap: 16px; border-bottom: 2px solid #000; padding-bottom: 8px; margin-bottom: 8px; }}
  h1 {{ flex: 1; min-width: 0; font-size: 26px; line-height: 1.2; margin: 0; overflow-wrap: anywhere; }}
  time {{ font-size: 14px; padding-top: 8px; white-space: nowrap; }}
  button {{ font: inherit; font-weight: 500; min-height: 44px; padding: 0 20px; margin-bottom: 16px; border: none; border-radius: 8px; background: #0277bd; color: #fff; cursor: pointer; }}
  ul {{ list-style: none; margin: 0; padding: 0; }}
  li {{ display: flex; gap: 12px; padding: 7px 0; border-bottom: 1px solid #ccc; break-inside: avoid; overflow-wrap: anywhere; }}
  li::before {{ content: ""; flex: none; width: 15px; height: 15px; margin-top: 2px; border: 1.5px solid #000; border-radius: 3px; }}
  li span {{ min-width: 0; }}
  @page {{ margin: 15mm; }}
  @media print {{
    body {{ max-width: none; padding: 0; }}
    button {{ display: none; }}
    ul.two {{ columns: 2; column-gap: 32px; }}
  }}
</style>
</head>
<body>
{button}
<header><h1>{name}</h1><time></time></header>
{items}
<script>
  document.querySelector("time").textContent = new Date().toLocaleDateString(undefined, {{ dateStyle: "medium" }});
  const button = document.querySelector("button");
  if (button) {{
    button.addEventListener("click", () => window.print());
    window.addEventListener("load", () => window.print());
  }}
</script>
</body>
</html>
"""


def render(name: str, items: list[str]) -> str:
    """The page's HTML. It opens the print dialog by itself, unless there's nothing to print."""
    if items:
        two = ' class="two"' if len(items) >= TWO_COLUMNS_FROM else ""
        rows = "\n".join(f"<li><span>{escape(item)}</span></li>" for item in items)
        body, button = f"<ul{two}>\n{rows}\n</ul>", "<button>Print</button>"
    else:
        body, button = "<p>Nothing on this list.</p>", ""
    return PAGE.format(name=escape(name), items=body, button=button)


class PrintView(HomeAssistantView):
    """GET /api/homekeep_lists/print/<list id>, signed in or with a signed address."""

    url = f"/api/{DOMAIN}/print/{{list_id}}"
    name = f"api:{DOMAIN}:print"

    async def get(self, request: web.Request, list_id: str) -> web.Response:
        data = request.app[KEY_HASS].data[DOMAIN].get("data")
        lst = data.lists.get(list_id) if data else None
        if lst is None:
            return web.Response(text="That list doesn't exist.", status=HTTPStatus.NOT_FOUND)
        return web.Response(
            text=render(lst["name"], [item["name"] for item in lst["items"]]),
            content_type="text/html",
            headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
        )
