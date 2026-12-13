from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import runpy

import pytest

from core.data.endgame.loader import CN_TIME, ROOT, seasons, season_detail
from core.application.endgame.reviewed import REVIEWED
from core.presentation.calculation_service import calculate_payload, _compile_definitions
from core.presentation.endgame import editor_payload, resolve_selection
from core.presentation.substat_analysis import calculate_with_substat_gains


def payload():
    raw = runpy.run_path(str(Path(__file__).with_name('test_web_api.py')))['_valid_calculation_payload']()
    raw['character_builds'] = {'character:1431': {'level': 60, 'build_mode': 'equipment-build'}}
    raw['enabled_rule_item_ids'] = []
    return raw


def selection(mode='shiyu', sid='62058', stage_index=-1, room_index=1):
    detail = season_detail(mode, sid)
    stage = detail['stages'][stage_index]
    room = stage['rooms'][room_index]
    return {'mode': mode, 'season_id': sid, 'stage_id': stage['stage_id'], 'room_id': room['room_id'], 'target_id': room['targets'][0]['target_id']}


def test_current_season_uses_china_time_and_formal_catalog():
    now = datetime(2026, 10, 13, 12, tzinfo=CN_TIME)
    assert next(r for r in seasons('boss', now)['seasons'] if r['status']=='current')['season_id']=='690471'
    assert next(r for r in seasons('shiyu', now)['seasons'] if r['status']=='current')['season_id']=='62058'
    assert seasons('shiyu', now)['source_version']=='3.4'
    with pytest.raises(ValueError): seasons('simulation')


def test_every_snapshot_hash_and_historical_room_can_be_read_offline():
    total = 0
    for mode in ('boss', 'shiyu'):
        for row in seasons(mode)['seasons']:
            detail = season_detail(mode, row['season_id'])
            assert len(detail['snapshot_sha256'])==64
            assert detail['stages']
            for stage in detail['stages']:
                for room in stage['rooms']:
                    assert room['targets']
                    assert all(1 <= t['level'] <= 80 for t in room['targets'])
            total += 1
    assert total==121


def test_third_room_is_retained_and_buffs_do_not_leak_between_rooms():
    rooms = season_detail('shiyu','62058')['stages'][-1]['rooms']
    assert len(rooms)==3
    ids=[{b['buff_id'] for b in room['buffs']} for room in rooms]
    assert '62001581' in ids[0] and '62001582' not in ids[0]
    assert '62001582' in ids[1] and '62001583' not in ids[1]


def test_reviewed_evidence_has_explicit_mapping_for_every_saved_buff():
    evidence=json.loads(Path('core/application/endgame/reviewed-evidence.json').read_text(encoding='utf-8'))
    assert len(evidence)==297
    assert set(evidence) <= set(REVIEWED)
    assert all(isinstance(v,tuple) for v in REVIEWED.values())


def test_no_enabled_field_rule_is_identical_to_same_ordinary_target():
    raw=payload();sel=selection();scene=resolve_selection(sel,_compile_definitions(raw))
    sel['disabled_rules']=[str(r.rule_id) for r in scene['compiled'].rules]
    ordinary={**raw,'enemy':scene['enemy']}
    endgame={**raw,'endgame_selection':sel}
    assert calculate_payload(ordinary)['totals']==calculate_payload(endgame)['totals']


@pytest.mark.parametrize('mode', ['boss', 'shiyu'])
def test_all_sourced_endgame_targets_convert_total_stun_multiplier_to_bonus(mode):
    from core.presentation.enemy_catalog import enemy_defaults
    definitions = _compile_definitions(payload())
    checked = 0
    for season in seasons(mode)['seasons']:
        detail = season_detail(mode, season['season_id'])
        for stage in detail['stages']:
            for room in stage['rooms']:
                for target in room['targets']:
                    try:
                        source = enemy_defaults(target['enemy_id'], target['variant_id'], target['level'])
                    except ValueError:
                        continue
                    sel = {'mode': mode, 'season_id': detail['season_id'],
                           'stage_id': stage['stage_id'], 'room_id': room['room_id'],
                           'target_id': target['target_id']}
                    scene = resolve_selection(sel, definitions)
                    assert scene['enemy']['stun_vulnerability_bonus'] == pytest.approx(source['stun_multiplier'] - 1)
                    checked += 1
    assert checked > 0


@pytest.mark.parametrize('stunned, multiplier', [(False, 1), (True, 1.5)])
def test_boss_default_150_percent_stun_multiplier_is_not_250_percent(stunned, multiplier):
    raw = payload()
    sel = selection('boss', '690471', 0, 0)
    plain = calculate_payload({**raw, 'endgame_selection': sel})
    sel['enemy_overrides'] = {'is_stunned': stunned}
    result = calculate_payload({**raw, 'endgame_selection': sel})
    values = {item['node']: item['value'] for item in
              result['events'][0]['modes']['expected']['calculation_breakdown']}
    assert values['vulnerability.enemy-stun'] == .5
    assert values['vulnerability.effective-stun'] == (.5 if stunned else 0)
    assert values['vulnerability.broad-region'] == multiplier
    assert result['totals']['expected']['value'] == pytest.approx(plain['totals']['expected']['value'] * multiplier)


@pytest.mark.parametrize('bonus', [0, .5, 1.5])
def test_explicit_stun_bonus_override_is_already_additive_and_not_converted_again(bonus):
    sel = {**selection('boss', '690471', 0, 0),
           'enemy_overrides': {'stun_vulnerability_bonus': bonus}}
    scene = resolve_selection(sel, _compile_definitions(payload()))
    assert scene['enemy']['stun_vulnerability_bonus'] == bonus
    assert scene['defaults']['stun_vulnerability_bonus'] == .5


def test_triggered_defense_reduction_uses_formal_defense_region():
    raw=payload();sel=selection();scene=resolve_selection(sel,_compile_definitions(raw))
    sel['states']={'buff:62001582:异常后的减防仍有效':1}
    buffed=calculate_payload({**raw,'endgame_selection':sel})
    enemy=deepcopy(scene['enemy']);enemy['initial_defense']*=.9
    ordinary=calculate_payload({**raw,'enemy':enemy})
    assert buffed['totals']['expected']['value']==pytest.approx(ordinary['totals']['expected']['value'])
    def sources(value):
        if isinstance(value,dict):
            yield value.get('source_type')
            for item in value.values(): yield from sources(item)
        elif isinstance(value,list):
            for item in value: yield from sources(item)
    assert 'environment' in set(sources(buffed['events']))


def test_attack_role_buff_and_personal_ultimate_do_not_default_to_triggered():
    raw=payload();sel=selection('boss','690471',0,0)
    baseline=calculate_payload({**raw,'endgame_selection':sel})
    sel['buff_ids']=['69014702']
    boosted=calculate_payload({**raw,'endgame_selection':sel})
    assert boosted['totals']['expected']['value']==pytest.approx(baseline['totals']['expected']['value']*1.2)
    controls=editor_payload(sel,_compile_definitions(raw))['controls']
    key=next(c['key'] for c in controls if '终结技' in c['key'])
    assert key.endswith(':character:1431')
    sel['states']={key:1}
    active=calculate_payload({**raw,'endgame_selection':sel})
    assert active['totals']['non-crit']['value']==boosted['totals']['non-crit']['value']
    assert active['totals']['full-crit']['value'] > boosted['totals']['full-crit']['value']


def test_boss_hp_tier_changes_hp_without_changing_combat_level_or_damage():
    raw=payload();sel=selection('boss','690471',0,0)
    low=calculate_payload({**raw,'endgame_selection':{**sel,'hp_tier':1}})
    high=calculate_payload({**raw,'endgame_selection':{**sel,'hp_tier':24}})
    assert low['totals']==high['totals']
    assert low['scenario_provenance']['maximum_hp'] < high['scenario_provenance']['maximum_hp']
    assert resolve_selection({**sel,'hp_tier':24},_compile_definitions(raw))['enemy']['level']==70


def test_substat_gains_use_same_field_scene_once_and_leave_payload_unchanged():
    raw=payload();raw['endgame_selection']={**selection('boss','690471',0,0),'buff_ids':['69014702']}
    raw['substat_analysis']=['character:1431'];before=deepcopy(raw)
    out=calculate_with_substat_gains(raw)
    rows={r['stat']:r for r in out['substat_gains'][0]['rows']}
    # Build rolls use white attack; in-combat percentages multiply initial attack (spec 8.4).
    assert rows['attack-percent']['modes']['expected']['gain_ratio']==pytest.approx(28 / 938)
    assert rows['attack-percent']['modes']['expected']['before']==calculate_payload(raw)['totals']['expected']['value']
    assert rows['crit-rate']['modes']['expected']['complete']
    assert out['scenario_provenance']['season_id']=='690471'
    assert raw==before


def test_sharp_bonus_is_implemented_and_does_not_block_other_damage():
    raw=payload();sel={**selection('shiyu','62058',-1,0)}
    out=calculate_payload({**raw,'endgame_selection':sel})
    assert out['totals']['expected']['complete']
    assert any(c['status']=='implemented' and c['message']=='锐化增伤'
               for c in out['scenario_provenance']['clauses'])


def test_unknown_crit_clause_is_local_to_active_boss_phase():
    raw=payload();sel=selection('boss','69041',1,0)
    out=calculate_payload({**raw,'endgame_selection':sel})
    assert out['totals']['expected']['complete']
    sel['states']={'buff:69014103:劣势已施加':1}
    active=calculate_payload({**raw,'endgame_selection':sel})
    assert not active['totals']['expected']['complete']
    assert any('上限' in d['message'] for d in active['diagnostics'])


def test_fuhuo_reduces_crit_damage_and_clamps_at_zero():
    raw=payload();sel=selection('boss','690471',1,0)
    base=calculate_payload({**raw,'endgame_selection':sel})
    base_nodes={item['node']:item['value'] for item in base['events'][0]['modes']['full-crit']['calculation_breakdown']}
    assert base['totals']['expected']['complete']

    one=calculate_payload({**raw,'endgame_selection':{**sel,'states':{'buff:69013601:赴火层数':1}}})
    one_nodes={item['node']:item['value'] for item in one['events'][0]['modes']['full-crit']['calculation_breakdown']}
    assert one['totals']['expected']['complete']
    assert one_nodes['character.current.crit-damage']==pytest.approx(base_nodes['character.current.crit-damage'] - .25)
    assert one['totals']['non-crit']['value']==pytest.approx(base['totals']['non-crit']['value'])
    assert one['totals']['full-crit']['value'] < base['totals']['full-crit']['value']

    five=calculate_payload({**raw,'endgame_selection':{**sel,'states':{'buff:69013601:赴火层数':5}}})
    five_nodes={item['node']:item['value'] for item in five['events'][0]['modes']['full-crit']['calculation_breakdown']}
    assert five['totals']['expected']['complete']
    assert five_nodes['character.current.crit-damage']==0.0
    assert five_nodes['damage.standard-crit-region']==1.0
    assert five['totals']['full-crit']['value']==pytest.approx(five['totals']['non-crit']['value'])


@pytest.mark.parametrize('change',[
    {'stage_id':'foreign'}, {'room_id':'foreign'}, {'target_id':'foreign'}, {'buff_ids':['69014701']},
    {'hp_tier':False}, {'states':{'foreign':1}}, {'disabled_rules':['foreign']},
    {'states':{'buff:62001582:异常后的减防仍有效':2}},
    {'enemy_overrides':{'enemy_id':'enemy:40009'}}, {'enemy_overrides':{'initial_defense':float('nan')}},
])
def test_foreign_selection_and_invalid_state_are_rejected(change):
    with pytest.raises(ValueError): resolve_selection({**selection(),**change},_compile_definitions(payload()))


def test_manual_field_overrides_are_explicit_and_restore_to_sourced_defaults():
    definitions=_compile_definitions(payload());sel=selection()
    original=resolve_selection(sel,definitions)
    changed=resolve_selection({**sel,'enemy_overrides':{'initial_defense':100,'damage_resistance':{'luminance':0}}},definitions)
    assert changed['enemy']['initial_defense']==100
    assert changed['defaults']['initial_defense']==original['enemy']['initial_defense']
    assert changed['provenance']['field_sources']['initial_defense']=='user-explicit-override'
    assert 'damage_resistance.luminance' not in changed['provenance']['missing_fields']


@pytest.mark.parametrize('move,suffix', [('electric-anomaly','anom'),('electric-disorder','disorder')])
def test_triggered_anomaly_and_disorder_buffs_use_their_own_regions(move,suffix):
    raw=payload();cid='character:1251'
    raw.update(primary_character_id=cid,team_character_ids=[cid],compile_configs={cid:{'core_level':7,'cinema_level':0}},
        character_builds={cid:{'level':60,'build_mode':'equipment-build'}},move_entry_id=f'move-entry:{cid}:{move}')
    sel={**selection('boss','690471',0,0),'buff_ids':['69014701']}
    baseline=calculate_payload({**raw,'endgame_selection':sel})
    sel['states']={'buff:69014701:异放或紊乱后的增益仍有效':1}
    active=calculate_payload({**raw,'endgame_selection':sel})
    assert baseline['totals']['expected']['complete']
    assert active['totals']['expected']['complete']
    assert active['totals']['expected']['value']==pytest.approx(baseline['totals']['expected']['value']*1.25)


@pytest.mark.parametrize('move', ['electric-anomaly', 'electric-disorder', 'luminance', 'direct'])
@pytest.mark.parametrize('stacks', [1, 6])
@pytest.mark.parametrize('stunned', [False, True])
def test_mingkeming_stacks_increase_anomaly_bonus_without_changing_vulnerability(move, stacks, stunned):
    raw = payload()
    if move != 'direct':
        cid = 'character:1581' if move == 'luminance' else 'character:1251'
        raw.update(
            primary_character_id=cid, team_character_ids=[cid],
            compile_configs={cid: {'core_level': 7, 'cinema_level': 1 if move == 'luminance' else 0}},
            character_builds={cid: {'level': 60, 'build_mode': 'equipment-build'}},
            move_entry_id=f'move-entry:{cid}:{move}',
        )
        if move == 'luminance':
            raw['move_entry_id'] = f'move-entry:{cid}:flare:basic-vertical-rainbow'
            raw['luminance_source_slots'] = [{
                'slot_id': 'special-entry', 'kind': 'special-entry', 'source_character_id': cid,
            }]
    sel = {**selection('boss', '69016', 1, 0), 'enemy_overrides': {
        'is_stunned': stunned, 'damage_resistance': {'luminance': 0},
    }}
    baseline = calculate_payload({**raw, 'endgame_selection': sel})
    sel['states'] = {'buff:69011602:异常增伤层数': stacks}
    active = calculate_payload({**raw, 'endgame_selection': sel})
    assert active['scenario_provenance']['target_name'] == '秽息妖鬼·名可名'
    assert baseline['totals']['expected']['complete']
    assert active['totals']['expected']['complete']

    def nodes(result):
        return {item['node']: item['value'] for item in
                result['events'][0]['modes']['expected']['calculation_breakdown']}

    before, after = nodes(baseline), nodes(active)
    assert after['vulnerability.enemy-normal'] == before['vulnerability.enemy-normal']
    assert after['vulnerability.broad-region'] == before['vulnerability.broad-region']
    if move in {'direct', 'electric-disorder'}:
        # Disorder uses its own bonus region and does not inherit anomaly damage bonuses.
        assert active['totals'] == baseline['totals']
    else:
        assert active['totals']['expected']['value'] == pytest.approx(
            baseline['totals']['expected']['value'] * (1 + .08 * stacks))
        if move == 'electric-anomaly':
            assert after['anomaly.attribute.damage-bonus-region'] == pytest.approx(1 + .08 * stacks)
        else:
            assert after['anomaly.luminance.anomaly-damage-bonus-region'] == pytest.approx(1 + .08 * stacks)


def test_role_specific_buff_has_no_effect_on_support_character():
    raw=payload();cid='character:1411'
    raw.update(primary_character_id=cid,team_character_ids=[cid],compile_configs={cid:{'core_level':7,'cinema_level':0}},
        character_builds={cid:{'level':60,'build_mode':'equipment-build'}},move_entry_id='move-entry:yuzuha:1411:dodge-dash')
    sel=selection('boss','690471',0,0)
    plain=calculate_payload({**raw,'endgame_selection':sel})
    buffed=calculate_payload({**raw,'endgame_selection':{**sel,'buff_ids':['69014702']}})
    assert plain['totals']['expected']['complete']
    assert plain['totals']==buffed['totals']


def test_personal_buff_stays_on_its_recipient_after_switching_operator():
    raw=payload();support='character:1411'
    raw['team_character_ids'].append(support)
    raw['supporting_character_ids']=[support]
    raw['compile_configs'][support]={'core_level':7,'cinema_level':0}
    raw['character_builds'][support]={'level':60,'build_mode':'equipment-build'}
    sel={**selection('boss','690471',0,0),'buff_ids':['69014702']}
    plain=calculate_payload({**raw,'endgame_selection':sel})
    sel['states']={'buff:69014702:该角色终结技后的增益仍有效:character:1431':1}
    boosted=calculate_payload({**raw,'endgame_selection':sel})
    assert boosted['totals']['full-crit']['value'] > plain['totals']['full-crit']['value']
    raw.update(primary_character_id=support,team_character_ids=[support,'character:1431'],supporting_character_ids=['character:1431'],move_entry_id='move-entry:yuzuha:1411:dodge-dash')
    support_plain=calculate_payload({**raw,'endgame_selection':{**sel,'states':{}}})
    support_active=calculate_payload({**raw,'endgame_selection':sel})
    assert support_plain['totals']['expected']['complete']
    assert support_plain['totals']==support_active['totals']


def test_calculate_rejects_bypassing_named_field_selection():
    raw=payload();raw['endgame_selection']=selection()
    compiled=resolve_selection(raw['endgame_selection'],_compile_definitions(raw))['compiled']
    raw['enabled_rule_item_ids']=[str(compiled.rules[0].rule_id)]
    with pytest.raises(ValueError,match='任意场地'):calculate_payload(raw)
    raw['enabled_rule_item_ids']=[]
    raw['condition_values']={str(compiled.conditions[0].condition_id):True}
    with pytest.raises(ValueError,match='场地状态'):calculate_payload(raw)


def test_endgame_api_is_offline_and_invalid_selection_is_a_client_error():
    from fastapi.testclient import TestClient
    from web.api import app
    client=TestClient(app)
    assert client.get('/api/v1/endgame/seasons?mode=boss').status_code==200
    assert client.get('/api/v1/endgame/seasons/shiyu/62058').json()['stages'][-1]['rooms'][2]['name']=='房间三'
    assert client.get('/api/v1/endgame/seasons/boss/foreign').status_code==400
    raw=payload();raw['endgame_selection']=selection()
    assert client.post('/api/v1/endgame/editor',json=raw).status_code==200
    raw['endgame_selection']['target_id']='foreign'
    assert client.post('/api/v1/endgame/editor',json=raw).status_code==400


def _nodes(result, mode='expected'):
    return {item['node']: item['value'] for item in result['events'][0]['modes'][mode]['calculation_breakdown']}


def _single_character_payload(cid: str, move_entry_id: str):
    raw = payload()
    raw.update(
        primary_character_id=cid,
        team_character_ids=[cid],
        supporting_character_ids=[],
        compile_configs={cid: {'core_level': 7, 'cinema_level': 0}},
        character_builds={cid: {'level': 60, 'build_mode': 'equipment-build'}},
        move_entry_id=move_entry_id,
    )
    return raw


def test_62001591_event_pen_rate_and_stunned_ignore_res_exclude_ex_special():
    sel = {**selection('shiyu', '62059', 0, 0), 'enemy_overrides': {'is_stunned': True}}
    for move_id, expected_pen, expected_res in [
        ('move-entry:character:1251:basic-drunken-cloud', .1, .15),
        ('move-entry:character:1251:special-day-brocade-hall', .1, .15),
        ('move-entry:character:1251:ex-special-moon-over-sea-begonia', 0.0, 0.0),
    ]:
        raw = _single_character_payload('character:1251', move_id)
        out = calculate_payload({**raw, 'endgame_selection': sel})
        assert out['totals']['expected']['complete']
        vals = _nodes(out)
        assert vals['defense.damage-penetration-rate'] == pytest.approx(expected_pen)
        assert vals['resistance.damage-ignore'] == pytest.approx(expected_res)


def test_event_level_crit_damage_does_not_block_anomaly_or_touch_sharpened():
    sel_shiyu = {**selection('shiyu', '62035', 0, 0), 'enemy_overrides': {'is_stunned': True}}
    sel_boss = {
        **selection('boss', '690491', 0, 0),
        'states': {'buff:69014904:完美反制全队增益有效': 1},
        'enemy_overrides': {'is_stunned': True},
    }
    for move_id in ('move-entry:character:1251:electric-anomaly', 'move-entry:character:1251:electric-disorder'):
        raw = _single_character_payload('character:1251', move_id)
        for sel in (sel_shiyu, sel_boss):
            out = calculate_payload({**raw, 'endgame_selection': sel})
            assert out['totals']['expected']['complete']
            assert not any(d['blocking'] for d in out['diagnostics'])

    # Sharpened moves must not receive in-combat standard crit-damage buffs.
    sharp_raw = _single_character_payload('character:1601', 'move-entry:character:1601:1601101')
    sharp_base = calculate_payload({**sharp_raw, 'endgame_selection': {**sel_shiyu, 'enemy_overrides': {'is_stunned': False}}})
    sharp_stun = calculate_payload({**sharp_raw, 'endgame_selection': sel_shiyu})
    assert sharp_stun['totals']['expected']['complete']
    assert _nodes(sharp_stun)['sharpened.crit-damage'] == pytest.approx(_nodes(sharp_base)['sharpened.crit-damage'])

    # Direct hits still receive event-level hit-cd from 69014904.
    direct_base = calculate_payload({**payload(), 'endgame_selection': {**sel_boss, 'states': {}}})
    direct_buff = calculate_payload({**payload(), 'endgame_selection': sel_boss})
    assert _nodes(direct_buff, 'full-crit')['character.current.crit-damage'] == pytest.approx(
        _nodes(direct_base, 'full-crit')['character.current.crit-damage'] + .75
    )


def test_received_damage_modifiers_use_damage_reduction_region_multiplicative_with_stun():
    # 69014711: +40% received-anom, +75% received-sharp while stunned (1.5x stun).
    sel_471 = {
        **selection('boss', '690471', 0, 0),
        'states': {'buff:69014711:Boss 当前处于紊相': 1},
        'enemy_overrides': {'is_stunned': True},
    }
    anom = calculate_payload({**_single_character_payload('character:1251', 'move-entry:character:1251:electric-anomaly'), 'endgame_selection': sel_471})
    disorder = calculate_payload({**_single_character_payload('character:1251', 'move-entry:character:1251:electric-disorder'), 'endgame_selection': sel_471})
    sharp = calculate_payload({**_single_character_payload('character:1601', 'move-entry:character:1601:1601101'), 'endgame_selection': sel_471})
    assert _nodes(anom)['vulnerability.enemy-damage-reduction'] == pytest.approx(-.4)
    assert _nodes(anom)['vulnerability.broad-region'] == pytest.approx(1.5 * 1.4)
    assert _nodes(disorder)['vulnerability.enemy-damage-reduction'] == pytest.approx(0.0)
    assert _nodes(disorder)['vulnerability.broad-region'] == pytest.approx(1.5)
    assert _nodes(sharp)['vulnerability.enemy-damage-reduction'] == pytest.approx(-.75)
    assert _nodes(sharp)['vulnerability.broad-region'] == pytest.approx(1.5 * 1.75)

    # 69010402: received-anom (+0.5) and received (-0.15) add internally inside reduction region.
    sel_402 = {
        **selection('boss', '690421', 2, 0),
        'states': {'buff:69010402:以太强化有效': 1},
        'enemy_overrides': {'is_stunned': True},
    }
    mixed = calculate_payload({**_single_character_payload('character:1251', 'move-entry:character:1251:electric-anomaly'), 'endgame_selection': sel_402})
    assert _nodes(mixed)['vulnerability.enemy-damage-reduction'] == pytest.approx(-.35)
    assert _nodes(mixed)['vulnerability.broad-region'] == pytest.approx(1.5 * 1.35)

    # 62001021: pre-stun -20% damage dealt sits in reduction region (0.8), not normal bonus.
    sel_021 = {**selection('shiyu', '62002', 0, 0), 'enemy_overrides': {'is_stunned': False}}
    pre_stun = calculate_payload({**payload(), 'endgame_selection': sel_021})
    assert _nodes(pre_stun)['vulnerability.enemy-damage-reduction'] == pytest.approx(.2)
    assert _nodes(pre_stun)['vulnerability.broad-region'] == pytest.approx(.8)
    assert _nodes(pre_stun)['damage.normal-bonus'] == pytest.approx(0.0)


def test_sharp_crit_damage_buffs_add_to_both_rolls():
    raw = _single_character_payload('character:1601', 'move-entry:character:1601:1601101')
    # 69014506 (3.4): +20% sharp-cd per stack of 识破, max 4 (+80%).
    sel = selection('boss', '690501', 2, 0)
    base = calculate_payload({**raw, 'endgame_selection': sel})
    stacked = calculate_payload({**raw, 'endgame_selection': {**sel, 'states': {'buff:69014506:识破层数': 4}}})
    assert stacked['totals']['expected']['complete']
    base_cd = _nodes(base)['sharpened.crit-damage']
    stacked_cd = _nodes(stacked)['sharpened.crit-damage']
    assert stacked_cd == pytest.approx(base_cd + .8)
    assert _nodes(stacked, 'full-crit')['sharpened.crit-region'] == pytest.approx((1 + stacked_cd) ** 2)

    # 69015006 (3.4): 紊相 gives +25% sharp-cd and +65% received-sharp on Sharpened.
    sel_5006 = {**selection('boss', '690501', 0, 0), 'states': {'buff:69015006:首领处于紊相': 1}}
    res_5006 = calculate_payload({**raw, 'endgame_selection': sel_5006})
    assert res_5006['totals']['expected']['complete']
    assert _nodes(res_5006)['sharpened.crit-damage'] == pytest.approx(base_cd + .25)
    assert _nodes(res_5006)['vulnerability.enemy-damage-reduction'] == pytest.approx(-.65)


def test_nutao_state_values_visible_in_rule_preview_and_apply_tiers():
    raw = _single_character_payload('character:1051', 'move-entry:character:1051:basic-shattered-strike-1')
    sel = {**selection('boss', '69024', 0, 0), 'buff_ids': ['69012402']}
    state_key = 'buff:69012402:生命阈值档位（0≥80%，1低于80%，2低于50%）:character:1051'
    preview = calculate_payload({**raw, 'endgame_selection': sel}, preview_rules=True)
    assert any('69012402' in rid and 'clause:0' in rid for rid in preview['rules'])
    assert state_key in preview['controls']

    for tier, expected_res_ignore in [(0, 0.0), (1, .1), (2, .25)]:
        t_sel = {**sel, 'states': {state_key: tier}}
        out = calculate_payload({**raw, 'endgame_selection': t_sel})
        assert out['totals']['expected']['complete']
        assert _nodes(out)['resistance.damage-ignore'] == pytest.approx(expected_res_ignore)


def test_ether_veil_endgame_buffs_are_team_wide():
    raw = payload()
    support = 'character:1411'
    raw['team_character_ids'].append(support)
    raw['supporting_character_ids'] = [support]
    raw['compile_configs'][support] = {'core_level': 7, 'cinema_level': 0}
    raw['character_builds'][support] = {'level': 60, 'build_mode': 'equipment-build'}
    sel = selection('shiyu', '62044', 4, 2)
    controls = editor_payload(sel, _compile_definitions(raw))['controls']
    veil_keys = [c['key'] for c in controls if '以太帷幕' in c['key']]
    assert veil_keys == ['buff:62001341:处于以太帷幕']

    sel_on = {**sel, 'states': {'buff:62001341:处于以太帷幕': 1}}
    for primary, other, move in [
        ('character:1431', support, raw['move_entry_id']),
        (support, 'character:1431', 'move-entry:yuzuha:1411:dodge-dash'),
    ]:
        sub = {
            **raw,
            'primary_character_id': primary,
            'team_character_ids': [primary, other],
            'supporting_character_ids': [other],
            'move_entry_id': move,
        }
        off = calculate_payload({**sub, 'endgame_selection': sel})
        on = calculate_payload({**sub, 'endgame_selection': sel_on})
        assert _nodes(on, 'full-crit')['character.current.crit-damage'] == pytest.approx(
            _nodes(off, 'full-crit')['character.current.crit-damage'] + .4
        )


def test_assist_and_assist_follow_up_endgame_buffs():
    # 61001101: +150% damage for [支援突击] only.
    sel_fu = selection('shiyu', '61001', 6, 0)
    for move_id, expected_bonus in [
        ('move-entry:ye:1431:assist-zhige', 1.5),
        ('move-entry:ye:1431:assist-yuanshou', 0.0),
        ('move-entry:ye:1431:assist-zhaoying', 0.0),
    ]:
        out = calculate_payload({**payload(), 'move_entry_id': move_id, 'endgame_selection': sel_fu})
        assert out['totals']['expected']['complete']
        assert _nodes(out)['damage.normal-bonus'] == pytest.approx(expected_bonus)

    # 62001091: +20% damage for all [支援攻击] (登场技/快速支援/支援突击), not Basic.
    sel_assist = selection('shiyu', '62009', 0, 0)
    for move_id, expected_bonus in [
        ('move-entry:ye:1431:assist-zhaoying', .2),
        ('move-entry:ye:1431:assist-yuanshou', .2),
        ('move-entry:ye:1431:assist-zhige', .2),
        ('move-entry:ye:1431:basic-fast-1', 0.0),
    ]:
        out = calculate_payload({**payload(), 'move_entry_id': move_id, 'endgame_selection': sel_assist})
        assert out['totals']['expected']['complete']
        assert _nodes(out)['damage.normal-bonus'] == pytest.approx(expected_bonus)


def test_erosion_mark_69014405_stacks_both_received_and_received_anom():
    sel = {**selection('boss', '690451', 2, 0), 'states': {'buff:69014405:凋蚀印记总层数': 6}}
    anom = calculate_payload({**_single_character_payload('character:1251', 'move-entry:character:1251:electric-anomaly'), 'endgame_selection': sel})
    direct = calculate_payload({**payload(), 'endgame_selection': sel})
    assert anom['totals']['expected']['complete']
    assert direct['totals']['expected']['complete']
    assert _nodes(anom)['vulnerability.enemy-damage-reduction'] == pytest.approx(-0.96)
    assert _nodes(direct)['vulnerability.enemy-damage-reduction'] == pytest.approx(-0.48)
