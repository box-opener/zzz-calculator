export type Portrait = {
  character_id: string;
  display_name: string;
  image_path: string;
  image_object_position: string;
  rarity: string;
};

export default function PortraitChoice({ character, detail, slot, disabled, onPick, issue }: {
  character: Portrait; detail: string; slot: number; disabled: boolean; onPick: () => void; issue?: string;
}) {
  return <button type="button" className="portrait-choice" disabled={disabled}
    aria-pressed={slot >= 0} aria-label={character.display_name} title={issue || character.display_name} onClick={onPick}>
    <div className="portrait-art">
      <img src={character.image_path} alt="" loading="lazy" style={{objectPosition: character.image_object_position}} />
      <span className="portrait-rank">{character.rarity}</span>
      {slot >= 0 && <span className="portrait-index">✓ {slot+1} 号位</span>}
    </div>
    <strong>{character.display_name}</strong>
    <small>{issue || detail}</small>
  </button>;
}
