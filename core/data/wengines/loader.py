"""Load the reviewed W-Engine raw fixture sets."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any


_WENGINE_FILES = {
    "wengine:12001": "12001.json",
    "wengine:12002": "12002.json",
    "wengine:12003": "12003.json",
    "wengine:12004": "12004.json",
    "wengine:12005": "12005.json",
    "wengine:12006": "12006.json",
    "wengine:12007": "12007.json",
    "wengine:12008": "12008.json",
    "wengine:12009": "12009.json",
    "wengine:12010": "12010.json",
    "wengine:12011": "12011.json",
    "wengine:12012": "12012.json",
    "wengine:12013": "12013.json",
    "wengine:12014": "12014.json",
    "wengine:12015": "12015.json",
    "wengine:12016": "12016.json",
    "wengine:13001": "13001.json",
    "wengine:13002": "13002.json",
    "wengine:13003": "13003.json",
    "wengine:13004": "13004.json",
    "wengine:13005": "13005.json",
    "wengine:13006": "13006.json",
    "wengine:13007": "13007.json",
    "wengine:13008": "13008.json",
    "wengine:13009": "13009.json",
    "wengine:13010": "13010.json",
    "wengine:13011": "13011.json",
    "wengine:13012": "13012.json",
    "wengine:13013": "13013.json",
    "wengine:13014": "13014.json",
    "wengine:13015": "13015.json",
    "wengine:13016": "13016.json",
    "wengine:13017": "13017.json",
    "wengine:13018": "13018.json",
    "wengine:13019": "13019.json",
    "wengine:13020": "13020.json",
    "wengine:13021": "13021.json",
    "wengine:13101": "13101.json",
    "wengine:13106": "13106.json",
    "wengine:13108": "13108.json",
    "wengine:13111": "13111.json",
    "wengine:13112": "13112.json",
    "wengine:13113": "13113.json",
    "wengine:13115": "13115.json",
    "wengine:13127": "13127.json",
    "wengine:13128": "13128.json",
    "wengine:13135": "13135.json",
    "wengine:13142": "13142.json",
    "wengine:13144": "13144.json",
    "wengine:14001": "14001.json",
    "wengine:14002": "14002.json",
    "wengine:14003": "14003.json",
    "wengine:14105": "14105.json",
    "wengine:14107": "14107.json",
    "wengine:14109": "14109.json",
    "wengine:14110": "14110.json",
    "wengine:14114": "14114.json",
    "wengine:14116": "14116.json",
    "wengine:14117": "14117.json",
    "wengine:14118": "14118.json",
    "wengine:14122": "14122.json",
    "wengine:14125": "14125.json",
    "wengine:14126": "14126.json",
    "wengine:14129": "14129.json",
    "wengine:14130": "14130.json",
    "wengine:14132": "14132.json",
    "wengine:14133": "14133.json",
    "wengine:14134": "14134.json",
    "wengine:14137": "14137.json",
    "wengine:14138": "14138.json",
    "wengine:14139": "14139.json",
    "wengine:13103": "13103.json",
    "wengine:14102": "14102.json",
    "wengine:14104": "14104.json",
    "wengine:14119": "14119.json",
    "wengine:14120": "14120.json",
    "wengine:14121": "14121.json",
    "wengine:14124": "14124.json",
    "wengine:14131": "14131.json",
    "wengine:14143": "14143.json",
    "wengine:14145": "14145.json",
    "wengine:14146": "14146.json",
    "wengine:14147": "14147.json",
    "wengine:14148": "14148.json",
    "wengine:14149": "14149.json",
    "wengine:14150": "14150.json",
    "wengine:14151": "14151.json",
    "wengine:14152": "14152.json",
    "wengine:14153": "14153.json",
    "wengine:14154": "14154.json",
    "wengine:14155": "14155.json",
    "wengine:14156": "14156.json",
    "wengine:14157": "14157.json",
    "wengine:14158": "14158.json",
    "wengine:14159": "14159.json",
    "wengine:14160": "14160.json",
    "wengine:14163": "14163.json",
    "wengine:14164": "14164.json",
    "wengine:14165": "14165.json",
    "wengine:14166": "14166.json",
    "wengine:14161": "14161.json",
    "wengine:14162": "14162.json",
    "wengine:14136": "14136.json",
    "wengine:14140": "14140.json",
    "wengine:14141": "14141.json",
}


def load_wengine_record(wengine_id: str) -> dict[str, Any]:
    try:
        filename = _WENGINE_FILES[wengine_id]
    except KeyError as exc:
        raise ValueError(f"unsupported reviewed W-Engine: {wengine_id}") from exc
    resource = resources.files("core.data.wengines").joinpath(filename)
    with resource.open("rb") as stream:
        payload = json.load(stream)
    if not isinstance(payload, dict):
        raise ValueError(f"W-Engine raw record must be an object: {filename}")
    return payload


def supported_wengine_ids() -> tuple[str, ...]:
    return tuple(_WENGINE_FILES)


__all__ = ["load_wengine_record", "supported_wengine_ids"]
