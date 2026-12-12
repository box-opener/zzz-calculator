"""Load reviewed character source records from package data.

The character-specific ``source`` modules remain responsible for validating
and normalizing their own raw shape.  This module only owns the production
resource boundary so application code never has to reach into ``tests``.
"""

from __future__ import annotations

import json
from importlib import resources
from typing import Any


_CHARACTER_FILES = {
    "character:1011": "anby.json",
    "character:1021": "nekomata.json",
    "character:1031": "nicole.json",
    "character:1041": "soldier11.json",
    "character:1051": "yidhari.json",
    "character:1581": "remielle.json",
    "character:1601": "sunbringer.json",
    "character:1611": "claret.json",
    "character:1621": "roxy.json",
    "character:1631": "severian.json",
    "character:1641": "phoenix.json",
    "character:1651": "kafka.json",
    "character:1661": "robin.json",
    "character:1591": "sigrid.json",
    "character:1561": "velina.json",
    "character:1311": "astra.json",
    "character:1431": "ye_shunguang.json",
    "character:1401": "alice.json",
    "character:1411": "yuzuha.json",
    "character:1421": "yinhu.json",
    "character:1441": "manato.json",
    "character:1461": "seed.json",
    "character:1471": "banyue.json",
    "character:1491": "sunna.json",
    "character:1501": "aria.json",
    "character:1511": "nangongyu.json",
    "character:1521": "cissia.json",
    "character:1531": "starlight_billy.json",
    "character:1541": "promeia.json",
    "character:1551": "pyrois.json",
    "character:1571": "norma.json",
    "character:1361": "trigger.json",
    "character:1091": "miyabi.json",
    "character:1371": "yixuan.json",
    "character:1451": "lucia.json",
    "character:1481": "dialyn.json",
    "character:1221": "yanagi.json",
    "character:1331": "vivian.json",
    "character:1341": "zhao.json",
    "character:1251": "qingyi.json",
    "character:1061": "corin.json",
    "character:1071": "caesar.json",
    "character:1081": "billy.json",
    "character:1101": "koleda.json",
    "character:1111": "anton.json",
    "character:1121": "ben.json",
    "character:1131": "soukaku.json",
    "character:1141": "lycaon.json",
    "character:1151": "lucy.json",
    "character:1161": "lighter.json",
    "character:1171": "burnice.json",
    "character:1181": "grace.json",
    "character:1191": "ellen.json",
    "character:1201": "harumasa.json",
    "character:1211": "rina.json",
    "character:1241": "zhu_yuan.json",
    "character:1261": "jane_doe.json",
    "character:1271": "seth.json",
    "character:1281": "piper.json",
    "character:1351": "pulchra.json",
    "character:1381": "soldier0_anby.json",
    "character:1391": "ju_fufu.json",
    "character:1291": "hugo.json",
    "character:1301": "orphie_magus.json",
    "character:1321": "evelyn.json",
}


def load_character_record(character_id: str) -> dict[str, Any]:
    """Return a fresh raw record for a supported production character."""

    try:
        filename = _CHARACTER_FILES[character_id]
    except KeyError as exc:
        raise ValueError(f"unsupported production character: {character_id}") from exc

    resource = resources.files("core.data.characters").joinpath(filename)
    with resource.open("rb") as stream:
        payload = json.load(stream)
    if not isinstance(payload, dict):
        raise ValueError(f"production character record must be an object: {filename}")
    return payload


def supported_character_ids() -> tuple[str, ...]:
    """Return stable IDs available to the current production build."""

    return tuple(_CHARACTER_FILES)


__all__ = ["load_character_record", "supported_character_ids"]
