"""Round-trip the prototype's two trigger hooks through the actual game formats."""
from hashlib import sha256
from importlib.util import find_spec
from io import BytesIO
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch
import zlib

from map_oot_rando.trigger_seed import (
    SEED_BACKUP, add_event_triggers, add_scrub_triggers, add_world_pickup_trigger, prepare_seed, prepare_seed_in_place,
    fortress_key_collections, prepare_fortress_key_pickups, prepare_world_pickup_resources, prepare_trigger_resources,
    trigger_flag_name,
)


def ainb_node(index, node_type, children=()):
    return {'Node Type': node_type, 'Node Index': index, 'Name': '',
            'GUID': f'00000000-0000-0000-0000-{index:012d}', 'Flags': [], 'Queries': [], 'Attachments': [],
            'Properties': {}, 'Parameters': {'Inputs': {}, 'Outputs': {}}, 'XLink Actions': [],
            'Plugs': {'Child': [{'Node Index': i, 'Name': ''} for i in children]} if children else {}}


def pickup_capacity_graph(filename, collection, canonical, *, minor=False):
    from oot_rando.patching.ap_mailbox import ainb_to_binary
    from oot_rando.patching.repeatable_adapter import ainb_default, stable_guid

    first = ainb_node(0, 'Element_Sequential' if minor else 'Element_BoolSelector', (1,))
    capacity = ainb_node(1, 'Element_BoolSelector')
    if not minor:
        first['GUID'] = stable_guid(collection + '/first-only')
        first['Plugs']['Child'] = [{'Node Index': 4, 'Name': 'True'}, {'Node Index': 1, 'Name': 'False'}]
    capacity.update(GUID=stable_guid(collection + '/guard'), Queries=[2])
    capacity['Plugs']['Child'] = [{'Node Index': 3, 'Name': 'True'}, {'Node Index': 4, 'Name': 'False'}]
    query = ainb_node(2, 'UserDefined')
    query.update(Name='QueryPouchMgrIsEnablePushToPouch', GUID=stable_guid(collection + '/can-add'))
    query['Flags'] = ['Is Query']
    query['Parameters']['Inputs']['String'] = [ainb_default('ActorName', canonical)]
    payout = ainb_node(3, 'Element_Sequential', (5,))
    payout['GUID'] = stable_guid(collection + '/sequence')
    noop, push, saved = (ainb_node(i, 'UserDefined') for i in (4, 5, 6))
    noop['Name'], push['Name'] = 'OneshotDoNothing', 'OneShotPouchContentPushToPouchOwnInEvent'
    saved.update(Name='QueryGetNonStructGameDataBool', Flags=['Is Query'])
    return ainb_to_binary({
        'Version': 0x408, 'Filename': filename, 'Category': 'AI', 'Blackboard ID': 0,
        'Parent Blackboard ID': 0, 'Commands': [{'Name': 'Root', 'Root Node Index': 0,
                                                 'GUID': '00000000-0000-0000-0000-000000000010'}],
        'Nodes': [first, capacity, query, payout, noop, push, saved],
        'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
    })


@unittest.skipUnless(find_spec('oot_rando') and find_spec('evfl') and find_spec('ainb'),
                     'Pinned OotrR and binary format readers are required')
class TriggerSeedTests(unittest.TestCase):
    def test_fortress_uses_distinct_saved_pickup_flags_from_the_matching_cell_scripts(self):
        import zstandard
        from oot_rando.formats import byml_codec as codec
        from oot_rando.game.tracking_metadata import GAMEDATA
        from oot_rando.patching.ap_mailbox import ainb_to_binary
        from oot_rando.patching.soul_adapter import murmur3
        from map_oot_rando.metadata import GERUDO_JAIL_KEY_ACTORS
        from map_oot_rando.save_tracking import collection_diagnostic
        from map_oot_rando.trigger_seed import preparation_status
        from test_save_tracking import write_seed

        def byml(root):
            return codec.dump({'endian': '<', 'version': 7, 'root': root})

        def graph(name):
            node = ainb_node(0, 'UserDefined')
            node['Name'] = 'HoldGameDataGetBoolSimple'
            node['Parameters']['Inputs']['String'] = [{
                'Name': 'GameDataNameBool', 'Default Value': name, 'Node Index': -1,
                'Output Index': 0, 'Flags': ['Uses Default'],
            }]
            return ainb_to_binary({
                'Version': 0x408, 'Filename': 'Cell.logic.module', 'Category': 'Logic',
                'Blackboard ID': 0, 'Parent Blackboard ID': 0, 'Commands': [], 'Nodes': [node],
                'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
            })

        raw, actors, groups, records, checks, expected = {}, [], [], [], {}, {}
        for index, ((actor, placement), ident) in enumerate(GERUDO_JAIL_KEY_ACTORS.items(), 1):
            alternate = 100 + index
            actors.extend([{'Gyaml': actor, 'Hash': codec.U64(placement)},
                           {'Gyaml': actor, 'Hash': codec.U64(alternate), 'Name': f'SmallKeyForEvent_{index:02}'}])
            groups.append({'Logic': f'Logic/Module/Cell/Cell{index}.logic.module.ain',
                           'References': [{'Reference': codec.U64(key)} for key in (placement, alternate)]})
            name = f'IsGet_SmallKey_Fixture{index}'
            raw[f'Logic/Cell{index}.logic.module.ainb'] = graph(name)
            key = murmur3(name)
            records.append({'Hash': codec.U32(key), 'SaveFileIndex': 0, 'DefaultValue': False})
            checks[ident] = {'logic': 'vanilla', 'collection': None}
            expected[ident] = {'type': 'bool', 'hash': str(key)}
        raw['Banc/GerudoFortress/GerudoFortress_Adult_Static.bcett.byml.zs'] = byml({
            'Actors': actors, 'AiGroups': groups,
        })
        raw[GAMEDATA] = byml({'Data': {'Bool': records}})
        self.assertEqual(fortress_key_collections(checks, raw.__getitem__), expected)
        with TemporaryDirectory() as directory:
            source = Path(directory)
            seed_id = write_seed(source)
            manifest_path = source / 'manifest.json'
            manifest = json.loads(manifest_path.read_bytes())
            tracking_path = source / 'tracking.json'
            tracking = json.loads(tracking_path.read_bytes())
            tracking['checks'].update(checks)
            payload = json.dumps(tracking).encode()
            tracking_path.write_bytes(payload)
            manifest['tracking']['sha256'] = sha256(payload).hexdigest()
            checks_path = source / 'checks.json'
            checks_path.write_text(json.dumps({'seed_id': seed_id, 'checks': [
                {'id': ident, 'name': ident, 'region': 'Gerudo Fortress'} for ident in checks
            ]}), encoding='utf-8')
            # The schema already contains the four flags. Preparation should
            # update the catalogue's tracking without rewriting that resource.
            compressor = zstandard.ZstdCompressor()
            encoded = {path: compressor.compress(binary) if path.endswith('.zs') else binary
                       for path, binary in raw.items()}
            data = encoded[GAMEDATA]
            gamedata = source / 'romfs' / GAMEDATA
            gamedata.parent.mkdir()
            gamedata.write_bytes(data)
            manifest['files'][GAMEDATA] = {'size': len(data), 'sha256': sha256(data).hexdigest()}
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            with (patch('oot_rando.formats.inspect_nup.Nup') as nup,
                  patch('oot_rando.formats.inspect_resources.dictionaries', return_value={}),
                  patch('oot_rando.patching.randomize_kokiri.check_supported_game'),
                  patch('oot_rando.game.world_maps.effective_members', return_value={path: path for path in raw})):
                nup.return_value.read.side_effect = encoded.__getitem__
                self.assertEqual(prepare_seed_in_place('fixture.nup', source), (0, True))
            self.assertEqual(preparation_status(checks_path), 'prepared')
            self.assertEqual(prepare_seed_in_place('unused.nup', source), (0, False))
            self.assertEqual(collection_diagnostic(source, seed_id)['counts'], {'native': 4})
            self.assertEqual(gamedata.read_bytes(), data)
        records[3]['DefaultValue'] = True
        raw[GAMEDATA] = byml({'Data': {'Bool': records}})
        self.assertEqual(fortress_key_collections(checks, raw.__getitem__), {})
        records[3]['DefaultValue'] = False
        raw[GAMEDATA] = byml({'Data': {'Bool': records}})
        raw['Logic/Cell4.logic.module.ainb'] = raw['Logic/Cell1.logic.module.ainb']
        self.assertEqual(fortress_key_collections(checks, raw.__getitem__), {})

    def test_pickup_instruments_only_the_command_that_can_grant_the_reward(self):
        import ainb
        from oot_rando.patching.ap_mailbox import ainb_to_binary

        nodes = [ainb_node(0, 'Element_Sequential'), ainb_node(1, 'Element_Sequential', (2,)),
                 ainb_node(2, 'UserDefined')]
        nodes[0]['Flags'] = nodes[1]['Flags'] = ['Is Root Node']
        nodes[2]['Name'] = 'OneShotPouchContentPushToPouchOwnInEvent'
        commands = [{'Name': name, 'Root Node Index': index,
                     'GUID': f'00000000-0000-0000-0000-{index + 20:012d}'}
                    for index, name in enumerate(('Other', 'Pickup'))]
        document = {
            'Version': 0x408, 'Filename': 'Original.root', 'Category': 'AI', 'Blackboard ID': 0,
            'Parent Blackboard ID': 0, 'Commands': commands, 'Nodes': nodes,
            'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
        }
        raw = ainb_to_binary(document)
        patched = ainb.AINB.from_binary(add_world_pickup_trigger(raw, 'Tracked.root', 'RandoMap.test')).as_dict()
        self.assertEqual(patched['Commands'], [commands[0], {**commands[1], 'Root Node Index': 4}])
        self.assertEqual(patched['Nodes'][0], nodes[0])
        self.assertEqual(patched['Nodes'][4]['Plugs']['Child'],
                         [{'Node Index': 3, 'Name': ''}, {'Node Index': 1, 'Name': ''}])
        commands[0]['Root Node Index'] = 1
        self.assertIsNone(add_world_pickup_trigger(ainb_to_binary(document), 'Tracked.root', 'RandoMap.test'))

    def test_native_shop_shelves_track_purchase_per_slot_without_changing_stock(self):
        import ainb
        from oot_rando.formats import byml_codec as codec
        from oot_rando.formats.inspect_resources import sarc
        from oot_rando.patching.ap_mailbox import ainb_to_binary
        from oot_rando.patching.repeatable_adapter import SHOP_AI_MEMBER
        from oot_rando.patching.soul_adapter import RSDB_FILES

        def byml(root):
            return codec.dump({'endian': '<', 'version': 7, 'root': root})

        actor = 'Shop_ArrowBundle_01'
        nodes = [ainb_node(0, 'Element_Simultaneous', (2,)),
                 ainb_node(1, 'Element_Simultaneous', (3,)),
                 ainb_node(2, 'UserDefined'), ainb_node(3, 'UserDefined')]
        nodes[0]['Flags'] = ['Is Root Node']
        nodes[2]['Name'] = 'ExecuteShopItemPutInPouch'
        nodes[3]['Name'] = 'ExecuteASPlay'
        nodes[3]['Properties'] = {'String': [{'Name': 'ASCommand', 'Default Value': 'Rotate_GetDemo', 'Flags': []}]}
        graph = ainb_to_binary({
            'Version': 0x408, 'Filename': 'Shop_Item_Base.root', 'Category': 'AI', 'Blackboard ID': 0,
            'Parent Blackboard ID': 0, 'Commands': [{'Name': 'Root', 'Root Node Index': 0,
                                                      'GUID': '00000000-0000-0000-0000-000000000011'}],
            'Nodes': nodes, 'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
        })
        map_path = 'Banc/Market/Market_Child_Static.bcett.byml.zs'
        shop_path = f'Pack/Actor/{actor}.pack.zs'
        actor_param = f'Actor/{actor}.engine__actor__ActorParam.bgyml'
        info_path = 'AI/Shop.bgyml'
        stock = 'Component/Stock.bgyml'
        seller = {'Gyaml': 'Npc_TestShop', 'Hash': codec.U64(10),
                  'Links': [{'Name': 'ForSale', 'Dst': codec.U64(key)} for key in (11, 12)]}
        shelves = [{'Gyaml': actor, 'Hash': codec.U64(11 + slot), 'Dynamic': {'ShopItemIndex': slot}}
                   for slot in range(3)]
        raw = {
            map_path: byml({'Actors': [seller, *shelves]}),
            shop_path: codec.build_sarc({
                actor_param: byml({'Components': {'AIInfoRef': '?' + info_path, 'Stock': '?' + stock}}),
                info_path: byml({'RootAIRef': 'Work/AI/Root/Shop_Item_Base.root.ain', 'OtherSetting': True}),
                SHOP_AI_MEMBER: graph,
                stock: byml({'Price': 15, 'StockNum': 99}),
            }),
        }
        for path in RSDB_FILES.values():
            raw[path] = byml([{'__RowId': actor}])
        ids = [f'Market#shop#{actor}#{slot}' for slot in range(3)]
        tracking = {'checks': {ident: {'collection': None, 'actor': actor} for ident in ids}}
        changed, templates, flags, _ = prepare_world_pickup_resources(tracking, [map_path], raw.__getitem__)
        self.assertEqual(flags, {ident: trigger_flag_name(ident) for ident in ids[:2]})
        first, *placed = codec.load(changed[map_path])['root']['Actors']
        self.assertEqual(first, seller)
        self.assertEqual(placed[-1], shelves[-1])
        self.assertNotEqual(placed[0]['Gyaml'], placed[1]['Gyaml'])
        for ident, placement in zip(ids, placed[:2]):
            alias = placement['Gyaml']
            path = f'Pack/Actor/{alias}.pack.zs'
            self.assertEqual(templates[path], shop_path)
            clone = sarc(changed[path])
            self.assertEqual(codec.load(clone[stock])['root'], {'Price': 15, 'StockNum': 99})
            self.assertEqual(clone[SHOP_AI_MEMBER], graph)
            modified = ainb.AINB.from_binary(clone[f'AI/{alias}.root.ainb']).as_dict()
            self.assertEqual([node['Plugs']['Child'][-1]['Node Index'] for node in modified['Nodes'][:2]], [4, 4])
            setter = modified['Nodes'][4]
            self.assertEqual(setter['Name'], 'OneShotSetNonStructGameDataBool')
            self.assertEqual(setter['Parameters']['Inputs']['String'][0]['Default Value'], flags[ident])
        variant = {**shelves[0], 'Hash': codec.U64(14),
                   'Presence': {'FlagName': 'Story', 'IsNegation': True}}
        shelves[0]['Presence'] = {'FlagName': 'Story', 'IsNegation': False}
        seller['Links'].append({'Name': 'ForSale', 'Dst': codec.U64(14)})
        raw[map_path] = byml({'Actors': [seller, *shelves, variant]})
        changed, _, flags, _ = prepare_world_pickup_resources(tracking, [map_path], raw.__getitem__)
        merged = codec.load(changed[map_path])['root']['Actors']
        self.assertEqual(merged[1]['Gyaml'], merged[-1]['Gyaml'])
        self.assertIn(ids[0], flags)
        variant['Presence']['IsNegation'] = False
        raw[map_path] = byml({'Actors': [seller, *shelves, variant]})
        self.assertNotIn(ids[0], prepare_world_pickup_resources(tracking, [map_path], raw.__getitem__)[2])

        from oot_rando.patching.qol_patches import KOKIRI_SHOP_FLAG, KOKIRI_SHOP_MAPS, open_kokiri_shop
        from oot_rando.patching.soul_adapter import murmur3

        kokiri = KOKIRI_SHOP_MAPS[0]
        marker = 'RandoSeed.fixture'
        kokiri_slots = {3: 'Shop_DekuNutBundle_02', 4: 'Shop_DekuSeedBundle_01',
                        6: 'Shop_Weapon_Shield_Deku', 7: 'Shop_DekuStick'}
        originals, short_stock, kokiri_checks = [], [], {}
        for slot, item in kokiri_slots.items():
            ids = {'Gyaml': item, 'Dynamic': {'ShopItemIndex': slot}}
            originals.append({**ids, 'Hash': codec.U64(20 + slot),
                              'Presence': {'FlagName': KOKIRI_SHOP_FLAG, 'IsNegation': False}})
            short_stock.append({**ids, 'Hash': codec.U64(30 + slot),
                                'Presence': {'FlagName': KOKIRI_SHOP_FLAG, 'IsNegation': True}})
            raw[f'Pack/Actor/{item}.pack.zs'] = codec.build_sarc({
                f'Actor/{item}.engine__actor__ActorParam.bgyml': sarc(raw[shop_path])[actor_param],
                info_path: byml({'RootAIRef': 'Work/AI/Root/Shop_Item_Base.root.ain'}),
                SHOP_AI_MEMBER: graph,
                stock: byml({'Price': 15, 'StockNum': 99}),
            })
            kokiri_checks[f'KokiriForest#shop#{item}#{slot}'] = {'actor': item}
        for path in RSDB_FILES.values():
            raw[path] = byml([{'__RowId': item} for item in kokiri_slots.values()])
        full_seller = {**seller, 'Gyaml': 'Npc_Kokiri_001_Shop_Child',
                       'Links': [{'Name': 'ForSale', 'Dst': shelf['Hash']} for shelf in originals]}
        short_seller = {**seller, 'Gyaml': 'Npc_Kokiri_001_Shop_Child_ShortStock', 'Hash': codec.U64(15),
                        'Presence': short_stock[0]['Presence'],
                        'Links': [{'Name': 'ForSale', 'Dst': shelf['Hash']} for shelf in short_stock]}
        raw[kokiri], _ = open_kokiri_shop(byml({'Actors': [full_seller, *originals, short_seller, *short_stock]}),
                                         marker)
        metadata = {'seed_marker': str(murmur3(marker)), 'checks': kokiri_checks}
        changed, _, flags, _ = prepare_world_pickup_resources(metadata, [kokiri], raw.__getitem__)
        self.assertEqual(flags, {ident: trigger_flag_name(ident) for ident in kokiri_checks})
        by_hash = {placement['Hash']: placement for placement in codec.load(changed[kokiri])['root']['Actors']}
        active_actors = {by_hash[shelf['Hash']]['Gyaml'] for shelf in originals}
        self.assertEqual(len(active_actors), len(kokiri_slots))
        self.assertTrue(all(actor.startswith('Shop_Map_') for actor in active_actors))
        for shelf in short_stock:
            hidden = by_hash[shelf['Hash']]
            self.assertEqual(hidden['Gyaml'], shelf['Gyaml'])
            self.assertEqual(hidden['Presence'], {'FlagName': marker, 'IsNegation': True})
        metadata['seed_marker'] = '0'
        self.assertEqual(prepare_world_pickup_resources(metadata, [kokiri], raw.__getitem__)[2], {})

    def test_placed_consumable_records_contact_before_capacity_check(self):
        import ainb
        from oot_rando.formats import byml_codec as codec
        from oot_rando.formats.inspect_resources import sarc
        from oot_rando.game.tracking_metadata import GAMEDATA
        from oot_rando.patching.soul_adapter import murmur3

        ident = 'HyruleField#letter#474136620438465634'
        digest = sha256(ident.encode()).hexdigest()[:16]
        actor, filename = 'Obj_RandoOnce_' + digest, f'RandoOnce_{digest}.event.root'
        collection = 'Rando.Check.' + digest
        trigger = trigger_flag_name(ident)
        pack_path, member = f'Pack/Actor/{actor}.pack.zs', f'AI/{filename}.ainb'
        pouch_path = 'Component/PouchContentParam/Pickup.bgyml'

        def byml(root):
            return codec.dump({'endian': '<', 'version': 7, 'root': root})

        for canonical in ('TBox_Rupee_Green', 'Item_BombBundle_Small', 'TBox_ArrowBundle_Medium',
                          'TBox_DekuNutBundle', 'TBox_DekuSeedBundle', 'Item_DekuStickBundle_Small',
                          'Item_BombchuBundle_Small', 'Obj_Heart', 'Tbox_MagicJar_Large', 'Item_ScrubBusinessSeed'):
            with self.subTest(canonical=canonical):
                graph = pickup_capacity_graph(filename, collection, canonical)
                original = ainb.AINB.from_binary(graph).as_dict()
                pack = {
                    f'Actor/{actor}.engine__actor__ActorParam.bgyml': byml({'Components': {
                        'PouchContentRef': '?' + pouch_path,
                    }}),
                    pouch_path: byml({'PlayGetEventManyTimes': True, 'IsPlayGetEventPouchMax': True}),
                    member: graph,
                }
                raw = {pack_path: codec.build_sarc(pack), GAMEDATA: byml({
                    'Data': {'Bool': [{'Hash': codec.U32(murmur3(collection)), 'DefaultValue': False,
                                       'ResetTypeValue': 8, 'SaveFileIndex': 0}]},
                    'MetaData': {'AllDataSaveSize': 16, 'AllDataSaveOffset': 16,
                                 'SaveDataSize': [16], 'SaveDataOffsetPos': [16]},
                })}
                tracking = {
                    'checks': {ident: {'collection': {'type': 'bool', 'hash': str(murmur3(collection))}}},
                    'repeatables': [{'id': ident, 'kind': 'placed', 'actor': actor, 'event_filename': filename,
                                     'canonical': canonical, 'flag': collection, 'flag_hash': murmur3(collection)}],
                }
                resources, flags = prepare_trigger_resources({'files': dict.fromkeys(raw)}, tracking, raw.__getitem__)
                self.assertEqual(flags, {ident: murmur3(trigger)})
                changed = sarc(resources[pack_path])
                self.assertEqual(changed[pouch_path], pack[pouch_path])
                patched = ainb.AINB.from_binary(changed[member]).as_dict()
                nodes = patched['Nodes']
                self.assertEqual(patched['Commands'], original['Commands'])
                self.assertEqual(nodes[1:6], original['Nodes'][1:6])
                wrapper = nodes[nodes[0]['Plugs']['Child'][1]['Node Index']]
                flag_step, original_guard = [nodes[child['Node Index']] for child in wrapper['Plugs']['Child']]
                self.assertEqual(flag_step['Parameters']['Inputs']['String'][0]['Default Value'], trigger)
                self.assertIs(original_guard, nodes[1])
                self.assertEqual(nodes[original_guard['Plugs']['Child'][1]['Node Index']]['Name'], 'OneshotDoNothing')

    def test_scrub_purchase_records_only_yes_with_enough_rupees(self):
        from evfl.common import Argument
        from evfl.container import Container
        from evfl.entry_point import EntryPoint
        from evfl.event import Event, SubFlowEvent
        from evfl.evfl import EventFlow
        from evfl.flowchart import Flowchart
        from evfl.util import make_index
        from oot_rando.formats.evfl_tools import case_target, parse_flow
        from oot_rando.game.extra_sources import SCRUB_GIFTS
        from oot_rando.patching.soul_adapter import murmur3
        from oot_rando.patching.story_fixes import _Chart

        flow = EventFlow()
        flow.name = 'Enemy_Scrub_Business_Common'
        flow.flowchart = chart = Flowchart()
        chart.name = flow.name
        entry_name = 'SimpleShopSub_Scrub_Business_OneTime'
        checks = {}
        for location, _, variants, native in SCRUB_GIFTS:
            checks['scrub#' + location] = {'collection': {'type': 'bool', 'hash': str(murmur3(native))}}
            for name, actor, price in variants:
                call = Event()
                call.name, call.data = name, SubFlowEvent()
                call.data.res_flowchart_name, call.data.entry_point_name = '', entry_name
                call.data.params = Container()
                call.data.params.data = dict(ActorName='SameReward', LookActorName=actor, Price=price,
                                             Enemy_Scrub_Business='Fixture', SellerMessageId='Fixture')
                chart.events.append(call)
        gift = Event()
        gift.name, gift.data = 'Event4', SubFlowEvent()
        gift.data.res_flowchart_name, gift.data.entry_point_name = 'Dm_SY_GetInEvent', 'GetInEvent_NotTurn_2DShop'
        gift.data.params = Container()
        gift.data.params.data = {'ActorName': Argument('ActorName')}
        chart.events.append(gift)
        old = BytesIO()
        flow.write(old)

        editor = _Chart(old.getvalue())
        collected = editor.set_bool('Event406', 'NativeCollected', True, None)
        editor.events['Event4'].data.nxt = make_index(collected)
        declined = editor.set_bool('Event158', 'Cancelled', True, None)
        poor = editor.set_bool('Event296', 'TooPoor', True, None)
        funds = editor.switch('Event288', 'EventQueryHasRuppe', {'Value': Argument('Price')},
                              editor.events['Event4'], poor, actor='PouchSystemActor')
        accepted = editor.set_bool('Event20', 'Accepted', True, funds)
        choice = editor.switch('Event147', 'EventQueryTalkChoice2', {}, accepted, declined, actor='GameSystemActor')
        choice.data.params = None
        editor.expected[choice.name] = None
        start = editor.set_bool('Event300', 'Offered', True, choice)
        entry = EntryPoint(entry_name)
        entry.main_event = make_index(start)
        editor.chart.entry_points.append(entry)
        raw, _ = editor.write()
        patched, flags, registered = add_scrub_triggers(raw, checks)
        self.assertEqual(set(flags), set(checks))
        self.assertEqual(registered, set(flags.values()))
        events = {event.name: event for event in parse_flow(patched).flowchart.events}
        self.assertEqual(case_target(events['Event147'], 1).name, 'Event158')
        self.assertEqual(case_target(events['Event288'], 1).name, 'Event296')
        self.assertIs(case_target(events['Event288'], 0), events['Event4'])
        trigger = events['Event4'].data.nxt.v
        param = trigger.data.params.data['GameDataName']
        self.assertIsInstance(param, Argument)
        self.assertIs(trigger.data.nxt.v, events['Event406'])
        for location, _, variants, _ in SCRUB_GIFTS:
            for name, _, _ in variants:
                self.assertEqual(events[name].data.params.data[param], flags['scrub#' + location])

        editor = _Chart(raw)
        editor.events['Event147'].data.cases[1] = make_index(editor.events['Event20'])
        invalid, _ = editor.write()
        self.assertEqual(add_scrub_triggers(invalid, checks), (invalid, {}, set()))

    def test_bowling_marks_each_check_only_when_its_reward_is_reached(self):
        from evfl.container import Container
        from evfl.entry_point import EntryPoint
        from evfl.event import Event, SubFlowEvent
        from evfl.evfl import EventFlow
        from evfl.flowchart import Flowchart
        from evfl.util import make_index
        from oot_rando.formats.evfl_tools import parse_flow
        from oot_rando.patching.event_patch import add_collection_markers
        from oot_rando.patching.story_fixes import _Chart

        flow = EventFlow()
        flow.name = 'MiniGame_BombchuBowling'
        flow.flowchart = chart = Flowchart()
        chart.name = flow.name
        prizes = {}
        for name in ('Event309', 'Event304', 'Event306', 'Event143', 'Loss'):
            item = Event()
            item.name, item.data = name, SubFlowEvent()
            item.data.res_flowchart_name, item.data.entry_point_name = 'GetPouchContent', 'GetPouchContentByActorName'
            item.data.params = Container()
            item.data.params.data = {'ActorName': 'Fixture'}
            chart.events.append(item)
            prizes[name] = item
        for name, target in (('Win', 'Event309'), ('Lose', 'Loss')):
            entry = EntryPoint(name)
            entry.main_event = make_index(prizes[target])
            chart.entry_points.append(entry)
        for bag in ('Event304', 'Event306'):
            prizes[bag].data.nxt = make_index(prizes['Event143'])
        stream = BytesIO()
        flow.write(stream)

        editor = _Chart(stream.getvalue())
        events = editor.events
        choice = editor.switch('Event76', 'EventQueryIsGameDataBool',
                               {'GameDataName': 'FixtureLargeBag', 'Index': -1},
                               events['Event304'], events['Event306'])
        events['Event309'].data.nxt = make_index(choice)
        raw, _ = editor.write()
        native = {'Event304': 'BagCollected', 'Event306': 'BagCollected', 'Event143': 'HeartCollected'}
        raw, hooks = add_collection_markers(raw, native)
        requested = [(hook, hook['flag'] + 'Trigger') for hook in hooks]
        patched, added = add_event_triggers(raw, requested)
        self.assertEqual(added, {'BagCollectedTrigger', 'HeartCollectedTrigger'})
        chart = parse_flow(patched).flowchart
        entries = {entry.name: entry.main_event.v for entry in chart.entry_points}
        self.assertEqual(entries['Lose'].name, 'Loss')
        self.assertEqual(entries['Win'].name, 'Event309')
        by_name = {event.name: event for event in chart.events}
        bag = by_name['Event76'].data.cases[0].v
        self.assertEqual(bag.name, 'Event304')
        self.assertEqual(bag.data.nxt.v.data.params.data['GameDataName'], 'BagCollectedTrigger')
        after_bag = bag.data.nxt.v.data.nxt.v
        self.assertEqual(after_bag.data.params.data['GameDataName'], 'BagCollected')
        self.assertEqual(after_bag.data.nxt.v.name, 'Event143')
        self.assertEqual(after_bag.data.nxt.v.data.nxt.v.data.params.data['GameDataName'], 'HeartCollectedTrigger')

    def test_fairy_reward_keeps_ootrr_song_display_and_collection(self):
        from evfl.container import Container
        from evfl.entry_point import EntryPoint
        from evfl.event import Event, SubFlowEvent
        from evfl.evfl import EventFlow
        from evfl.flowchart import Flowchart
        from evfl.util import make_index
        from oot_rando.formats.evfl_tools import parse_flow
        from oot_rando.patching.event_patch import add_collection_markers
        from oot_rando.patching.progressive import add_converter_calls
        from oot_rando.patching.song_adapter import patch_flow

        ident = 'fairy#ZF Great Fairy Reward'
        native_flag = 'RandoCheck.a94180032dd00924.' + ident
        trigger_flag = trigger_flag_name(ident)
        actor = 'Item_Melody_WaterSerenade'
        flow = EventFlow()
        flow.name = 'Dm_FairyFountain_Frore'
        flow.flowchart = chart = Flowchart()
        chart.name = flow.name
        reward = Event()
        reward.name, reward.data = 'Event174', SubFlowEvent()
        reward.data.res_flowchart_name, reward.data.entry_point_name = 'Dm_SY_GetInEvent', 'GetInEvent'
        reward.data.params = Container()
        reward.data.params.data = {'ActorName': actor}
        chart.events.append(reward)
        entry = EntryPoint('Main')
        entry.main_event = make_index(reward)
        chart.entry_points.append(entry)
        stream = BytesIO()
        flow.write(stream)
        marked, hooks = add_collection_markers(stream.getvalue(), {reward.name: native_flag})
        displayed = patch_flow(marked, {'text_get': [(reward.name, actor, True)]})
        converted = add_converter_calls(displayed, [reward.name], flow.name)

        for raw, expected in ((displayed, ['RandoTextGet_Event174']),
                              (converted, ['RandoProgAfter_Event174', 'RandoTextGet_Event174'])):
            with self.subTest(chain=expected):
                patched, added = add_event_triggers(raw, [(hooks[0], trigger_flag)])
                self.assertEqual(added, {trigger_flag})
                before = parse_flow(raw).flowchart
                after = parse_flow(patched).flowchart
                self.assertEqual([event.name for event in after.events[:-1]],
                                 [event.name for event in before.events])
                event = after.entry_points[0].main_event.v
                self.assertEqual(event.name, 'Event174')
                for name in expected:
                    event = event.data.nxt.v
                    self.assertEqual(event.name, name)
                receipt = event.data.nxt.v
                self.assertEqual(receipt.data.params.data['GameDataName'], trigger_flag)
                self.assertEqual(receipt.data.nxt.v.data.params.data['GameDataName'], native_flag)

        unexpected = parse_flow(displayed)
        unexpected.flowchart.events[0].data.nxt.v.data.entry_point_name = 'OtherSubflow'
        stream = BytesIO()
        unexpected.write(stream)
        raw = stream.getvalue()
        self.assertEqual(add_event_triggers(raw, [(hooks[0], trigger_flag)]), (raw, set()))

    def test_private_drop_and_event_get_independent_saved_flags(self):
        import ainb
        from evfl.actor import Actor
        from evfl.common import ActorIdentifier, StringHolder
        from evfl.container import Container
        from evfl.entry_point import EntryPoint
        from evfl.event import ActionEvent, Event
        from evfl.evfl import EventFlow
        from evfl.flowchart import Flowchart
        from evfl.util import make_index, make_rindex
        from oot_rando.formats import byml_codec
        from oot_rando.formats.inspect_resources import sarc
        from oot_rando.game.tracking_metadata import GAMEDATA
        from oot_rando.patching.ap_mailbox import ainb_to_binary
        from oot_rando.patching.repeatable_adapter import LARGE_GET_TYPE, stable_guid
        from oot_rando.formats.evfl_tools import parse_flow
        from oot_rando.patching.event_patch import add_collection_markers
        from oot_rando.patching.soul_adapter import murmur3

        tree = 'KokiriForest#trees#77'
        song = 'song#Song from Saria'
        key = sha256(tree.encode()).hexdigest()[:16]
        actor = 'Obj_RandoOnce_' + key
        filename = f'RandoOnce_{key}.event.root'
        member = f'AI/{filename}.ainb'
        pouch_path = 'Component/PouchContentParam/Tree.bgyml'
        canonical = 'TBox_Rupee_Green'
        pack_path = f'Pack/Actor/{actor}.pack.zs'
        root = f'AI/{actor}.root.ainb'
        event_path = 'Event/EventFlow/Fixture.bfevfl.zs'
        tree_collection = 'Rando.Check.' + key
        song_collection = f'RandoCheck.fixture.{song}'

        mark = ainb_node(2, 'Element_BoolSelector')
        mark['GUID'] = stable_guid(tree_collection + '/drop-mark-if-room')
        drop = ainb_to_binary({
            'Version': 0x408, 'Filename': actor + '.root', 'Category': 'AI', 'Blackboard ID': 0,
            'Parent Blackboard ID': 0, 'Commands': [{'Name': 'Root', 'Root Node Index': 0,
                                                     'GUID': '00000000-0000-0000-0000-000000000010'}],
            'Nodes': [ainb_node(0, 'Element_Simultaneous', (1,)),
                      ainb_node(1, 'Element_Sequential', (2, 3)), mark, ainb_node(3, 'Element_Sequential')],
            'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
        })

        flow = EventFlow()
        flow.name = 'Fixture'
        flow.flowchart = chart = Flowchart()
        chart.name = flow.name
        giver = Actor()
        giver.identifier = ActorIdentifier('PouchSystemActor')
        giver.actions.append(StringHolder('EventTriggerAddOrRemovePouchContent'))
        giver.params = Container()
        giver.params.data = {'Fixture': True}
        chart.actors.append(giver)
        payout = Event()
        payout.name, payout.data = 'EventReward', ActionEvent()
        payout.data.actor = make_rindex(giver)
        payout.data.actor_action = make_rindex(giver.actions[0])
        chart.events.append(payout)
        entry = EntryPoint('Main')
        entry.main_event = make_index(payout)
        chart.entry_points.append(entry)
        stream = BytesIO()
        flow.write(stream)
        marked, markers = add_collection_markers(stream.getvalue(), {payout.name: song_collection})

        flags = [tree_collection, song_collection]
        raw = {
            event_path: marked,
            pack_path: byml_codec.build_sarc({
                root: drop, 'keep.bin': b'unchanged',
                member: pickup_capacity_graph(filename, tree_collection, canonical, minor=True),
                pouch_path: byml_codec.dump({'endian': '<', 'version': 7, 'root': {
                    'PlayGetEventManyTimes': False, 'IsPlayGetEventPouchMax': True,
                }}),
                f'Actor/{actor}.engine__actor__ActorParam.bgyml': byml_codec.dump({
                    'endian': '<', 'version': 7, 'root': {'Components': {'PouchContentRef': '?' + pouch_path}},
                }),
            }),
            GAMEDATA: byml_codec.dump({'endian': '<', 'version': 7, 'root': {
                'Data': {'Bool': [{'Hash': byml_codec.U32(murmur3(flag)), 'DefaultValue': False,
                                  'ResetTypeValue': 8, 'SaveFileIndex': 0} for flag in flags]},
                'MetaData': {'AllDataSaveSize': 16, 'AllDataSaveOffset': 16,
                             'SaveDataSize': [16], 'SaveDataOffsetPos': [16]},
            }}),
        }
        tracking = {
            'checks': {
                tree: {'collection': {'type': 'bool', 'hash': str(murmur3(tree_collection))}},
                song: {'collection': {'type': 'bool', 'hash': str(murmur3(song_collection))}},
                'unrelated': {'collection': None},
            },
            'repeatables': [{'id': tree, 'actor': actor, 'kind': 'pickup', 'flag_hash': murmur3(tree_collection),
                             'flag': tree_collection, 'event_filename': filename, 'canonical': canonical}],
            'event_markers': {event_path: markers},
        }
        resources, triggers = prepare_trigger_resources({'files': dict.fromkeys(raw)}, tracking, raw.__getitem__)
        self.assertEqual(triggers, {ident: murmur3(trigger_flag_name(ident)) for ident in (tree, song)})
        data = byml_codec.load(resources[GAMEDATA])['root']
        self.assertEqual(data['MetaData']['AllDataSaveSize'], 32)
        self.assertEqual({int(row['Hash']) for row in data['Data']['Bool']},
                         {murmur3(flag) for flag in flags} | set(triggers.values()))
        self.assertTrue(all(row['DefaultValue'] is False for row in data['Data']['Bool']))

        pack = sarc(resources[pack_path])
        self.assertEqual(pack['keep.bin'], b'unchanged')
        ai = ainb.AINB.from_binary(pack[root]).as_dict()
        children = ai['Nodes'][1]['Plugs']['Child']
        self.assertEqual([plug['Node Index'] for plug in children], [3])
        self.assertFalse(any(node['Name'] == 'OneShotSetNonStructGameDataBool' for node in ai['Nodes']))
        pouch = byml_codec.load(pack[pouch_path])['root']
        self.assertTrue(pouch['PlayGetEventManyTimes'])
        self.assertEqual(pouch['GetType'], LARGE_GET_TYPE)
        nodes = ainb.AINB.from_binary(pack[member]).as_dict()['Nodes']
        first_only = nodes[nodes[0]['Plugs']['Child'][0]['Node Index']]
        wrapper = nodes[first_only['Plugs']['Child'][1]['Node Index']]
        setter = nodes[wrapper['Plugs']['Child'][0]['Node Index']]
        self.assertEqual(setter['Parameters']['Inputs']['String'][0]['Default Value'], trigger_flag_name(tree))

        tracking['repeatables'][0]['keep_when_full'] = False
        resources, triggers = prepare_trigger_resources({'files': dict.fromkeys(raw)}, tracking, raw.__getitem__)
        pack = sarc(resources[pack_path])
        self.assertEqual(pack[root], drop)
        nodes = ainb.AINB.from_binary(pack[member]).as_dict()['Nodes']
        wrapper = nodes[nodes[0]['Plugs']['Child'][0]['Node Index']]
        setter = nodes[wrapper['Plugs']['Child'][0]['Node Index']]
        self.assertEqual(setter['Parameters']['Inputs']['String'][0]['Default Value'], trigger_flag_name(tree))

        chart = parse_flow(resources[event_path]).flowchart
        first = chart.entry_points[0].main_event.v
        self.assertEqual(first.name, 'EventReward')
        receipt = first.data.nxt.v
        self.assertEqual(receipt.data.params.data['GameDataName'], trigger_flag_name(song))
        self.assertEqual(receipt.data.nxt.v.data.params.data['GameDataName'], song_collection)

        import zstandard
        from oot_rando.formats.save_file import load_snapshot
        from oot_rando.randomizer.artifact import read_artifact
        from map_oot_rando.save_tracking import SaveConnection
        from map_oot_rando.state import StateStore
        from test_save_tracking import write_save, write_seed

        with TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / 'original'
            source.mkdir()
            seed_id = write_seed(source, generator_version='0.12.18')
            manifest = json.loads((source / 'manifest.json').read_bytes())
            original_tracking = json.loads((source / 'tracking.json').read_bytes())
            original_tracking.update(tracking)
            payload = json.dumps(original_tracking).encode()
            (source / 'tracking.json').write_bytes(payload)
            catalogue = {'seed_id': seed_id, 'checks': [dict(id=ident, name=ident, region='Kokiri Forest')
                                                        for ident in (tree, song)]}
            (source / 'checks.json').write_text(json.dumps(catalogue), encoding='utf-8')
            manifest['tracking']['sha256'] = sha256(payload).hexdigest()
            compressor = zstandard.ZstdCompressor()
            for path, binary in raw.items():
                data = compressor.compress(binary)
                file = source / 'romfs' / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
                manifest['files'][path] = {'size': len(data), 'sha256': sha256(data).hexdigest()}
            (source / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')

            output = folder / 'prepared'
            with (patch('oot_rando.formats.inspect_nup.Nup'),
                  patch('oot_rando.formats.inspect_resources.dictionaries', return_value={})):
                self.assertEqual(prepare_seed(folder / 'fixture.nup', source, output), 2)
            self.assertEqual((source / 'tracking.json').read_bytes(), payload)
            self.assertEqual(read_artifact(output)[0]['seed_id'], seed_id)
            save = folder / 'progress.sav'
            write_save(save, flags=tuple(sorted(triggers.values())))
            reader = Mock()
            session = SaveConnection(output, save, StateStore(seed_id, (tree, song)), manual_dir=folder / 'manual',
                                     live_factory=lambda: reader)
            update = session.refresh()
            self.assertEqual(set(update.states.values()), {'completed'})
            self.assertTrue(all(row['source'] == 'instrumented_trigger' and row['reward'] == ''
                                for row in update.rows.values()))
            wallet = {912: 99}
            write_save(save, integers=tuple(wallet.items()))
            self.assertEqual(set(session.refresh().states.values()), {'unknown'})
            reader.snapshot.return_value = dict(bool={100: True, murmur3(tree_collection): True}, int=wallet,
                                                bool64_complete=False, sha256='tree-spawned')
            self.assertEqual(session.refresh(live=True).states[tree], 'unknown')
            pickup_flag = murmur3(setter['Parameters']['Inputs']['String'][0]['Default Value'])
            reader.snapshot.return_value = dict(bool={100: True, pickup_flag: True}, int=wallet,
                                                bool64_complete=False, sha256='tree-picked-up')
            pickup = session.refresh(live=True)
            self.assertEqual(pickup.states, {tree: 'completed', song: 'unknown'})
            self.assertFalse(pickup.rows[tree]['reward'])
            self.assertEqual(load_snapshot(save)['int'], wallet)
            write_save(save, flags=(pickup_flag,), integers=tuple(wallet.items()))
            saved = session.refresh()
            self.assertEqual(saved.mode, 'save')
            self.assertEqual(saved.states, {tree: 'completed', song: 'unknown'})
            self.assertEqual(load_snapshot(save)['int'], wallet)
            reopened = SaveConnection(output, save, StateStore(seed_id, (tree, song)), manual_dir=folder / 'manual')
            self.assertEqual(reopened.refresh().states, saved.states)

    def test_shared_skulltula_drops_are_isolated_in_the_mod_and_tracker(self):
        import ainb
        import zstandard
        from oot_rando.catalog.traps import trap_actor, trap_item
        from oot_rando.formats import byml_codec as codec
        from oot_rando.formats.inspect_resources import sarc
        from oot_rando.game.item_forms import form_actor
        from oot_rando.game.resource_allocations import allocation
        from oot_rando.game.tracking_metadata import GAMEDATA
        from oot_rando.patching.ap_mailbox import ainb_to_binary
        from oot_rando.patching.randomize_kokiri import RESTBL
        from oot_rando.patching.repeatable_adapter import ACTOR_DROP_TYPE, EVENT_MEMBER, EVENT_PACK, LARGE_GET_TYPE
        from oot_rando.patching.soul_adapter import RSDB_FILES, murmur3
        from oot_rando.randomizer.artifact import read_artifact

        from map_oot_rando.save_tracking import SaveConnection
        from map_oot_rando.state import StateStore
        from test_save_tracking import write_save, write_seed

        def byml(root):
            return codec.dump({'endian': '<', 'version': 7, 'root': root})

        first, second, token = ('KokiriForest#gs#' + str(key) for key in (71, 72, 73))
        trap = trap_item('Bow')
        reward, native = form_actor(trap_actor(trap), 'world', skulltula_drop=True), 'Obj_Token_Gold'
        tracking = {'checks': {ident: {'collection': {'type': 'bool64', 'hash': ident.rsplit('#', 1)[1]},
                                       'reward': item, 'actor': actor}
                               for ident, actor, item in ((first, reward, trap),
                                                          (second, reward, trap),
                                                          (token, native, 'Gold Skulltula Token'))},
                    'known_bool64': ['71', '72', '73', '75']}
        ground = 'KokiriForest#free#75'
        tracking['checks'][ground] = {'collection': {'type': 'bool64', 'hash': '75'},
                                       'reward': trap, 'actor': reward}
        first_map = 'Banc/KokiriForest/KokiriForest_Child_Static.bcett.byml.zs'
        second_map = 'Banc/KokiriForest/KokiriForest_Adult_Static.bcett.byml.zs'
        third_map = 'Banc/KokiriForest/KokiriForest_Adult_Dynamic.bcett.byml.zs'
        spider = {'Gyaml': 'Enemy_Skulltula_Gold', 'Hash': codec.U64(71),
                  'Dynamic': {'Drop__DropActor': reward, 'Enemy_Skulltula_Gold_Nocturnal': True}}
        other = {'Gyaml': reward, 'Hash': codec.U64(74)}
        native_spider = {'Gyaml': spider['Gyaml'], 'Hash': codec.U64(73)}
        root = ainb_node(0, 'Element_Sequential', (1,))
        push = ainb_node(1, 'UserDefined')
        push['Name'] = 'OneShotPouchContentPushToPouchOwnInEvent'
        root['Flags'] = ['Is Root Node']
        graph = ainb_to_binary({
            'Version': 0x408, 'Filename': 'Token.root', 'Category': 'AI', 'Blackboard ID': 0,
            'Parent Blackboard ID': 0, 'Commands': [{'Name': 'Root', 'Root Node Index': 0,
                                                     'GUID': '00000000-0000-0000-0000-000000000010'}],
            'Nodes': [root, push], 'Replacement Table': [], 'Modules': [], 'Has Section 0x6C': True,
        })
        raw = {
            first_map: byml({'Actors': [spider, {**spider, 'Hash': codec.U64(72)}, other, {**other, 'Hash': codec.U64(75)}]}),
            second_map: byml({'Actors': [spider]}),
            third_map: byml({'Actors': [native_spider]}),
            EVENT_PACK: codec.build_sarc({EVENT_MEMBER: graph}),
            GAMEDATA: byml({'Data': {'Bool': [{'Hash': codec.U32(100), 'DefaultValue': False,
                                              'ResetTypeValue': 8, 'SaveFileIndex': 0}]}, 'MetaData': {
                'AllDataSaveSize': 16, 'AllDataSaveOffset': 16, 'SaveDataSize': [16], 'SaveDataOffsetPos': [16],
            }}),
        }
        heart = 'Obj_Heart'
        for actor in (reward, native, heart):
            raw[f'Pack/Actor/{actor}.pack.zs'] = codec.build_sarc({
                f'Actor/{actor}.engine__actor__ActorParam.bgyml': byml({'Components': {
                    'AIInfoRef': '?AI/Token.bgyml', 'PouchContentRef': '?Component/Reward.bgyml',
                }}),
                'AI/Token.bgyml': byml({'RootAIRef': 'Work/AI/Root/Token.root.ain', 'OtherSetting': True}),
                'Component/Reward.bgyml': byml({'PouchActor': 'unchanged'}),
            })
        for table, path in RSDB_FILES.items():
            actors = (reward,) if table == 'PouchActorInfo' else tuple(sorted((reward, native, heart)))
            raw[path] = byml([{'__RowId': actor, 'Unchanged': actor} for actor in actors])
        allocations = sorted(zlib.crc32(path.removesuffix('.zs').encode()) for path in raw)
        raw[RESTBL] = b'RESTBL' + struct.pack('<IIII', 1, 160, len(allocations), 0) + b''.join(
            struct.pack('<II', key, 4096) for key in allocations)
        maps = (first_map, second_map, third_map)
        _, _, partial, _ = prepare_world_pickup_resources(tracking, maps[:2], raw.__getitem__)
        self.assertEqual(set(partial), {first, second, ground})
        _, _, placed_only, _ = prepare_world_pickup_resources(tracking, maps, raw.__getitem__, skulltulas=False)
        self.assertEqual(set(placed_only), {ground})
        wrong = dict(raw)
        wrong[first_map] = byml({'Actors': [{**spider, 'Dynamic': {'Drop__DropActor': native}}]})
        _, _, partial, _ = prepare_world_pickup_resources(tracking, maps, wrong.__getitem__)
        self.assertEqual(set(partial), {token})

        stock_id = 'KokiriForest#bushes#76'
        stock_tracking = {'checks': {stock_id: {'collection': None, 'logic': 'junk', 'actor': heart}}}
        bush = {'Gyaml': 'Obj_Plant_Grass_A_01_Respawn', 'Hash': codec.U64(76),
                'Dynamic': {'Drop__DropActor': heart}}
        stock_raw = {**raw, first_map: byml({'Actors': [bush]})}
        changed, templates, flags, _ = prepare_world_pickup_resources(
            stock_tracking, maps, stock_raw.__getitem__, skulltulas=False)
        self.assertEqual(flags, {stock_id: trigger_flag_name(stock_id)})
        [clone_path] = templates
        clone_actor = Path(clone_path).name.removesuffix('.pack.zs')
        [rewritten_bush] = codec.load(changed[first_map])['root']['Actors']
        self.assertEqual(rewritten_bush, {**bush, 'Dynamic': {'Drop__DropActor': clone_actor}})
        pack = sarc(changed[clone_path])
        pouch = next(value for path, value in pack.items() if path.startswith('Component/PouchContentParam/'))
        self.assertEqual(codec.load(pouch)['root'], {
            'PouchActor': 'unchanged', 'GetType': LARGE_GET_TYPE,
            'PlayGetEventManyTimes': True, 'IsPlayGetEventPouchMax': True,
        })
        stock_raw[first_map] = byml({'Actors': [{**bush, 'Dynamic': {
            'Drop__DropActor': heart, 'Drop__DropTable': 'VariableDrop',
        }}]})
        self.assertFalse(prepare_world_pickup_resources(stock_tracking, maps, stock_raw.__getitem__)[2])
        stock_raw[first_map] = byml({'Actors': [bush, bush]})
        self.assertFalse(prepare_world_pickup_resources(stock_tracking, maps, stock_raw.__getitem__)[2])

        pot = 'Obj_Pot_A_03'
        blue = 'Obj_Rupee_Blue'
        pot_ids = (10493525405478862270, 2045413023280716382)
        pot_checks = {f'DodongoCavern#pots#{key}': {'collection': None, 'logic': 'junk', 'actor': blue}
                      for key in pot_ids}
        pot_map = 'Banc/DodongoCavern/DodongoCavern_Dynamic.bcett.byml.zs'
        pot_path = f'Pack/Actor/{pot}.pack.zs'
        drop_path = 'Component/DropParam/Pot.bgyml'
        heart_table = 'Drop/DropTable/Heart.bgyml'
        sub_table = 'Drop/DropSubTable/Heart.bgyml'
        base_heart = 'Drop/DropSubTable/BaseHeart.bgyml'
        heart_drop = {'DropActorName': '', 'Type': codec.U32(1872319531), 'DropProbability': 100,
                      'DropCreateCount': codec.U32(1), 'IsReplace': True}
        drops = {'Drop__DropTable': 'DropTable_Obj_Heart', 'Drop__DropActor': blue,
                 'DefaultDungeonRoomIndex': 5}
        pots = [{'Gyaml': pot, 'Hash': codec.U64(key), 'Dynamic': drops} for key in pot_ids]
        pot_pack = {f'Actor/{pot}.engine__actor__ActorParam.bgyml': byml({'Components': {'DropRef': '?' + drop_path}}),
                    drop_path: byml({'$parent': '?Component/DropParam/BasePot.bgyml'}),
                    'Component/DropParam/BasePot.bgyml': byml({'DropTableResourceList': ['?' + heart_table]}),
                    heart_table: byml({'DropTableName': 'DropTable_Obj_Heart', 'SubTableList': ['?' + sub_table]}),
                    sub_table: byml({'$parent': '?' + base_heart}),
                    'AI/Pot.root.ainb': b'original pot behavior'}
        blue_pack = sarc(raw['Pack/Actor/Obj_Heart.pack.zs'])
        blue_pack[f'Actor/{blue}.engine__actor__ActorParam.bgyml'] = blue_pack.pop(
            'Actor/Obj_Heart.engine__actor__ActorParam.bgyml')
        pot_raw = {**raw, pot_map: byml({'Actors': pots}), pot_path: codec.build_sarc(pot_pack),
                   base_heart + '.zs': byml({'Items': [heart_drop]}),
                   f'Pack/Actor/{blue}.pack.zs': codec.build_sarc(blue_pack)}
        for path in RSDB_FILES.values():
            pot_raw[path] = byml([*codec.load(raw[path])['root'], {'__RowId': pot}, {'__RowId': blue}])
        changed, templates, flags, _ = prepare_world_pickup_resources(
            {'checks': pot_checks}, (pot_map,), pot_raw.__getitem__)
        self.assertEqual(flags, {ident: trigger_flag_name(ident) for ident in pot_checks})
        self.assertEqual(len(templates), 6)
        self.assertNotIn(base_heart + '.zs', changed)
        placements = codec.load(changed[pot_map])['root']['Actors']
        for ident, placement in zip(pot_checks, placements):
            alias = placement['Gyaml']
            self.assertEqual(placement['Dynamic']['Drop__DropTable'], drops['Drop__DropTable'])
            self.assertEqual(placement['Dynamic']['DefaultDungeonRoomIndex'], 5)
            clone = sarc(changed[f'Pack/Actor/{alias}.pack.zs'])
            self.assertEqual(clone['AI/Pot.root.ainb'], pot_pack['AI/Pot.root.ainb'])
            self.assertNotIn(base_heart, clone)
            aliased_drop, = (codec.load(value)['root']['Items'][0] for path, value in clone.items()
                             if path.startswith(f'Drop/DropSubTable/{alias}_'))
            heart_actor = Path(aliased_drop['DropActorName']).name.split('.')[0]
            self.assertEqual(aliased_drop, {**heart_drop, 'Type': ACTOR_DROP_TYPE, 'DropActorName':
                                           f'Work/Actor/{heart_actor}.engine__actor__ActorParam.gyml'})
            for reward_alias in (heart_actor, placement['Dynamic']['Drop__DropActor']):
                reward_pack = sarc(changed[f'Pack/Actor/{reward_alias}.pack.zs'])
                event = ainb.AINB.from_binary(reward_pack[f'AI/{reward_alias}.event.root.ainb']).as_dict()
                setter = next(node for node in event['Nodes'] if node['Name'] == 'OneShotSetNonStructGameDataBool')
                self.assertEqual(setter['Parameters']['Inputs']['String'][0]['Default Value'], flags[ident])
        explicit_heart = {**heart_drop, 'Type': codec.U32(ACTOR_DROP_TYPE),
                          'DropActorName': 'Work/Actor/Obj_Heart.engine__actor__ActorParam.gyml'}
        pot_raw[base_heart + '.zs'] = byml({'Items': [explicit_heart]})
        self.assertEqual(prepare_world_pickup_resources({'checks': pot_checks}, (pot_map,), pot_raw.__getitem__)[:3],
                         (changed, templates, flags))
        pot_pack[sub_table] = byml({'Items': [{**heart_drop, 'Type': codec.U32(832898412)}]})
        pot_raw[pot_path] = codec.build_sarc(pot_pack)
        self.assertEqual(prepare_world_pickup_resources({'checks': pot_checks}, (pot_map,), pot_raw.__getitem__),
                         ({}, {}, {}, {}))

        key_ident = 'ap#Hideout 1 Torch Jail Gerudo Key'
        key_actor = 'Obj_Dungeon_SmallKey_GerudoFortress_01'
        key_path = f'Pack/Actor/{key_actor}.pack.zs'
        key_member = 'AI/JailKey.event.root.ainb'
        key_performer = 'Component/KeyPerformer.bgyml'
        key_pack = {
            f'Actor/{key_actor}.engine__actor__ActorParam.bgyml':
                byml({'Components': {'EventPerformerRef': '?' + key_performer}}),
            key_performer: byml({'UseEventUniqueAin': True,
                                 'EventUniqueAin': 'Work/AI/Root/Event/JailKey.event.root.ain'}),
            key_member: graph,
            'AI/NativeKey.root.ainb': b'preserve native behavior',
        }
        key_checks = {key_ident: {'collection': None, 'logic': 'vanilla'}}
        skipped = {}
        self.assertEqual(prepare_fortress_key_pickups(key_checks, {}.__getitem__, skipped=skipped), ({}, {}))
        self.assertEqual(skipped[key_ident], {'actor': key_actor, 'reason': 'missing_key_actor'})
        changed, flags = prepare_fortress_key_pickups(
            key_checks, {key_path: codec.build_sarc(key_pack)}.__getitem__)
        self.assertEqual(flags, {key_ident: trigger_flag_name(key_ident)})
        patched = sarc(changed[key_path])
        self.assertEqual({k: v for k, v in patched.items() if k != key_member},
                         {k: v for k, v in key_pack.items() if k != key_member})
        pickup = ainb.AINB.from_binary(patched[key_member]).as_dict()
        self.assertEqual(pickup['Filename'], 'Token.root')
        self.assertEqual(pickup['Nodes'][-1]['Plugs']['Child'],
                         [{'Node Index': 2, 'Name': ''}, {'Node Index': 0, 'Name': ''}])

        with TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / 'original'
            source.mkdir()
            seed_id = write_seed(source, app_version='0.8.5+fixture')
            manifest = json.loads((source / 'manifest.json').read_bytes())
            original_tracking = json.loads((source / 'tracking.json').read_bytes())
            original_tracking.update(tracking)
            payload = json.dumps(original_tracking).encode()
            (source / 'tracking.json').write_bytes(payload)
            catalogue = {'seed_id': seed_id, 'checks': [dict(id=ident, name=ident, region='Kokiri Forest')
                                                        for ident in (first, second, token, ground)]}
            (source / 'checks.json').write_text(json.dumps(catalogue), encoding='utf-8')
            manifest['tracking']['sha256'] = sha256(payload).hexdigest()
            compressor = zstandard.ZstdCompressor()
            stock = {}
            for path, binary in raw.items():
                data = compressor.compress(binary)
                if path in (third_map, EVENT_PACK) or native in path:
                    stock[path] = data
                    continue
                file = source / 'romfs' / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
                manifest['files'][path] = {'size': len(data), 'sha256': sha256(data).hexdigest()}
            (source / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            output = folder / 'prepared'
            original_map = (source / 'romfs' / first_map).read_bytes()
            original_manifest = (source / 'manifest.json').read_bytes()
            backup = source / SEED_BACKUP
            with (patch('oot_rando.formats.inspect_nup.Nup') as nup,
                  patch('oot_rando.formats.inspect_resources.dictionaries', return_value={}),
                  patch('oot_rando.patching.randomize_kokiri.check_supported_game'),
                  patch('oot_rando.game.world_maps.effective_members', return_value={key: key for key in stock})):
                nup.return_value.read.side_effect = stock.__getitem__
                nup_path = folder / 'fixture.nup'
                self.assertEqual(prepare_seed(nup_path, source, output, skulltulas=True), 4)
                native_path = f'Pack/Actor/{native}.pack.zs'
                native_pack = sarc(raw[native_path])
                graph_document = ainb.AINB.from_binary(graph).as_dict()
                graph_document['Nodes'][1]['Name'] = 'DifferentPickupAction'
                native_pack[EVENT_MEMBER] = ainb_to_binary(graph_document)
                with patch.dict(stock, {native_path: compressor.compress(codec.build_sarc(native_pack))}):
                    partial_output = folder / 'partial'
                    self.assertEqual(prepare_seed(nup_path, source, partial_output, skulltulas=True), 3)
                partial_tracking = json.loads((partial_output / 'tracking.json').read_bytes())
                self.assertEqual(set(partial_tracking['trigger_flags']), {first, second, ground})
                self.assertEqual(partial_tracking['pickup_preparation_skipped'],
                                 {token: {'actor': native, 'reason': 'unsupported_pickup_graph'}})
                self.assertNotIn(third_map, read_artifact(partial_output)[0]['files'])
                self.assertEqual((source / 'tracking.json').read_bytes(), payload)
                self.assertFalse((source / 'romfs' / third_map).exists())

                verifier = 'oot_rando.randomizer.artifact.read_artifact'
                with patch(verifier, side_effect=[read_artifact(source), ValueError('validation refusée')]):
                    with self.assertRaisesRegex(ValueError, 'validation refusée'):
                        prepare_seed_in_place(nup_path, source)
                self.assertFalse(backup.exists())
                self.assertEqual((source / 'romfs' / first_map).read_bytes(), original_map)
                self.assertEqual((source / 'manifest.json').read_bytes(), original_manifest)
                self.assertFalse((source / 'romfs' / third_map).exists())
                read_artifact(source)

                with patch(verifier, side_effect=[read_artifact(source), KeyboardInterrupt]):
                    with self.assertRaises(KeyboardInterrupt):
                        prepare_seed_in_place(nup_path, source)
                self.assertTrue((backup / 'pending.json').is_file())

                from map_oot_rando import trigger_seed

                build = trigger_seed._prepare_files
                obsolete = 'romfs/legacy-fixture.bin'

                def old_build(*args, **kwargs):
                    changed, count = build(*args, **kwargs)
                    changed[obsolete] = b'legacy resource'
                    old = json.loads(changed['manifest.json'])
                    old['files'][obsolete.removeprefix('romfs/')] = {
                        'size': len(changed[obsolete]), 'sha256': sha256(changed[obsolete]).hexdigest(),
                    }
                    changed['manifest.json'] = json.dumps(old).encode()
                    return changed, count

                with (patch.object(trigger_seed, 'PREPARATION_REVISION', 0),
                      patch.object(trigger_seed, '_prepare_files', side_effect=old_build)):
                    self.assertEqual(prepare_seed_in_place(nup_path, source), (4, True))
                self.assertTrue((source / obsolete).exists())
                old_tracking = (source / 'tracking.json').read_bytes()
                old_journal = (backup / 'changes.json').read_bytes()
                self.assertEqual(json.loads(old_tracking)['preparation_revision'], 0)
                self.assertEqual(trigger_seed.preparation_status(source / 'checks.json'), 'upgradable')

                def validate_upgrade(directory):
                    revision = json.loads((directory / 'tracking.json').read_bytes()).get('preparation_revision')
                    if directory.resolve() == source.resolve() and revision == trigger_seed.PREPARATION_REVISION:
                        raise KeyboardInterrupt
                    return read_artifact(directory)

                with patch(verifier, side_effect=validate_upgrade):
                    with self.assertRaises(KeyboardInterrupt):
                        prepare_seed_in_place(nup_path, source)
                self.assertTrue((backup / 'upgrade' / 'pending.json').is_file())
                self.assertEqual(trigger_seed.preparation_status(source / 'checks.json'), 'interrupted')
                self.assertFalse((source / obsolete).exists())
                self.assertEqual((backup / 'changes.json').read_bytes(), old_journal)

                # Recovery runs before a new preparation starts. A failure here
                # leaves the previous version of the mod available on disk.
                with patch.object(trigger_seed, '_prepare_files', side_effect=ValueError('new build failed')):
                    with self.assertRaisesRegex(ValueError, 'new build failed'):
                        prepare_seed_in_place(nup_path, source)
                self.assertEqual((source / 'tracking.json').read_bytes(), old_tracking)
                self.assertEqual((source / obsolete).read_bytes(), b'legacy resource')
                self.assertFalse((backup / 'upgrade').exists())
                saved_map = backup / 'originaux' / 'romfs' / first_map
                saved_map.write_bytes(b'damaged original')
                with self.assertRaisesRegex(ValueError, 'Modified or incomplete resource'):
                    prepare_seed_in_place(nup_path, source)
                self.assertEqual((source / 'tracking.json').read_bytes(), old_tracking)
                self.assertEqual((source / obsolete).read_bytes(), b'legacy resource')
                saved_map.write_bytes(original_map)
                self.assertEqual(prepare_seed_in_place(nup_path, source), (4, True))
                self.assertEqual(trigger_seed.preparation_status(source / 'checks.json'), 'prepared')
                self.assertFalse((source / obsolete).exists())
            self.assertEqual(prepare_seed_in_place('unused.nup', source), (4, False))
            self.assertTrue((backup / 'changes.json').is_file())
            self.assertEqual((backup / 'originaux' / 'tracking.json').read_bytes(), payload)
            self.assertEqual((backup / 'originaux' / 'manifest.json').read_bytes(), original_manifest)
            self.assertEqual((backup / 'originaux' / 'romfs' / first_map).read_bytes(), original_map)
            self.assertFalse((backup / 'originaux' / 'romfs' / third_map).exists())
            self.assertFalse((backup / 'originaux' / 'checks.json').exists())
            self.assertEqual(read_artifact(source), read_artifact(output))
            self.assertEqual(read_artifact(output)[0]['seed_id'], seed_id)

            def prepared(path):
                return zstandard.ZstdDecompressor().decompress((output / 'romfs' / path).read_bytes())

            def actors(path):
                return codec.load(prepared(path))['root']['Actors']

            record = json.loads((output / 'tracking.json').read_bytes())
            flags = {ident: murmur3(trigger_flag_name(ident)) for ident in (first, second, token, ground)}
            self.assertEqual(record['trigger_flags'], flags)
            self.assertEqual(record['checks'], tracking['checks'])
            self.assertEqual(actors(first_map)[2], other)
            self.assertTrue(actors(first_map)[0]['Dynamic']['Enemy_Skulltula_Gold_Nocturnal'])
            name = 'Drop__DropActor'
            aliases = [entry['Dynamic'][name] for entry in (*actors(first_map)[:2], *actors(third_map))]
            self.assertEqual(actors(second_map)[0]['Dynamic'][name], aliases[0])
            aliases.append(actors(first_map)[3]['Gyaml'])
            self.assertEqual(len(set(aliases)), 4)

            for ident, alias in zip((first, second, token, ground), aliases):
                path = f'Pack/Actor/{alias}.pack.zs'
                files = sarc(prepared(path))
                self.assertLessEqual(len(alias), 25)
                member = f'AI/{alias}.event.root.ainb'
                self.assertGreater(allocation(prepared(RESTBL), member), len(files[member]))
                self.assertGreater(allocation(prepared(RESTBL), path), len(prepared(path)))
                script = ainb.AINB.from_binary(files[member]).as_dict()
                nodes = script['Nodes']
                wrapper = nodes[script['Commands'][0]['Root Node Index']]
                setter, original = (nodes[child['Node Index']] for child in wrapper['Plugs']['Child'])
                self.assertEqual(setter['Parameters']['Inputs']['String'][0]['Default Value'], trigger_flag_name(ident))
                self.assertEqual(original, {**root, 'Flags': []})
                self.assertEqual(files['Component/Reward.bgyml'], byml({'PouchActor': 'unchanged'}))
                actor_param = codec.load(files[f'Actor/{alias}.engine__actor__ActorParam.bgyml'])['root']['Components']
                self.assertEqual(actor_param['AIInfoRef'], '?AI/Token.bgyml')
                event_details = codec.load(files[actor_param['EventPerformerRef'][1:]])['root']
                self.assertEqual(event_details['EventUniqueAin'], f'Work/AI/Root/Event/{alias}.event.root.ain')
                pouch = codec.load(files[actor_param['PouchContentRef'][1:]])['root']
                self.assertTrue(pouch['IsPlayGetEventPouchMax'])
                self.assertEqual(pouch['PouchActor'], 'unchanged')
                row = next(row for row in codec.load(prepared(RSDB_FILES['ActorInfo']))['root']
                           if row['__RowId'] == alias)
                self.assertEqual(row['Unchanged'], tracking['checks'][ident]['actor'])

            save = folder / 'progress.sav'
            write_save(save, flags=(flags[first],))
            reader = Mock()
            session = SaveConnection(output, save, StateStore(seed_id, flags), manual_dir=folder / 'manual',
                                     live_factory=lambda: reader)
            update = session.refresh()
            self.assertEqual(update.states, {first: 'completed', second: 'unknown', token: 'unknown', ground: 'unknown'})
            self.assertEqual(update.rows[first]['source'], 'instrumented_trigger')
            self.assertEqual(update.rows[first]['reward'], '')
            reader.snapshot.return_value = dict(bool={100: True, flags[second]: True},
                                                bool64_complete=False, sha256='second-skulltula-drop')
            live = session.refresh(live=True)
            self.assertEqual(live.states[second], 'completed')
            self.assertEqual(live.states[token], 'unknown')
