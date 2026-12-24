"""Print the libraries the tests need, at the versions this Home Assistant pins.

Home Assistant installs an integration's libraries when it loads, but tests can't.
Usage: pip install $(python tests/pinned.py)
"""

import json
from pathlib import Path

import homeassistant

ROOT = Path(homeassistant.__file__).parent
conversation = json.loads((ROOT / "components/conversation/manifest.json").read_text())
constraints = (ROOT / "package_constraints.txt").read_text().splitlines()
print(
    *conversation["requirements"],  # for the voice tests
    *(line for line in constraints if line.startswith("habluetooth==")),  # for the test plugin
)
