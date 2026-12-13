"""Explicit base-element scope expansion for reviewed compilers."""

from core.types import (
    AnyFilter, DamageType, DamageTypeFilter, EffectFilter, Element, ElementFilter,
    MoveIdFilter, NotFilter,
)


# Attack hits and unqualified resistance ignore cover the same three
# families. Ordinary crit damage still has its own narrower scope.
ATTACK_HIT_TYPES = AnyFilter((
    DamageTypeFilter(DamageType.DIRECT),
    DamageTypeFilter(DamageType.PENETRATION),
    DamageTypeFilter(DamageType.SHARPENED),
))

GENERAL_RESISTANCE_IGNORE = ATTACK_HIT_TYPES

# A generated Destruction has no move ID. A cooldown-limited teammate
# follow-up has already triggered on the parent attack in this settlement.
EXCLUDE_DERIVED_SHARPENED = AnyFilter((
    NotFilter(DamageTypeFilter(DamageType.SHARPENED)),
    NotFilter(MoveIdFilter(None)),
))

_ELEMENT_SCOPE: dict[Element, tuple[Element, ...]] = {
    Element.PHYSICAL: (Element.PHYSICAL, Element.LINREN),
    Element.ICE: (Element.ICE, Element.LIESHUANG),
    Element.ETHER: (Element.ETHER, Element.XUANMO),
}


def element_scope_filter(element: Element) -> EffectFilter:
    """Return an explicit filter for a base element and its variants.

    The matcher intentionally keeps ``ElementFilter`` exact.  Compilers must
    expand a base-element rule before it reaches the matcher.
    """

    elements = _ELEMENT_SCOPE.get(element, (element,))
    if len(elements) == 1:
        return ElementFilter(elements[0])
    return AnyFilter(tuple(ElementFilter(item) for item in elements))
