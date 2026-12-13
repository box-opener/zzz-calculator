type Selection = { id: string; level: number; refinement: number };

export function withSignatureDefaults(
  team: readonly string[],
  initialized: ReadonlySet<string>,
  selections: Record<string, Selection>,
  characters: readonly { character_id: string; rarity: string }[],
  engines: readonly { wengine_id: string; signature_character_id: string | null }[],
): Record<string, Selection> {
  const next = { ...selections };
  for (const id of team) {
    // An initialized character without a selection was explicitly unequipped.
    if (initialized.has(id) || next[id]) continue;
    const character = characters.find(item => item.character_id === id);
    const signature = engines.find(item => item.signature_character_id === id);
    if (character && signature) {
      next[id] = { id: signature.wengine_id, level: 60, refinement: character.rarity === "A" ? 5 : 1 };
    }
  }
  return next;
}
