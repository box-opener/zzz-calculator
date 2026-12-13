"""Small presentation-only character catalog.

Calculation semantics remain in the reviewed compilers.  The catalog only
contains identity and asset metadata needed to render a roster.
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True, slots=True)
class CharacterCatalogItem:
    character_id: str
    display_name: str
    rarity: str
    element: str
    specialty: str
    image_path: str
    image_object_position: str = "50% 50%"
    code_name: str | None = None
    faction: str = ""

    def __post_init__(self) -> None:
        if not self.character_id.strip() or not self.display_name.strip():
            raise ValueError("catalog character identity is required")
        if not self.image_path.strip():
            raise ValueError("catalog character image_path is required")


@dataclass(frozen=True, slots=True)
class WEngineCatalogItem:
    wengine_id: str
    display_name: str
    rarity: str
    specialty: str
    icon_key: str
    signature_character_id: str | None = None

    def __post_init__(self) -> None:
        if not self.wengine_id.strip() or not self.display_name.strip():
            raise ValueError("catalog W-Engine identity is required")
        if not self.icon_key.strip():
            raise ValueError("catalog W-Engine icon_key is required")


@dataclass(frozen=True, slots=True)
class DriveDiscCatalogItem:
    set_id: str
    display_name: str
    icon_path: str
    two_piece_text: str
    four_piece_text: str
    two_piece_disposition: str
    four_piece_disposition: str
    ignored_two_piece_reason: str | None = None
    ignored_four_piece_reason: str | None = None


def supported_drive_disc_catalog() -> tuple[DriveDiscCatalogItem, ...]:
    from core.application.equipment import (
        DRIVE_DISC_REVIEWED_MAPPINGS,
        load_drive_disc_raw_record,
        stable_set_id,
    )
    from core.data.drive_discs.loader import DRIVE_DISC_SET_IDS

    items = []
    for raw_id in DRIVE_DISC_SET_IDS:
        raw = load_drive_disc_raw_record(stable_set_id(raw_id))
        reviewed = DRIVE_DISC_REVIEWED_MAPPINGS[raw_id]
        icon_name = raw.icon.rsplit("/", 1)[-1].removesuffix(".png")
        extension = "png" if raw_id in {"34300", "34400"} else "webp"
        items.append(
            DriveDiscCatalogItem(
                set_id=str(raw.set_id),
                display_name=raw.name,
                icon_path=f"/drive-discs/{icon_name}.{extension}",
                two_piece_text=raw.two_piece_text,
                four_piece_text=raw.four_piece_text,
                two_piece_disposition=reviewed.two_piece_disposition.value,
                four_piece_disposition=reviewed.four_piece_disposition.value,
                ignored_two_piece_reason=reviewed.ignored_two_piece_reason,
                ignored_four_piece_reason=reviewed.ignored_four_piece_reason,
            )
        )
    return tuple(items)


def supported_character_catalog() -> tuple[CharacterCatalogItem, ...]:
    from .registry import supported_character_registrations
    from core.data.loader import load_character_record

    items = []
    for registration in supported_character_registrations():
        catalog_item = registration.catalog
        raw = load_character_record(catalog_item.character_id)
        code_name = raw.get("code_name")
        if not isinstance(code_name, str) or not code_name.strip():
            raise ValueError(
                f"character source is missing its English code_name: {catalog_item.character_id}"
            )
        # These early source snapshots predate the camp metadata field.
        faction = next(iter(raw.get("camp", {}).values()), "")
        faction = faction or {"character:1311": "天琴座", "character:1431": "云岿山"}.get(catalog_item.character_id, "")
        image_path = catalog_item.image_path
        if "placeholder" in image_path:
            image_path = f"/characters/{catalog_item.character_id.split(':')[-1]}.png"
        items.append(replace(catalog_item, code_name=code_name, faction=faction, image_path=image_path))
    return tuple(sorted(items, key=lambda item: int(item.character_id.split(":")[-1]), reverse=True))


def supported_wengine_catalog() -> tuple[WEngineCatalogItem, ...]:
    from core.application.equipment import (
        load_wengine_raw_record,
        SIGNATURE_WENGINE_BY_CHARACTER,
    )
    from core.data.wengines.loader import supported_wengine_ids

    signature_characters = {
        wengine_id: character_id
        for character_id, wengine_id in SIGNATURE_WENGINE_BY_CHARACTER.items()
    }
    items = []
    for wengine_id in supported_wengine_ids():
        raw = load_wengine_raw_record(wengine_id)
        signature_character_id = signature_characters.get(wengine_id)
        items.append(
            WEngineCatalogItem(
                wengine_id=wengine_id,
                display_name=raw.name,
                rarity=raw.rarity,
                specialty=raw.specialty.value,
                icon_key=raw.icon,
                signature_character_id=(
                    str(signature_character_id)
                    if signature_character_id is not None
                    else None
                ),
            )
        )
    return tuple(items)


__all__ = [
    "CharacterCatalogItem",
    "DriveDiscCatalogItem",
    "WEngineCatalogItem",
    "supported_character_catalog",
    "supported_drive_disc_catalog",
    "supported_wengine_catalog",
]
