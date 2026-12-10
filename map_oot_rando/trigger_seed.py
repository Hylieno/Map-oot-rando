"""Prepare a seed with independent trigger flags for a supported OotrR seed."""
from collections import defaultdict
from contextlib import contextmanager
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import re
import shutil

from .seed_artifact import read_artifact


SEED_BACKUP = 'map-oot-rando-backup'
PREPARATION_REVISION = 5
# Native drop enum that selects Obj_Heart without an explicit actor reference.
HEART_DROP_TYPE = 1872319531
DODONGO_HEART_TABLE_POTS = {
    'DodongoCavern#pots#10493525405478862270',
    'DodongoCavern#pots#2045413023280716382',
}


class NoCompatibleTriggers(ValueError):
    """The seed can still be imported with its native tracking indicators."""


def _is_prepared(tracking):
    revision = tracking.get('preparation_revision')
    return bool(tracking.get('trigger_flags')) or (type(revision) is int and revision > 0)


def _can_upgrade_preparation(source, tracking):
    revision = tracking.get('preparation_revision') or 0
    return (type(revision) is int and revision < PREPARATION_REVISION
            and (source / SEED_BACKUP / 'changes.json').is_file())


def preparation_status(checks_path):
    """Inspect the seed metadata without scanning the game resources."""
    checks_path = Path(checks_path)
    if checks_path.name != 'checks.json':
        return 'unprepared'
    source = checks_path.parent
    backup = source / SEED_BACKUP
    if any((backup / name).exists() for name in ('pending.json', 'upgrade')):
        return 'interrupted'
    try:
        catalogue = json.loads(checks_path.read_bytes())
        manifest = json.loads((source / 'manifest.json').read_bytes())
        raw = (source / 'tracking.json').read_bytes()
        tracking = json.loads(raw)
        if (not manifest.get('seed_id') or catalogue['seed_id'] != manifest['seed_id']
                or tracking['seed_id'] != manifest['seed_id']
                or manifest['tracking']['sha256'] != sha256(raw).hexdigest()
                or not _is_prepared(tracking)):
            return 'unprepared'
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return 'unprepared'
    return 'upgradable' if _can_upgrade_preparation(source, tracking) else 'prepared'



def trigger_flag_name(ident):
    digest = sha256(ident.encode('utf-8')).hexdigest()[:20]
    return f'RandoMap.Trigger.{digest}'


def event_collection_hooks(metadata):
    """Identify event handoffs whose marker belongs to this seed and check."""
    from oot_rando.patching.soul_adapter import murmur3

    by_collection = {row['collection']['hash']: ident for ident, row in metadata['checks'].items()
                     if (row.get('collection') or {}).get('type') == 'bool'}
    for resource, markers in metadata.get('event_markers', {}).items():
        for marker in markers:
            flag = marker['flag']
            ident = by_collection.get(str(murmur3(flag)))
            if ident and flag.endswith('.' + ident):
                yield resource, marker, ident


def add_event_triggers(raw, hooks):
    """Record each verified reward when its handoff and wrappers return."""
    from evfl.event import ActionEvent, SubFlowEvent
    from evfl.util import make_index
    from oot_rando.patching.progressive import ACTION_GUIDE, AFTER_PREFIX, CONVERTER_ENTRY
    from oot_rando.patching.song_adapter import DISPLAY_ENTRY, GET_FLOW, display_event_name
    from oot_rando.patching.story_fixes import _Chart

    editor = _Chart(raw)
    events = editor.events
    added = set()

    for hook, flag in hooks:
        event_name = hook['event']
        reward = events.get(event_name)
        original = events.get(hook['marker'])
        name = 'RandoMapTrigger_' + event_name
        if (not reward or not original or name in events or not isinstance(original.data, ActionEvent)
                or str(original.data.actor.v.identifier) != 'GameDataActor'
                or original.data.actor_action.v.v != 'EventTriggerSetGameDataBool'
                or original.data.params is None
                or original.data.params.data != {'GameDataName': hook['flag'], 'Index': -1, 'Value': True}):
            continue
        # OotrR can insert these subflows after adding the collection marker.
        wrappers = {
            display_event_name(event_name): (GET_FLOW, DISPLAY_ENTRY),
            AFTER_PREFIX + event_name: (ACTION_GUIDE, CONVERTER_ENTRY),
        }
        previous = reward
        following = getattr(getattr(reward.data, 'nxt', None), 'v', None)
        while following is not None and isinstance(following.data, SubFlowEvent):
            if wrappers.pop(following.name, None) != (following.data.res_flowchart_name,
                                                      following.data.entry_point_name):
                break
            previous = following
            following = following.data.nxt.v
        if following is not original:
            continue
        setter = editor.set_bool(name, flag, True, original)
        previous.data.nxt = make_index(setter)
        added.add(flag)
    if not added:
        return raw, set()
    result, _ = editor.write()
    return result, added


def commerce_diagnostic(nup_path, seed_folder):
    """Describe the purchase graphs from the local game, without exporting game files."""
    from evfl.common import Argument
    from evfl.event import ActionEvent, SubFlowEvent, SwitchEvent
    from oot_rando.formats.evfl_tools import event_params_of, next_events, parse_flow
    from oot_rando.formats.inspect_nup import Nup
    from oot_rando.formats.inspect_resources import decompress, dictionaries
    from oot_rando.patching.qol_patches import SCRUB_FLOW
    from oot_rando.patching.shop_bottles import DISPLAY_SHOP_FLOW

    result = {}
    nup = Nup(nup_path)
    with nup.stream:
        compression = dictionaries(nup)
        for resource in (DISPLAY_SHOP_FLOW, SCRUB_FLOW):
            mod_file = seed_folder / 'romfs' / resource
            binary = mod_file.read_bytes() if mod_file.is_file() else nup.read(nup.latest('romfs/' + resource))
            chart = parse_flow(decompress(binary, compression)).flowchart
            rows = {}
            for event in chart.events:
                data = event.data
                row = {'type': type(data).__name__, 'next': [step.name for step in next_events(event) if step]}
                if isinstance(data, (ActionEvent, SwitchEvent, SubFlowEvent)):
                    params = event_params_of(event)
                    row['parameters'] = sorted(params)
                    row['arguments'] = {name: str(value) for name, value in params.items()
                                        if isinstance(value, Argument)}
                if isinstance(data, (ActionEvent, SwitchEvent)):
                    row['actor'] = str(data.actor.v.identifier)
                if isinstance(data, ActionEvent):
                    row['action'] = data.actor_action.v.v
                if isinstance(data, SwitchEvent):
                    row['query'] = data.actor_query.v.v
                    row['cases'] = {str(index): link.v.name for index, link in data.cases.items() if link.v}
                if isinstance(data, SubFlowEvent):
                    row.update(flow=data.res_flowchart_name, entry=data.entry_point_name)
                rows[event.name] = row
            result[chart.name] = {
                'entries': {entry.name: entry.main_event.v.name for entry in chart.entry_points if entry.main_event.v},
                'events': rows,
            }
    return result


def add_scrub_triggers(raw, checks):
    """Record a confirmed, affordable one-time offer after item delivery."""
    from evfl.common import Argument
    from evfl.event import SubFlowEvent
    from evfl.util import make_index
    from oot_rando.formats.evfl_tools import case_target, links_to
    from oot_rando.game.extra_sources import SCRUB_GIFTS
    from oot_rando.patching.soul_adapter import murmur3
    from oot_rando.patching.story_fixes import _Chart

    entry_name = 'SimpleShopSub_Scrub_Business_OneTime'
    argument = 'RandoMapScrubTriggerFlag'
    all_flags = {event: trigger_flag_name('scrub#' + location)
                 for location, _, variants, _ in SCRUB_GIFTS for event, _, _ in variants}
    tracked = {ident: trigger_flag_name(ident) for location, _, _, native in SCRUB_GIFTS
               if (ident := 'scrub#' + location) in checks
               and checks[ident].get('collection') == {'type': 'bool', 'hash': str(murmur3(native))}}
    if not tracked:
        return raw, {}, set()
    editor = _Chart(raw)
    events, chart = editor.events, editor.chart
    callers = {event.name: event for event in chart.events if isinstance(event.data, SubFlowEvent)
               and event.data.res_flowchart_name in ('', chart.name) and event.data.entry_point_name == entry_name}
    entry = next((entry for entry in chart.entry_points if entry.name == entry_name), None)
    try:
        choice = editor.event('Event147', 'SwitchEvent')
        accepted = editor.event('Event20', 'ActionEvent')
        funds = editor.event('Event288', 'SwitchEvent')
        gift = editor.event('Event4', 'SubFlowEvent')
    except ValueError:
        return raw, {}, set()
    if (entry is None or not entry.main_event.v or entry.main_event.v.name != 'Event300'
            or callers.keys() != all_flags.keys()
            or any(event.data.params is None or set(event.data.params.data) != {
                'ActorName', 'Enemy_Scrub_Business', 'LookActorName', 'Price', 'SellerMessageId',
            } for event in callers.values())
            or str(choice.data.actor.v.identifier) != 'GameSystemActor'
            or choice.data.actor_query.v.v != 'EventQueryTalkChoice2' or case_target(choice, 0) is not accepted
            or case_target(choice, 1) is not events.get('Event158') or 'Event158' not in events
            or links_to(chart, accepted) != [(choice, 'case', 0)]
            or accepted.data.nxt.v is not funds or links_to(chart, funds) != [(accepted, 'nxt', None)]
            or str(funds.data.actor.v.identifier) != 'PouchSystemActor'
            or funds.data.actor_query.v.v != 'EventQueryHasRuppe' or funds.data.params is None
            or type(funds.data.params.data.get('Value')) is not Argument or funds.data.params.data != {'Value': 'Price'}
            or case_target(funds, 0) is not gift or case_target(funds, 1) is not events.get('Event296')
            or links_to(chart, gift) != [(funds, 'case', 0)]
            or 'Event296' not in events
            or (gift.data.res_flowchart_name, gift.data.entry_point_name) != (
                'Dm_SY_GetInEvent', 'GetInEvent_NotTurn_2DShop')
            or gift.data.params is None or type(gift.data.params.data.get('ActorName')) is not Argument
            or gift.data.params.data['ActorName'] != 'ActorName'):
        return raw, {}, set()
    # Every local caller passes its own flag. Allocate the four flags even
    # when this particular catalogue only tracks a subset of those vendors.
    for name, call in callers.items():
        call.data.params.data[argument] = all_flags[name]
        editor.expected[name][argument] = all_flags[name]
    continuation = gift.data.nxt.v
    setter = editor.set_bool('RandoMapTrigger_ScrubReceipt', Argument(argument), True, continuation)
    gift.data.nxt = make_index(setter)
    result, written = editor.write()
    if (case_target(written[funds.name], 0) is not written[gift.name]
            or written[gift.name].data.nxt.v is not written[setter.name]
            or written[setter.name].data.nxt.v is not (written[continuation.name] if continuation else None)
            or type(written[setter.name].data.params.data['GameDataName']) is not Argument):
        raise ValueError('Le déclencheur des pestes Mojo diffère après relecture.')
    return result, tracked, set(all_flags.values())


def remove_drop_spawn_collection(raw, collection):
    """Remove OotrR's early collection write for a minor drop."""
    import ainb
    from oot_rando.patching.ap_mailbox import ainb_to_binary
    from oot_rando.patching.repeatable_adapter import stable_guid

    script = ainb.AINB.from_binary(raw)
    document = script.as_dict()
    nodes = document['Nodes']
    marker = next((node for node in nodes if node['GUID'] == stable_guid(collection + '/drop-mark-if-room')), None)
    if marker is None:
        return raw
    # Keep the original node table so unrelated links retain their indices.
    parents = [plugs for node in nodes if (plugs := node.get('Plugs', {}).get('Child'))
               and any(plug['Node Index'] == marker['Node Index'] for plug in plugs)]
    if marker['Node Type'] != 'Element_BoolSelector' or len(parents) != 1:
        raise ValueError('Déclenchement de la collecte à l’apparition ambigu.')
    parents[0][:] = [plug for plug in parents[0] if plug['Node Index'] != marker['Node Index']]
    patched = ainb.AINB.from_dict(document)
    patched.blackboard = script.blackboard
    binary = patched.to_binary() if script.blackboard else ainb_to_binary(document)
    if ainb.AINB.from_binary(binary).as_dict() != document:
        raise ValueError('Le graphe modifié diffère après relecture.')
    return binary


def add_private_pickup_trigger(raw, filename, collection, canonical, flag, *, collected_on_spawn=False):
    """Record the private item pickup even when the pouch rejects the increase."""
    import ainb
    from oot_rando.patching.ap_mailbox import ainb_to_binary
    from oot_rando.patching.repeatable_adapter import _bool_selector, _flag_setter, ainb_default, stable_guid

    script = ainb.AINB.from_binary(raw)
    document = script.as_dict()
    nodes = document['Nodes']
    by_guid = {node['GUID']: node for node in nodes}
    first, capacity, query, sequence = (by_guid.get(stable_guid(collection + suffix))
                                       for suffix in ('/first-only', '/guard', '/can-add', '/sequence'))
    if (document['Version'] != 0x408 or document['Filename'] != filename
            or not all((capacity, query, sequence))
            or capacity['Node Type'] != 'Element_BoolSelector'
            or capacity['Queries'] != [query['Node Index']]
            or query['Name'] != 'QueryPouchMgrIsEnablePushToPouch'
            or query['Parameters']['Inputs'].get('String') != [ainb_default('ActorName', canonical)]
            or sequence['Node Type'] != 'Element_Sequential'):
        raise ValueError('Événement de ramassage au sol inattendu.')
    confirmed = [plug for node in nodes for plug in node.get('Plugs', {}).get('Child', ())
                 if plug['Node Index'] == capacity['Node Index']]
    choices = {plug['Name']: nodes[plug['Node Index']] for plug in capacity['Plugs'].get('Child', ())}
    noop = choices.get('False', {})
    if (not confirmed or choices.get('True') is not sequence or noop.get('Name') != 'OneshotDoNothing'
            or first is not None and (first['Node Type'] != 'Element_BoolSelector' or len(confirmed) != 1
                                      or confirmed[0] not in first['Plugs']['Child'] or confirmed[0]['Name'] != 'False')):
        raise ValueError('Contrôle de capacité de l’objet au sol inattendu.')

    setter = _flag_setter(len(nodes), flag, stable_guid(flag + '/placed-pickup'))
    wrapper = deepcopy(sequence)
    wrapper.update({'Node Index': len(nodes) + 1, 'GUID': stable_guid(flag + '/placed-sequence'),
                    'Plugs': {'Child': [{'Node Index': node['Node Index'], 'Name': ''}
                                       for node in (setter, capacity)]}})
    nodes.extend((setter, wrapper))
    entry_index = wrapper['Node Index']
    if first is None and not collected_on_spawn:
        # Minor drops originally wrote collection at spawn and had no
        # first-collection guard in the get event.
        template = next((node for node in nodes if node['Name'] == 'QueryGetNonStructGameDataBool'), None)
        if template is None:
            raise ValueError('Contrôle de première collecte de l’objet absent.')
        saved = deepcopy(template)
        saved.update({'Node Index': len(nodes), 'GUID': stable_guid(flag + '/pickup-collected'),
                      'Queries': [], 'Plugs': {}})
        saved['Parameters']['Inputs']['String'] = [ainb_default('GameDataFullName', collection)]
        nodes.append(saved)
        entry_index = len(nodes)
        nodes.append(_bool_selector(capacity, entry_index, stable_guid(flag + '/pickup-first-only'),
                                    saved['Node Index'], noop['Node Index'], wrapper['Node Index']))
    for plug in confirmed:
        plug['Node Index'] = entry_index
    patched = ainb.AINB.from_dict(document)
    patched.blackboard = script.blackboard
    binary = patched.to_binary() if script.blackboard else ainb_to_binary(document)
    if ainb.AINB.from_binary(binary).as_dict() != document:
        raise ValueError('Le graphe de ramassage diffère après relecture.')
    return binary


def add_world_pickup_trigger(raw, filename, flag):
    """Set a flag on entry to a world reward's pickup event."""
    import ainb
    from oot_rando.patching.ap_mailbox import ainb_to_binary
    from oot_rando.patching.repeatable_adapter import _flag_setter, stable_guid

    script = ainb.AINB.from_binary(raw)
    document = script.as_dict()
    commands = document['Commands']
    nodes = document['Nodes']
    pushes = [index for index, node in enumerate(nodes) if node['Name'] == 'OneShotPouchContentPushToPouchOwnInEvent']
    if document['Version'] != 0x408 or len(pushes) != 1:
        return None
    push, = pushes

    def reaches_pickup(index):
        pending, seen = [index], set()
        while pending:
            current = pending.pop()
            if current == push:
                return True
            if current in seen or not 0 <= current < len(nodes):
                continue
            seen.add(current)
            pending.extend(plug['Node Index'] for plug in nodes[current].get('Plugs', {}).get('Child', ()))
        return False

    owners = [command for command in commands if reaches_pickup(command['Root Node Index'])]
    if len(owners) != 1:
        return None
    owner, = owners
    root = nodes[owner['Root Node Index']]
    root_flags = root['Flags']
    root['Flags'] = [value for value in root_flags if value != 'Is Root Node']
    setter = _flag_setter(len(nodes), flag, stable_guid(flag + '/skulltula/pickup'))
    nodes.append(setter)
    index = len(nodes)
    nodes.append({
        'Node Type': 'Element_Sequential', 'Node Index': index, 'Name': '',
        'GUID': stable_guid(flag + '/skulltula/root'), 'Flags': ['Is Root Node'],
        'Queries': [], 'Attachments': [], 'Properties': {}, 'XLink Actions': [],
        'Parameters': {'Inputs': {}, 'Outputs': {}},
        'Plugs': {'Child': [{'Node Index': child['Node Index'], 'Name': ''} for child in (setter, root)]},
    })
    owner['Root Node Index'] = index
    if filename is not None:
        document['Filename'] = filename
    patched = ainb.AINB.from_dict(document)
    patched.blackboard = script.blackboard
    binary = patched.to_binary() if script.blackboard else ainb_to_binary(document)
    if ainb.AINB.from_binary(binary).as_dict() != document:
        raise ValueError('Le graphe de ramassage diffère après relecture.')
    return binary


def add_shop_purchase_trigger(raw, filename, flag):
    """Observe the same two purchase actions as OotrR, while keeping native stock."""
    import ainb
    from oot_rando.patching.repeatable_adapter import _flag_setter, _rewrites_faithfully, as_command, stable_guid

    script = ainb.AINB.from_binary(raw)
    document = script.as_dict()
    if document['Version'] != 0x408 or not _rewrites_faithfully(bytes(raw)):
        return None
    nodes = document['Nodes']
    targets = {'ExecuteShopItemPutInPouch': [], 'ExecuteASPlay': []}
    for node in nodes:
        action = node['Name']
        if action == 'ExecuteShopItemPutInPouch' or (action == 'ExecuteASPlay' and as_command(node) == 'Rotate_GetDemo'):
            targets[action].append(node['Node Index'])
    parents = {}
    for matches in targets.values():
        if len(matches) != 1:
            return None
        found = [node for node in nodes if any(
            plug['Node Index'] == matches[0] for plug in node.get('Plugs', {}).get('Child', ()))]
        if len(found) != 1 or found[0]['Node Type'] != 'Element_Simultaneous':
            return None
        parents[found[0]['Node Index']] = found[0]
    index = len(nodes)
    nodes.append(_flag_setter(index, flag, stable_guid(flag + '/bought')))
    for parent in parents.values():
        parent['Plugs']['Child'].append({'Node Index': index, 'Name': ''})
    document['Filename'] = filename
    patched = ainb.AINB.from_dict(document)
    patched.blackboard = script.blackboard
    binary = patched.to_binary()
    if ainb.AINB.from_binary(binary).as_dict() != document:
        raise ValueError('Le graphe d’achat diffère après relecture.')
    return binary


def clone_shop_shelf(pack, actor, alias, flag, components):
    from oot_rando.formats import byml_codec
    from oot_rando.game.item_forms import pack_path
    from oot_rando.patching.repeatable_adapter import SHOP_AI_MEMBER

    info_ref = components.get('AIInfoRef')
    info_path = pack_path(info_ref) if info_ref else None
    if info_path not in pack or SHOP_AI_MEMBER not in pack:
        return None
    info = byml_codec.load(pack[info_path])
    if info['root'].get('RootAIRef') != 'Work/AI/Root/Shop_Item_Base.root.ain':
        return None
    filename = alias + '.root'
    graph = add_shop_purchase_trigger(pack[SHOP_AI_MEMBER], filename, flag)
    if graph is None:
        return None
    new_info = f'AI/AIInfo/{alias}.engine__actor__AIInfo.bgyml'
    clone = dict(pack)
    actor_document = byml_codec.load(clone.pop(f'Actor/{actor}.engine__actor__ActorParam.bgyml'))
    actor_document['root'].setdefault('Components', {})['AIInfoRef'] = '?' + new_info
    info['root']['RootAIRef'] = f'Work/AI/Root/{filename}.ain'
    members = {
        f'Actor/{alias}.engine__actor__ActorParam.bgyml': byml_codec.dump(actor_document),
        new_info: byml_codec.dump(info),
        f'AI/{filename}.ainb': graph,
    }
    clone.update(members)
    return clone, members


def clone_heart_table_pot(pack, components, alias, heart_alias, read_raw):
    """Clone one pot's named heart table, preserving the original loot rules."""
    from oot_rando.formats import byml_codec as codec
    from oot_rando.game.item_forms import pack_path
    from oot_rando.patching.repeatable_adapter import ACTOR_DROP_TYPE

    def read(ref):
        path = pack_path(ref) if isinstance(ref, str) else None
        if path is None:
            return None
        if path in pack:
            return codec.load(pack[path])
        for resource in (path, path + '.zs'):
            try:
                return codec.load(read_raw(resource))
            except (FileNotFoundError, KeyError):
                continue
        return None

    def inherited(document, key):
        seen = set()
        while True:
            root = document['root']
            if key in root:
                return root[key]
            parent = root.get('$parent')
            if not isinstance(parent, str) or parent in seen:
                return None
            seen.add(parent)
            document = read(parent)
            if document is None:
                return None

    drop = read(components.get('DropRef'))
    if drop is None:
        return None
    refs = inherited(drop, 'DropTableResourceList') or ()
    tables = [(i, table) for i, ref in enumerate(refs) if (table := read(ref)) is not None]
    matches = [(i, table) for i, table in tables if inherited(table, 'DropTableName') == 'DropTable_Obj_Heart']
    if len(tables) != len(refs) or len(matches) != 1:
        return None
    index, table = matches[0]
    sub_refs = inherited(table, 'SubTableList') or ()
    if not sub_refs:
        return None
    members = {}
    new_refs = []
    heart_types = {
        ('Work/Actor/Obj_Heart.engine__actor__ActorParam.gyml', ACTOR_DROP_TYPE),
        ('', HEART_DROP_TYPE),
    }
    for number, ref in enumerate(sub_refs):
        sub = read(ref)
        if sub is None:
            return None
        items = deepcopy(inherited(sub, 'Items')) or ()
        if not items or any((item.get('DropActorName'), item.get('Type')) not in heart_types for item in items):
            return None
        for item in items:
            item['DropActorName'] = f'Work/Actor/{heart_alias}.engine__actor__ActorParam.gyml'
            item['Type'] = codec.U32(ACTOR_DROP_TYPE)
        sub['root']['Items'] = items
        new_ref = f'Work/Drop/DropSubTable/{alias}_{number}.game__drop__DropSubTable.gyml'
        new_refs.append(new_ref)
        members[pack_path(new_ref)] = codec.dump(sub)
    table['root']['SubTableList'] = new_refs
    table_ref = f'Work/Drop/DropTable/{alias}.game__drop__DropTable.gyml'
    members[pack_path(table_ref)] = codec.dump(table)
    drop['root']['DropTableResourceList'] = list(refs)
    drop['root']['DropTableResourceList'][index] = table_ref
    component_path = f'Component/DropParam/{alias}.game__component__DropParam.bgyml'
    members[component_path] = codec.dump(drop)
    clone = dict(pack)
    info = codec.load(clone.pop('Actor/Obj_Pot_A_03.engine__actor__ActorParam.bgyml'))
    info['root'].setdefault('Components', {})['DropRef'] = '?' + component_path
    members[f'Actor/{alias}.engine__actor__ActorParam.bgyml'] = codec.dump(info)
    clone.update(members)
    return clone, members


def prepare_world_pickup_resources(tracking, map_paths, read_raw, *, skulltulas=True, skipped=None):
    """Keep the placement and native reward when adding pickup or sale signals."""
    from oot_rando.formats import byml_codec
    from oot_rando.formats.byml_writer import patch_strings
    from oot_rando.formats.inspect_resources import Byml, sarc
    from oot_rando.game.item_forms import WORLD_CANONICAL, canonical_of, is_derived, pack_path, resolve_components
    from oot_rando.patching.qol_patches import KOKIRI_SHOP_MAPS
    from oot_rando.patching.repeatable_adapter import EVENT_MEMBER, EVENT_PACK, LARGE_GET_TYPE, is_minor_reward
    from oot_rando.patching.soul_adapter import RSDB_FILES, murmur3
    from oot_rando.randomizer.randomizer_core import SEED_MARKER_PREFIX

    stock_sources = {'bushes': 'Obj_Plant_Grass_', 'pots': 'Obj_Pot_'}
    placed_kinds = ('gs', 'free', 'heart') if skulltulas else ('free', 'heart')
    checks = {}
    stock_drops = {}
    shops = set()
    for ident, record in tracking['checks'].items():
        if (re.fullmatch(r'[A-Za-z0-9_]+#shop#Shop_[A-Za-z0-9_]+#[0-9]+', ident)
                and ident.split('#')[2] == record.get('actor') and not record.get('collection')):
            shops.add(ident)
            checks[ident] = record
            continue
        match = re.fullmatch(r'([A-Za-z0-9_]+)#(gs|free|heart|bushes|pots)#([0-9]+)', ident)
        if not match or not (actor := record.get('actor')):
            continue
        if (match[2] in stock_sources and record.get('logic') == 'junk' and not record.get('collection')
                and actor in WORLD_CANONICAL and is_minor_reward(WORLD_CANONICAL[actor])):
            stock_drops[ident] = stock_sources[match[2]]
            checks[ident] = record
        elif (match[2] in placed_kinds
                and record.get('collection') == {'type': 'bool64', 'hash': match[3]}):
            checks[ident] = record
    resources, templates, flags, member_sizes = {}, {}, {}, {}
    if not checks:
        return resources, templates, flags, member_sizes
    folders = {ident.partition('#')[0] for ident in checks}
    aliases = {}
    heart_table_pots = set()
    rejected = set()
    map_edits = {}

    def skip_reward(ident, actor, reason):
        if skipped is not None:
            skipped[ident] = {'actor': actor, 'reason': reason}

    for path in sorted(set(map_paths)):
        _, folder, _ = path.split('/', 2)
        if folder not in folders:
            continue
        raw = read_raw(path)
        edits = []
        seen = set()
        shop_variants = defaultdict(list)
        actors = Byml(raw).root.get('Actors', ())
        sellers = defaultdict(list)
        if shops:
            for seller in actors:
                for link in seller.get('Links', ()):
                    if link.get('Name') == 'ForSale':
                        sellers[link.get('Dst')].append(seller)
        for index, placement in enumerate(actors):
            key = placement.get('Hash')
            gyaml = placement.get('Gyaml')
            dynamic = placement.get('Dynamic') or {}
            is_skulltula = gyaml == 'Enemy_Skulltula_Gold'
            kinds = ('gs',) if is_skulltula else ('free', 'heart', *stock_sources)
            matching = [f'{folder}#{kind}#{key}' for kind in kinds if f'{folder}#{kind}#{key}' in checks]
            if shops and (gyaml or '').startswith('Shop_'):
                shop = f"{folder}#shop#{gyaml}#{dynamic.get('ShopItemIndex', 0)}"
                if shop in shops:
                    matching.append(shop)
            if len(matching) != 1:
                rejected.update(matching)
                continue
            ident, = matching
            actor = checks[ident]['actor']
            stock_source = stock_drops.get(ident)
            has_heart_table = (ident in DODONGO_HEART_TABLE_POTS and gyaml == 'Obj_Pot_A_03'
                               and actor == 'Obj_Rupee_Blue' and dynamic.get('Drop__DropTable') == 'DropTable_Obj_Heart')
            if ident in shops:
                presence = placement.get('Presence') or {}
                name = presence.get('FlagName') or ''
                # OotrR keeps the short stock in the map for references, but
                # hides both it and its seller when this seed starts.
                if (path in KOKIRI_SHOP_MAPS and presence.get('IsNegation') is True
                        and name.startswith(SEED_MARKER_PREFIX)
                        and str(murmur3(name)) == tracking.get('seed_marker')
                        and sellers[key]
                        and all(seller.get('Gyaml') == 'Npc_Kokiri_001_Shop_Child_ShortStock'
                                and (seller.get('Presence') or {}).get('FlagName') == name
                                and seller['Presence'].get('IsNegation') is True for seller in sellers[key])):
                    continue
                variants = shop_variants[ident]
                # Kokiri uses two stocks on opposite sides of the same story flag.
                opposite = dict(presence, IsNegation=not presence.get('IsNegation', False))
                if not sellers[key] or (variants and (not name or variants != [opposite])):
                    skip_reward(ident, actor, 'unverified_shop_variant')
                    rejected.add(ident)
                    continue
                variants.append(presence)
            if stock_source and (ident in seen or not (gyaml or '').startswith(stock_source)
                    or (not has_heart_table and dynamic.get('Drop__DropTable') not in (None, '', 'None'))
                    or dynamic.get('Drop__DropTableOverWrite') not in (None, '', 'None')
                    or any(field in dynamic for field in ('Drop__CheckActor', 'Drop__DropActor_Substitute',
                                                           'GetEventName'))):
                rejected.add(ident)
                continue
            seen.add(ident)
            is_drop = is_skulltula or stock_source is not None
            field = ('Dynamic', 'Drop__DropActor') if is_drop else ('Gyaml',)
            original = dynamic.get(field[-1]) if is_drop else gyaml
            if (original if original is not None or not is_skulltula else 'Obj_Token_Gold') != actor:
                rejected.add(ident)
                continue
            flag = flags[ident] = trigger_flag_name(ident)
            # The game limits actor names to 25 characters.
            prefix = 'Shop_Map_' if ident in shops else ('Obj_MapG_' if is_skulltula else 'Obj_MapP_')
            alias = prefix + flag.rsplit('.', 1)[1][:16]
            if alias in aliases and aliases[alias][0] != ident:
                raise ValueError(f'Identifiant de ramassage ambigu : {alias}')
            aliases[alias] = (ident, actor)
            edits.append((ident, {'path': ('Actors', index, *field), 'before': original, 'after': alias}))
            if has_heart_table:
                heart_table_pots.add(ident)
                edits.append((ident, {'path': ('Actors', index, 'Gyaml'), 'before': gyaml,
                                      'after': 'Obj_MapT_' + alias[-16:]}))
        if edits:
            map_edits[path] = (raw, edits)

    aliases = {alias: pair for alias, pair in aliases.items() if pair[0] not in rejected}
    if not aliases:
        return {}, {}, {}, {}
    tables = {path: byml_codec.load(read_raw(path)) for path in RSDB_FILES.values()}
    rows = {path: {row['__RowId']: row for row in document['root']} for path, document in tables.items()}
    originals = {}
    global_ai = None
    actors = {}

    def load_actor(actor):
        if actor not in actors:
            pack = sarc(read_raw(f'Pack/Actor/{actor}.pack.zs'))
            actors[actor] = pack, resolve_components(pack, actor, byml_codec)
        return actors[actor]

    def clone_world_reward(alias, ident, actor):
        nonlocal global_ai
        param = f'Actor/{actor}.engine__actor__ActorParam.bgyml'
        if actor not in originals:
            pack, components = load_actor(actor)
            performer_ref = components.get('EventPerformerRef')
            performer_path = pack_path(performer_ref) if performer_ref else None
            performer = byml_codec.load(pack[performer_path])['root'] if performer_path in pack else {}
            member = EVENT_MEMBER
            if performer.get('UseEventUniqueAin'):
                root_ref = re.fullmatch(r'Work/AI/Root/Event/([A-Za-z0-9_.]+\.ain)', performer.get('EventUniqueAin') or '')
                if not root_ref:
                    skip_reward(ident, actor, 'unsupported_pickup_reference')
                    return None
                member = 'AI/' + root_ref[1] + 'b'
            if member in pack:
                graph = pack[member]
            else:
                if global_ai is None:
                    global_ai = sarc(read_raw(EVENT_PACK))
                graph = global_ai.get(member)
                if graph is None:
                    skip_reward(ident, actor, 'missing_pickup_graph')
                    return None
            pouch_ref = components.get('PouchContentRef')
            pouch_path = pack_path(pouch_ref) if pouch_ref else None
            if pouch_path not in pack:
                return None
            pouch = byml_codec.load(pack[pouch_path])
            originals[actor] = pack, performer, pouch, graph
        pack, performer, pouch, graph = originals[actor]
        clone = dict(pack)
        document = byml_codec.load(clone.pop(param))
        filename = alias + '.event.root'
        event_param = f'Component/EventPerformerParam/{alias}.engine__component__EventPerformerParam.bgyml'
        pouch_param = f'Component/PouchContentParam/{alias}.game__component__PouchContentParam.bgyml'
        ai = f'AI/{filename}.ainb'
        actor_param = f'Actor/{alias}.engine__actor__ActorParam.bgyml'
        patched = add_world_pickup_trigger(graph, filename, flags[ident])
        if patched is None:
            skip_reward(ident, actor, 'unsupported_pickup_graph')
            return None
        clone[ai] = patched
        clone[event_param] = byml_codec.dump({'endian': '<', 'version': 7, 'root': {
            '$parent': 'Work/Component/EventPerformerParam/PouchContent_PickUpItem.engine__component__EventPerformerParam.gyml',
            **performer, 'AlwaysEventMember': True, 'UseEventUniqueAin': True,
            'EventUniqueAin': f'Work/AI/Root/Event/{filename}.ain',
        }})
        pouch_fields = {
            **pouch['root'], 'PlayGetEventManyTimes': True, 'IsPlayGetEventPouchMax': True,
        }
        canonical = canonical_of(actor) if is_derived(actor) else WORLD_CANONICAL.get(actor, actor)
        if ident.split('#')[1] != 'gs' and is_minor_reward(canonical):
            pouch_fields['GetType'] = byml_codec.U32(LARGE_GET_TYPE)
        clone[pouch_param] = byml_codec.dump({**pouch, 'root': pouch_fields})
        document['root'].setdefault('Components', {}).update(
            EventPerformerRef='?' + event_param, PouchContentRef='?' + pouch_param)
        clone[actor_param] = byml_codec.dump(document)
        return clone, (ai, event_param, pouch_param, actor_param)

    def register_pack(alias, actor, result):
        clone, members = result
        for member in members:
            member_sizes[member] = (len(clone[member]) + 8191) & ~4095
        path = f'Pack/Actor/{alias}.pack.zs'
        resources[path] = byml_codec.build_sarc(clone)
        templates[path] = f'Pack/Actor/{actor}.pack.zs'
        for table in tables:
            row = rows[table].get(actor)
            if row is None:
                # Native actors need no PouchActorInfo alias when they have no such row.
                continue
            if alias in rows[table]:
                raise ValueError(f'Entrée de récompense déjà présente pour {alias}.')
            cloned_row = {**row, '__RowId': alias}
            tables[table]['root'].append(cloned_row)
            rows[table][alias] = cloned_row

    def has_actor_rows(actor):
        return all(actor in rows[RSDB_FILES[table]] for table in ('ActorInfo', 'GameActorInfo'))

    applied = set()
    for alias, (ident, actor) in aliases.items():
        if not re.fullmatch(r'[A-Za-z0-9_]+', actor):
            raise ValueError(f'Nom de récompense invalide pour {ident}.')
        if not has_actor_rows(actor):
            skip_reward(ident, actor, 'missing_actor_metadata')
            continue
        if ident in shops:
            pack, components = load_actor(actor)
            result = clone_shop_shelf(pack, actor, alias, flags[ident], components)
            if result is None:
                skip_reward(ident, actor, 'unsupported_shop_graph')
        else:
            result = clone_world_reward(alias, ident, actor)
        if result is None:
            continue
        if ident in heart_table_pots:
            pot, heart = 'Obj_Pot_A_03', 'Obj_Heart'
            if not has_actor_rows(pot) or not has_actor_rows(heart):
                skip_reward(ident, pot, 'missing_actor_metadata')
                continue
            pot_alias, heart_alias = ('Obj_MapT_' + alias[-16:], 'Obj_MapH_' + alias[-16:])
            pack, components = load_actor(pot)
            pot_pack = clone_heart_table_pot(pack, components, pot_alias, heart_alias, read_raw)
            heart_pack = clone_world_reward(heart_alias, ident, heart) if pot_pack else None
            if pot_pack is None:
                skip_reward(ident, pot, 'unsupported_heart_drop_table')
                continue
            if heart_pack is None:
                continue
            register_pack(pot_alias, pot, pot_pack)
            register_pack(heart_alias, heart, heart_pack)
        register_pack(alias, actor, result)
        applied.add(ident)

    if not applied:
        return {}, {}, {}, {}
    for path, (raw, candidates) in map_edits.items():
        edits = [edit for ident, edit in candidates if ident in applied]
        if edits:
            resources[path] = patch_strings(raw, edits)
    for path, document in tables.items():
        document['root'].sort(key=lambda row: row['__RowId'])
        resources[path] = byml_codec.dump(document)
    return resources, templates, {ident: flags[ident] for ident in applied}, member_sizes


def fortress_key_collections(checks, read_raw):
    """Resolve the distinct native pickup booleans used by the four cell scripts."""
    import ainb
    from oot_rando.formats.inspect_resources import Byml
    from oot_rando.game.tracking_metadata import GAMEDATA
    from oot_rando.patching.soul_adapter import murmur3

    from .metadata import GERUDO_JAIL_KEY_ACTORS

    pending = {ident for ident in GERUDO_JAIL_KEY_ACTORS.values()
               if checks.get(ident, {}).get('logic') == 'vanilla' and not checks[ident].get('collection')}
    if not pending:
        return {}
    try:
        scene = Byml(read_raw('Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs')).root
        data = Byml(read_raw(GAMEDATA)).root['Data']['Bool']
    except (KeyError, ValueError, FileNotFoundError):
        return {}
    flags = {int(entry['Hash']) for entry in data if entry.get('SaveFileIndex') == 0
             and entry.get('DefaultValue') is False}
    by_hash = {actor.get('Hash'): actor for actor in scene.get('Actors', ())}
    result = {}
    for (actor, placement), ident in GERUDO_JAIL_KEY_ACTORS.items():
        groups = [group for group in scene.get('AiGroups', ()) if any(
            ref.get('Reference') == placement for ref in group.get('References', ()))]
        if len(groups) != 1 or by_hash.get(placement, {}).get('Gyaml') != actor:
            return {}
        group, = groups
        key_copies = [by_hash.get(ref.get('Reference'), {}) for ref in group.get('References', ())]
        if not any(copy.get('Gyaml') == actor and copy.get('Name') == 'SmallKeyForEvent_' + actor[-2:]
                   for copy in key_copies):
            return {}
        logic = re.fullmatch(r'Logic/Module/[A-Za-z0-9_]+/([A-Za-z0-9_]+\.logic\.module\.ain)',
                             group.get('Logic') or '')
        if logic is None:
            return {}
        try:
            graph = ainb.AINB.from_binary(read_raw('Logic/' + logic[1] + 'b')).as_dict()
        except (KeyError, ValueError, FileNotFoundError):
            return {}
        names = set()
        for node in graph['Nodes']:
            if node['Name'] not in ('HoldGameDataGetBoolSimple', 'HoldGameDataGetBool',
                                    'QueryGetNonStructGameDataBool'):
                continue
            inputs = node.get('Parameters', {}).get('Inputs', {}).get('String', ())
            for param in (*inputs, *node.get('Properties', {}).get('String', ())):
                name = param.get('Default Value')
                if (param.get('Name') in ('GameDataNameBool', 'GameDataFullName')
                        and param.get('Node Index', -1) == -1 and isinstance(name, str)
                        and re.fullmatch(r'IsGet[._]SmallKey[A-Za-z0-9_.]+', name)
                        and murmur3(name) in flags):
                    names.add(name)
        if len(names) != 1:
            return {}
        name, = names
        result[ident] = {'type': 'bool', 'hash': str(murmur3(name))}
    if len({ref['hash'] for ref in result.values()}) != len(GERUDO_JAIL_KEY_ACTORS):
        return {}
    return {ident: result[ident] for ident in pending}


def prepare_fortress_key_pickups(checks, read_raw, *, skipped=None):
    """Use a key actor's own pickup event for both its dropped and placed copies."""
    from oot_rando.formats import byml_codec
    from oot_rando.formats.inspect_resources import sarc
    from oot_rando.game.item_forms import pack_path, resolve_components

    from .metadata import GERUDO_JAIL_KEY_ACTORS

    resources, flags = {}, {}

    def reject(ident, actor, reason):
        if skipped is not None:
            skipped[ident] = {'actor': actor, 'reason': reason}

    for (actor, _), ident in GERUDO_JAIL_KEY_ACTORS.items():
        record = checks.get(ident)
        if not record or record.get('collection') or record.get('logic') != 'vanilla':
            continue
        path = f'Pack/Actor/{actor}.pack.zs'
        try:
            pack = sarc(read_raw(path))
            components = resolve_components(pack, actor, byml_codec)
        except (KeyError, ValueError, FileNotFoundError):
            reject(ident, actor, 'missing_key_actor')
            continue
        ref = components.get('EventPerformerRef')
        performer_path = pack_path(ref) if ref else None
        if performer_path not in pack:
            reject(ident, actor, 'missing_key_event_performer')
            continue
        performer = byml_codec.load(pack[performer_path])['root']
        ain = re.fullmatch(r'Work/AI/Root/Event/([A-Za-z0-9_.]+\.ain)', performer.get('EventUniqueAin') or '')
        if not performer.get('UseEventUniqueAin') or ain is None:
            reject(ident, actor, 'key_has_no_private_pickup_graph')
            continue
        member = 'AI/' + ain[1] + 'b'
        if member not in pack:
            reject(ident, actor, 'missing_key_pickup_graph')
            continue
        flag = trigger_flag_name(ident)
        patched = add_world_pickup_trigger(pack[member], None, flag)
        if patched is not None:
            pack[member] = patched
            resources[path] = byml_codec.build_sarc(pack)
            flags[ident] = flag
        else:
            reject(ident, actor, 'unsupported_key_pickup_graph')
    return resources, flags


def prepare_trigger_resources(manifest, tracking, read_raw, extra_flags=None):
    """Build only resources with an exact, seed-specific OotrR hook."""
    from oot_rando.formats import byml_codec
    from oot_rando.formats.byml_codec import build_sarc
    from oot_rando.formats.inspect_resources import sarc
    from oot_rando.game.item_forms import pack_path, resolve_components
    from oot_rando.game.tracking_metadata import GAMEDATA, add_saved_flags
    from oot_rando.patching.qol_patches import SCRUB_FLOW
    from oot_rando.patching.repeatable_adapter import LARGE_GET_TYPE, is_minor_reward
    from oot_rando.patching.soul_adapter import murmur3

    checks = tracking['checks']
    events = defaultdict(list)
    flags = dict(extra_flags or {})
    event_candidates = {}
    resources = {}
    for resource, marker, ident in event_collection_hooks(tracking):
        if resource not in manifest['files']:
            continue
        trigger = trigger_flag_name(ident)
        event_candidates[trigger] = ident
        events[resource].append((marker, trigger))
    for resource, hooks in events.items():
        patched, added = add_event_triggers(read_raw(resource), hooks)
        if added:
            resources[resource] = patched
            flags.update((event_candidates[flag], flag) for flag in added)

    extra_saved_flags = set()
    if SCRUB_FLOW in manifest['files']:
        current = resources.get(SCRUB_FLOW)
        if current is None:
            current = read_raw(SCRUB_FLOW)
        patched, recorded, extra_saved_flags = add_scrub_triggers(current, checks)
        if recorded:
            flags.update(recorded)
            resources[SCRUB_FLOW] = patched

    for record in tracking.get('repeatables', ()):
        ident = record['id']
        actor = record['actor']
        kind = record.get('kind')
        key = sha256(ident.encode('utf-8')).hexdigest()[:16]
        if (kind not in ('pickup', 'placed') or actor != 'Obj_RandoOnce_' + key
                or checks.get(ident, {}).get('collection') != {'type': 'bool', 'hash': str(record['flag_hash'])}):
            continue
        path = f'Pack/Actor/{actor}.pack.zs'
        if path not in manifest['files']:
            continue
        pack = sarc(read_raw(path))
        collection, filename = 'Rando.Check.' + key, f'RandoOnce_{key}.event.root'
        if (record.get('flag') != collection or record.get('event_filename') != filename
                or str(record['flag_hash']) != str(murmur3(collection))):
            continue
        components = resolve_components(pack, actor, byml_codec)
        pouch_path = pack_path(components['PouchContentRef'])
        pouch = byml_codec.load(pack[pouch_path])
        canonical = record['canonical']
        collected_on_spawn = kind == 'pickup' and record.get('keep_when_full') is False
        if kind == 'pickup' and is_minor_reward(canonical):
            if not collected_on_spawn:
                root = f'AI/{actor}.root.ainb'
                pack[root] = remove_drop_spawn_collection(pack[root], collection)
            # Short drops skip the get event, so use the same get mode that
            # OotrR already uses for the letter replacement.
            pouch['root'].update(PlayGetEventManyTimes=True, GetType=byml_codec.U32(LARGE_GET_TYPE))
        pouch['root']['IsPlayGetEventPouchMax'] = True
        pack[pouch_path] = byml_codec.dump(pouch)
        flag = trigger_flag_name(ident)
        event = f'AI/{filename}.ainb'
        pack[event] = add_private_pickup_trigger(pack[event], filename, collection, canonical, flag,
                                                 collected_on_spawn=collected_on_spawn)
        flags[ident] = flag
        resources[path] = build_sarc(pack)

    if not flags:
        raise NoCompatibleTriggers('Aucun signal de collecte compatible à ajouter à cette seed.')
    resources[GAMEDATA] = add_saved_flags(read_raw(GAMEDATA), dict.fromkeys(set(flags.values()) | extra_saved_flags, False))
    return resources, {ident: murmur3(flag) for ident, flag in flags.items()}


def _seed_metadata(source):
    manifest, _ = read_artifact(source)
    return manifest, json.loads((source / 'tracking.json').read_bytes()) if manifest.get('tracking') else {}


def _prepare_files(nup_path, source, manifest, tracking, skulltulas):
    """Build the changed resources and metadata before touching the seed."""
    from oot_rando.formats.inspect_nup import Nup
    from oot_rando.formats.inspect_resources import decompress, dictionaries
    from oot_rando.game.resource_allocations import allocation
    from oot_rando.game.tracking_metadata import GAMEDATA
    from oot_rando.game.world_maps import effective_members
    from oot_rando.patching.randomize_kokiri import RESTBL, check_supported_game
    from oot_rando.randomizer.randomizer_core import compress_changed, grow_resource_table, recompress

    if not manifest.get('tracking') or GAMEDATA not in manifest['files']:
        raise ValueError('La préparation nécessite un mod OotrR complet avec données de suivi.')
    if _is_prepared(tracking):
        raise ValueError('Cette seed contient déjà des indicateurs de déclenchement.')
    nup = Nup(nup_path)
    files = manifest['files']
    skipped = {}
    with nup.stream:
        compression = dictionaries(nup)
        members = effective_members(nup)
        if skulltulas:
            check_supported_game(nup)

        def original(path):
            if path in files:
                return (source / 'romfs' / path).read_bytes()
            return nup.read(members[path])

        def read_raw(path):
            data = original(path)
            # Standalone logic and BYML resources can be stored uncompressed.
            if path.endswith('.zs') or data.startswith(b'\x28\xb5\x2f\xfd'):
                return decompress(data, compression)
            return data

        map_paths = [path for path in members.keys() | files.keys()
                     if path.startswith('Banc/') and path.endswith('.bcett.byml.zs')]
        resources, templates, extra_flags, new_sizes = prepare_world_pickup_resources(
            tracking, map_paths, read_raw, skulltulas=skulltulas, skipped=skipped)
        native = fortress_key_collections(tracking['checks'], read_raw)
        for ident, ref in native.items():
            tracking['checks'][ident]['collection'] = ref
        key_resources, key_flags = prepare_fortress_key_pickups(tracking['checks'], read_raw, skipped=skipped)
        resources.update(key_resources)
        extra_flags.update(key_flags)
        try:
            other, flags = prepare_trigger_resources(manifest, tracking, read_raw, extra_flags)
            resources.update(other)
        except NoCompatibleTriggers:
            if not native:
                raise
            flags = {}
        encoded = {path: recompress(resources[path], original(template), compression)
                   for path, template in templates.items()}
        existing = {path: raw for path, raw in resources.items() if path not in templates}
        if (existing or templates) and (RESTBL in files or templates or skulltulas):
            rest = read_raw(RESTBL)
            for path, template in templates.items():
                new_sizes[path] = max((len(resources[path]) + 8191) & ~4095, allocation(rest, template) or 0)
            growth = {}
            compress_changed(existing, encoded, growth, original, compression)
            allocations = grow_resource_table(encoded, growth, new_sizes, original, compression)
            previous = {entry['path']: entry for entry in manifest.get('resource_allocations', ())}
            for entry in allocations:
                path = entry['path']
                if path in previous:
                    previous[path]['after'] = entry['after']
                else:
                    previous[path] = entry
            manifest['resource_allocations'] = list(previous.values())
        else:
            encoded.update({path: recompress(raw, original(path), compression) for path, raw in existing.items()})
    tracking['trigger_flags'] = flags
    if skipped:
        tracking['pickup_preparation_skipped'] = skipped
    tracking['pickup_triggers'] = True
    tracking['reward_triggers'] = True
    tracking['preparation_revision'] = PREPARATION_REVISION
    payload = json.dumps(tracking, ensure_ascii=False, indent=2).encode('utf-8')
    manifest['tracking']['sha256'] = sha256(payload).hexdigest()
    for resource, binary in encoded.items():
        files[resource] = {'size': len(binary), 'sha256': sha256(binary).hexdigest()}
    changed = {f'romfs/{resource}': binary for resource, binary in sorted(encoded.items())}
    changed['tracking.json'] = payload
    # Publish the manifest last, after the resources it describes.
    changed['manifest.json'] = json.dumps(manifest, ensure_ascii=False, indent=2).encode('utf-8')
    return changed, len(flags)


def prepare_seed(nup_path, source, output, skulltulas=False):
    """Copy the mod with its tracking metadata and adjusted resource checksums."""
    source, output = Path(source).resolve(), Path(output).absolute()
    if output.exists() or output.is_symlink() or output.resolve().is_relative_to(source):
        raise ValueError('Choisis un nouveau dossier de sortie hors de la seed d’origine.')
    manifest, tracking = _seed_metadata(source)
    changed, count = _prepare_files(nup_path, source, manifest, tracking, skulltulas)
    with TemporaryDirectory(prefix='map-trigger-', dir=output.parent) as temporary:
        staged = Path(temporary) / 'seed'
        for relative in ('checks.json', *(f'romfs/{resource}' for resource in manifest['files'])):
            path = staged / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if relative not in changed:
                shutil.copyfile(source / relative, path)
        for relative, binary in changed.items():
            (staged / relative).write_bytes(binary)
        read_artifact(staged)
        staged.rename(output)
    return count


def _seed_file(root, relative):
    path = root / relative
    if (not path.is_relative_to(root) or path.resolve() != path or '..' in Path(relative).parts
            or any(part.is_symlink() for part in (path, *path.parents) if part != root
                   and part.is_relative_to(root))):
        raise ValueError(f'Chemin de seed non pris en charge : {relative}')
    return path


@contextmanager
def _lock_seed(source):
    lock = _seed_file(source, '.map-oot-rando.lock')
    with lock.open('a+b') as stream:
        try:
            if os.name == 'nt':
                import msvcrt
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise ValueError('Une préparation utilise déjà ce dossier de seed.') from error
        yield


def _rollback_seed(source, backup, temporary):
    journal = json.loads(_seed_file(backup, 'pending.json').read_bytes())
    for relative, (had_original, digest) in reversed(tuple(journal.items())):
        if relative not in ('manifest.json', 'tracking.json') and not relative.startswith('romfs/'):
            raise ValueError(f'Chemin de sauvegarde inattendu : {relative}')
        path = _seed_file(source, relative)
        current = sha256(path.read_bytes()).hexdigest() if path.exists() else None
        if had_original:
            original = _seed_file(backup, f'originaux/{relative}')
            if current == sha256(original.read_bytes()).hexdigest():
                continue
            if current not in (None, digest):
                raise ValueError(f'Fichier modifié depuis la préparation : {relative}')
            restored = temporary / 'restore'
            shutil.copy2(original, restored)
            restored.replace(path)
        elif current is not None and current == digest:
            path.unlink()
        elif current is not None:
            raise ValueError(f'Fichier modifié depuis la préparation : {relative}')
    shutil.rmtree(backup)


def _rebuild_prepared_seed(nup_path, source, backup, temporary, manifest):
    """Build a fresh preparation from the verified originals in the original backup."""
    journal_path = _seed_file(backup, 'changes.json')
    installed = json.loads(journal_path.read_bytes())
    original = temporary / 'original'
    old_manifest = json.loads(_seed_file(backup, 'originaux/manifest.json').read_bytes())
    if old_manifest['seed_id'] != manifest['seed_id']:
        raise ValueError('La sauvegarde du mod correspond à une autre seed.')
    base = {'manifest.json', 'tracking.json'} | {f'romfs/{name}' for name in old_manifest['files']}
    active = {'manifest.json', 'tracking.json'} | {f'romfs/{name}' for name in manifest['files']}
    if {'manifest.json', 'tracking.json'} - installed.keys() or installed.keys() - active or active - (base | installed.keys()):
        raise ValueError('Le journal de préparation est incomplet.')
    for relative, (had_original, digest) in installed.items():
        path = _seed_file(source, relative)
        if had_original != (relative in base) or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Le dossier du mod a changé depuis la préparation : {relative}')
    for relative in sorted(base | {'checks.json'}):
        path = (_seed_file(backup, f'originaux/{relative}') if relative in installed
                else _seed_file(source, relative))
        staged = _seed_file(original, relative)
        staged.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(path, staged)
        except OSError:
            shutil.copyfile(path, staged)
    base_manifest, base_tracking = _seed_metadata(original)
    changed, count = _prepare_files(nup_path, original, base_manifest, base_tracking, skulltulas=True)
    new_journal = {relative: (relative in base, sha256(binary).hexdigest()) for relative, binary in changed.items()}
    updates = {relative: (original / relative).read_bytes() if relative in base else None
               for relative in sorted(installed.keys() - changed.keys())}
    updates.update(changed)

    staging = temporary / 'upgrade'
    previous = {}
    new_files = temporary / 'nouveaux'
    for relative, binary in updates.items():
        path = _seed_file(source, relative)
        if path.exists() != (relative in active):
            raise ValueError(f'Le dossier du mod a changé ou un fichier existe déjà : {relative}')
        if relative in active:
            old = _seed_file(staging, f'originaux/{relative}')
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, old)
        if binary is not None:
            staged = _seed_file(new_files, relative)
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(binary)
        previous[relative] = (relative in active, sha256(binary).hexdigest() if binary is not None else None)
    (staging / 'pending.json').write_text(json.dumps(previous), encoding='utf-8')
    updated_journal = json.dumps(new_journal).encode('utf-8')
    (staging / 'changes.json').write_bytes(updated_journal)
    upgrade = _seed_file(backup, 'upgrade')
    staging.rename(upgrade)

    try:
        for relative in sorted((changed.keys() & base) - installed.keys()):
            saved = _seed_file(backup, f'originaux/{relative}')
            saved.parent.mkdir(parents=True, exist_ok=True)
            candidate = temporary / 'extra-original'
            shutil.copy2(original / relative, candidate)
            if saved.exists():
                if saved.read_bytes() != candidate.read_bytes():
                    raise ValueError(f'La sauvegarde du mod a changé : {relative}')
            else:
                candidate.replace(saved)
        for relative, binary in updates.items():
            path = _seed_file(source, relative)
            if binary is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                (new_files / relative).replace(path)
        read_artifact(source)
        committed = temporary / 'changes'
        committed.write_bytes(updated_journal)
        committed.replace(journal_path)
    except (OSError, ValueError, KeyError):
        _rollback_seed(source, upgrade, temporary)
        raise
    shutil.rmtree(upgrade)
    return count, True


def prepare_seed_in_place(nup_path, source):
    """Prepare the selected mod. Recover interrupted writes and update old preparations."""
    source = Path(source).resolve()
    with _lock_seed(source), TemporaryDirectory(prefix='.map-trigger-', dir=source) as work:
        temporary = Path(work)
        backup = _seed_file(source, SEED_BACKUP)
        if (backup / 'pending.json').exists():
            _rollback_seed(source, backup, temporary)
        upgrade = _seed_file(backup, 'upgrade')
        if upgrade.exists():
            if (upgrade / 'changes.json').read_bytes() == (backup / 'changes.json').read_bytes():
                shutil.rmtree(upgrade)
            else:
                _rollback_seed(source, upgrade, temporary)
        manifest, tracking = _seed_metadata(source)
        if _is_prepared(tracking):
            if _can_upgrade_preparation(source, tracking):
                return _rebuild_prepared_seed(nup_path, source, backup, temporary, manifest)
            return len(tracking.get('trigger_flags', {})), False
        if backup.exists():
            raise ValueError(f'Un dossier de sauvegarde existe déjà : {backup}')
        known_files = {'manifest.json', 'tracking.json'} | {f'romfs/{name}' for name in manifest['files']}
        changed, count = _prepare_files(nup_path, source, manifest, tracking, skulltulas=True)

        journal = {}
        staged_backup = temporary / 'backup'
        for relative, binary in changed.items():
            path = _seed_file(source, relative)
            had_original = relative in known_files
            if path.exists() != had_original:
                raise ValueError(f'Le dossier du mod a changé ou un fichier existe déjà : {relative}')
            if had_original:
                original = staged_backup / 'originaux' / relative
                original.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, original)
            staged = temporary / 'nouveaux' / relative
            staged.parent.mkdir(parents=True, exist_ok=True)
            staged.write_bytes(binary)
            journal[relative] = (had_original, sha256(binary).hexdigest())
        (staged_backup / 'pending.json').write_text(json.dumps(journal), encoding='utf-8')
        staged_backup.rename(backup)

        try:
            for relative in changed:
                path = _seed_file(source, relative)
                path.parent.mkdir(parents=True, exist_ok=True)
                (temporary / 'nouveaux' / relative).replace(path)
            read_artifact(source)
            (backup / 'pending.json').rename(backup / 'changes.json')
        except (OSError, ValueError, KeyError):
            _rollback_seed(source, backup, temporary)
            raise
        return count, True


def main():
    parser = argparse.ArgumentParser(description='Prototype pour une nouvelle partie avec des indicateurs de déclenchement.')
    parser.add_argument('nup', type=Path)
    parser.add_argument('seed', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--skulltulas', action='store_true',
                        help='Ajoute aussi le suivi expérimental du ramassage pour les Skulltulas.')
    args = parser.parse_args()
    try:
        count = prepare_seed(args.nup, args.seed, args.output, skulltulas=args.skulltulas)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(f'{count} checks instrumentés dans {args.output}. À utiliser avec une nouvelle partie.')


if __name__ == '__main__':
    main()
