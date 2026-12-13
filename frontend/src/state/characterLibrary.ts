export type CharacterLibraryEntry = {
  character_id: string;
  display_name: string;
  specialty: string;
  element: string;
  faction?: string;
};

export type CharacterLibraryFilter = {
  query?: string;
  specialty?: string;
  element?: string;
  faction?: string;
};

/** Numeric IDs, rather than names or lexicographic string order. */
export function sortCharactersById<T extends { character_id: string }>(characters: readonly T[]): T[] {
  const numericId = (id: string) => Number(id.split(":").at(-1)) || 0;
  return [...characters].sort((a, b) => numericId(b.character_id) - numericId(a.character_id));
}

/** Return catalog entries matching the picker filters without mutating the catalog. */
export function filterCharacterCatalog<T extends CharacterLibraryEntry>(
  characters: readonly T[],
  filter: CharacterLibraryFilter,
): T[] {
  const query = filter.query?.trim().toLocaleLowerCase() ?? "";
  return sortCharactersById(characters.filter((character) => {
    const matchesQuery = !query
      || [character.display_name, character.character_id, character.specialty, character.element, character.faction ?? ""]
        .some((value) => value.toLocaleLowerCase().includes(query));
    return matchesQuery
      && (!filter.specialty || character.specialty === filter.specialty)
      && (!filter.element || character.element === filter.element)
      && (!filter.faction || character.faction === filter.faction);
  }));
}

/** A selected portrait is always available to deselect, even in a full team. */
export function isCharacterSelectable(
  characterId: string,
  teamCharacterIds: readonly string[],
): boolean {
  return teamCharacterIds.includes(characterId) || teamCharacterIds.length < 3;
}

/** Empty slots stay in place during editing. Only occupied slots go to the calculator. */
export function togglePortrait(slots: readonly string[], target: number | null, id: string) {
  const next = [...slots];
  const occupied = next.indexOf(id);
  if (occupied !== -1) {
    next[occupied] = "";
    return { slots: next, target: occupied };
  }
  if (target === null || next[target] || !id) return { slots:next, target };
  next[target] = id;
  const empty = [(target+1)%3,(target+2)%3].find(i=>!next[i]);
  return { slots: next, target: empty ?? null };
}
