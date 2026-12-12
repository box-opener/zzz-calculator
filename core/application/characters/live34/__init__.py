"""Nanoka 3.4 release agents, compiled from packaged Chinese records."""

from core.types import CharacterRole as Role, Element
from .builder import Builder, Config, mapping
from .curves import AGENTS
from .team import roxy, robin, severian, wind_state
from .anomaly import phoenix, kafka, standard_records
from .vanguard import vanguard


def compile_agent(
    owner, data, config, roles, elements, same_camp, stun_allies, wind_owners
):
    eligible = {
        "character:1601": bool(roles & {Role.STUN, Role.DEFENSE, Role.VANGUARD}),
        "character:1611": bool(roles & {Role.STUN, Role.VANGUARD})
        or Element.ELECTRIC in elements,
        "character:1621": bool(roles & {Role.ATTACK, Role.RUPTURE, Role.VANGUARD}),
        "character:1631": bool(roles & {Role.SUPPORT, Role.STUN}) or same_camp,
        "character:1641": Role.ANOMALY in roles or same_camp,
        "character:1651": bool(roles & {Role.SUPPORT, Role.ANOMALY}),
        "character:1661": bool(roles & {Role.VANGUARD, Role.STUN}),
    }[owner]
    b = Builder(owner, data, config, eligible)
    if b.role == Role.VANGUARD:
        vanguard(b)
    else:
        if b.role == Role.ANOMALY:
            standard_records(b)
        if b.element == Element.WIND:
            winded = wind_state(b, wind_owners)
            if owner == "character:1631":
                severian(b, Element.WIND in elements)
            else:
                roxy(b, winded)
        elif owner == "character:1661":
            robin(b, stun_allies)
        else:
            {
                "character:1641": phoenix,
                "character:1651": kafka,
            }[
                owner
            ](b)
    return b.finish()
