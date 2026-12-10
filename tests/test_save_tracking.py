"""Exercise the pinned tracker on a minimal synthetic seed and binary save."""
import hashlib
from importlib.util import find_spec
import json
from pathlib import Path
import struct
import tempfile
import unittest

from map_oot_rando.save_tracking import (
    LEGACY_WORLD_FINGERPRINT, OOTRR_085_WORLD_FINGERPRINT, OOTRR_087_WORLD_FINGERPRINT,
    SaveConnection, apply_save_update, collection_diagnostic, kakariko_variant,
)
from map_oot_rando.state import StateStore


class VillageVariantTests(unittest.TestCase):
    def test_partial_inventory_and_original_story_state(self):
        keys = (1, 2, 3)
        self.assertIsNone(kakariko_variant({1: True, 2: True}, keys, 4, True))
        self.assertFalse(kakariko_variant({1: True, 2: True, 3: False}, keys, 4, True))
        self.assertTrue(kakariko_variant({1: True, 2: True, 3: True}, keys, 4, True))
        self.assertIsNone(kakariko_variant({1: True, 2: True, 3: True}, keys, 4, False))
        self.assertTrue(kakariko_variant({4: True}, keys, 4, False))


def write_seed(root, *, legacy_world=False, app_version=None, generator_version=None, open_forest=False, source_rewards=None,
               songs=None, castle_skip=False, world_fingerprint=None):
    from oot_rando.patching.randomize_kokiri import BUILD, TITLE
    from oot_rando.randomizer.randomizer_core import (
        ADAPTER_VERSION, GENERATOR_VERSION, Settings, settings_identity,
    )

    from oot_rando.logic.world import World
    from oot_rando.patching.soul_adapter import murmur3

    settings = Settings('Synthetic Kokiri test')
    generator = generator_version or ('0.12.8' if legacy_world else GENERATOR_VERSION)
    seed_id = settings_identity(settings, generator, ADAPTER_VERSION)
    chest = 'ap#KF Kokiri Sword Chest'
    impa = 'ap#Kak Impas House Freestanding PoH'
    checks = [{'id': ident, 'name': ident, 'region': 'Kokiri Forest'} for ident in ('test', chest, impa)]
    tracking = dict(schema_version=1, seed_id=seed_id, seed_marker='100', inventory=[{'item': 'Bomb Bag', 'hash': '101'}],
                    logic_world_sha256=world_fingerprint or (
                        LEGACY_WORLD_FINGERPRINT if legacy_world else World().fingerprint()),
                    logic={'settings': {'open_forest': 'open'} if open_forest else {}, 'exits': [], 'virtual': {},
                           'locations': {'KF Kokiri Sword Chest': ['Bomb Bag']}},
                    known_bool64=['42'], checks={'test': {
                        'collection': {'type': 'bool64', 'hash': '42'}, 'reward': 'Test item'}, chest: {}, impa: {}})
    if source_rewards:
        tracking['repeatables'] = []
        for ident, (key, canonical, actor) in source_rewards.items():
            checks.append({'id': ident, 'name': ident, 'region': 'Kokiri Forest'})
            flag = key + 1000
            tracking['known_bool64'].append(str(key))
            tracking['checks'][ident] = {'collection': {'type': 'bool', 'hash': str(flag)}, 'reward': canonical}
            if actor:
                tracking['repeatables'].append({'id': ident, 'kind': 'pickup', 'canonical': canonical,
                                                'flag_hash': flag, 'variants': [{'source': actor}]})
    if songs:
        tracking['event_markers'] = {}
        for ident, event in songs.items():
            checks.append({'id': ident, 'name': ident, 'region': 'Kokiri Forest'})
            flag = f'RandoCheck.synthetic.{ident}'
            tracking['checks'][ident] = {'collection': {'type': 'bool', 'hash': str(murmur3(flag))},
                                         'reward': 'Test song reward'}
            tracking['event_markers'][f'Event/EventFlow/{event}.bfevfl.zs'] = [{'flag': flag}]
    payload = json.dumps(tracking).encode()
    data = b'synthetic resource'
    manifest = dict(schema_version=1, title_id=TITLE, build_id=BUILD, seed_id=seed_id,
                    settings=settings.to_dict(), generator_version=generator, app_version=app_version,
                    adapter_version=ADAPTER_VERSION,
                    tracking={'sha256': hashlib.sha256(payload).hexdigest()},
                    files={'fixture': {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}})
    if castle_skip:
        manifest['skips'] = {'story_fixes': {'child_castle_start': ['RandoCastleSkip_0']}}
    (root / 'romfs').mkdir()
    (root / 'romfs' / 'fixture').write_bytes(data)
    (root / 'checks.json').write_text(json.dumps({'seed_id': seed_id, 'checks': checks}), encoding='utf-8')
    (root / 'tracking.json').write_bytes(payload)
    (root / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    return seed_id


def write_save(path, *, linked=True, collected=False, bombs=False, child=None, broken=(), flags=(), integers=()):
    from oot_rando.formats.save_file import FORMAT_VERSION, MAGIC, PROGRESS_TYPE_HASH

    from oot_rando.tracker.live_memory import SEQUENCE_IS_CHILDHOOD

    end = 32 + 8 * (36 + (child is not None) + len(flags) + len(integers))
    header = struct.pack('<III', MAGIC, FORMAT_VERSION, end) + bytes(20)
    table = struct.pack('<IIIIII', 0, 0, 100, int(linked), 101, int(bombs))
    if child is not None:
        table += struct.pack('<II', SEQUENCE_IS_CHILDHOOD, int(child))
    table += b''.join(struct.pack('<II', key, 1) for key in flags)
    table += struct.pack('<IIII', 0, 1, 0, 2)
    table += b''.join(struct.pack('<Ii', key, value) for key, value in integers)
    table += b''.join(struct.pack('<II', 0, section) for section in range(3, 33))
    table += struct.pack('<II', PROGRESS_TYPE_HASH, end)
    sparse = struct.pack('<Q', 42) if collected else b''
    sparse += b''.join(struct.pack('<Q', key) for key in broken)
    path.write_bytes(header + table + sparse + bytes(8))


@unittest.skipUnless(find_spec('oot_rando'), 'Pinned OotrR sources not on PYTHONPATH')
class SaveTrackingTests(unittest.TestCase):
    def test_catalogue_alias_shares_only_automatic_collection_and_crater_token_requires_known_flag(self):
        alias = 'ap#Gerudo Training Ground Near Scarecrow Chest'
        chest = 'GerudoTrainingGround#9911316961118170383'
        maze_key = 'ap#Gerudo Training Ground Freestanding Key'
        maze_chest = 'GerudoTrainingGround#1883068192328530224'
        bean = 'ap#DMC GS Bean Patch'
        crate = 'ap#DMC GS Crate'
        bean_flag, crate_flag = 6397182598322965076, 18219295034534354574
        ids = (alias, chest, maze_key, maze_chest, bean, crate)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            store = StateStore(write_seed(folder, source_rewards={
                chest: (70, 'Test item', None), maze_chest: (71, 'Other item', None),
            }), ids)
            catalogue = json.loads((folder / 'checks.json').read_bytes())
            tracking = json.loads((folder / 'tracking.json').read_bytes())
            manifest = json.loads((folder / 'manifest.json').read_bytes())
            for ident in (alias, maze_key, bean, crate):
                catalogue['checks'].append({'id': ident, 'name': ident, 'region': 'Test'})
                tracking['checks'][ident] = {'collection': None}
            tracking['known_bool64'].append(str(bean_flag))
            payload = json.dumps(tracking).encode()
            manifest['tracking']['sha256'] = hashlib.sha256(payload).hexdigest()
            (folder / 'tracking.json').write_bytes(payload)
            (folder / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
            (folder / 'checks.json').write_text(json.dumps(catalogue), encoding='utf-8')

            report = collection_diagnostic(folder, store.seed_id)
            self.assertEqual(report['checks'][alias], {'signal': 'shared', 'check': chest})
            self.assertEqual(report['checks'][maze_key], {'signal': 'shared', 'check': maze_chest})
            self.assertEqual(report['checks'][bean], {'signal': 'native'})
            self.assertEqual(report['checks'][crate], {'signal': 'none'})
            self.assertEqual(sum(report['counts'].values()), len(catalogue['checks']))
            self.assertEqual(collection_diagnostic(folder, 'unrelated'), {'status': 'unavailable'})
            save = folder / 'progress.sav'
            write_save(save)
            connection = SaveConnection(folder, save, store, manual_dir=folder / 'manual')
            update = connection.refresh(manual_changes=((chest, True),))
            self.assertEqual(update.rows[chest]['source'], 'manual')
            self.assertFalse(update.rows[alias]['completed'])
            self.assertFalse(update.rows[bean]['completed'])

            write_save(save, broken=(bean_flag, crate_flag), flags=(1070,))
            update = connection.refresh(manual_changes=((chest, False),))
            self.assertEqual(update.rows[chest]['reward'], 'Test item')
            self.assertEqual(update.rows[alias]['source'], 'save')
            self.assertTrue(update.rows[alias]['completed'])
            self.assertFalse(update.rows[maze_key]['completed'])
            self.assertEqual(update.rows[alias]['reward'], '')
            self.assertFalse(update.rows[alias]['untracked'])
            self.assertTrue(update.rows[bean]['observed'])
            self.assertFalse(update.rows[crate]['completed'])
            self.assertTrue(update.rows[crate]['untracked'])

            write_save(save, flags=(1071,))
            update = connection.refresh()
            self.assertFalse(update.rows[alias]['completed'])
            self.assertTrue(update.rows[maze_key]['completed'])
            self.assertEqual(update.rows[maze_key]['reward'], '')
            self.assertFalse(update.rows[bean]['completed'])

    def test_only_pickup_or_chest_opening_confirms_collection(self):
        from unittest.mock import Mock

        sources = {
            70: ('rocks#70', 'TBox_Rupee_Green', 'Obj_BrokenRock_A_01'),
            71: ('pots#71', 'Item_BombBundle_Small', 'Obj_Pot_A_02'),
            72: ('crates#72', 'TBox_ArrowBundle_Medium', 'Obj_BrokenBox_A_01'),
            73: ('bushes#73', 'TBox_DekuNutBundle', 'Obj_Plant_Grass_A_01'),
            74: ('pots#74', 'Item_BombBag_Small', 'Obj_Pot_A_02'),
            75: ('rocks#75', 'Obj_Heart_Piece', 'Obj_BrokenRock_A_02'),
            76: ('76', 'TBox_Rupee_Blue', None),
            77: ('trees#77', 'TBox_Rupee_Green', 'Obj_Tree_A_01'),
            78: ('beehives#78', 'TBox_Rupee_Green', 'Obj_Kokiri_Beehive_A_01'),
        }
        ids = {key: f'KokiriForest#{row[0]}' for key, row in sources.items()}
        rewards = {ids[key]: (key, canonical, actor) for key, (_, canonical, actor) in sources.items()}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            store = StateStore(write_seed(folder, source_rewards=rewards), ids.values())
            write_save(save, broken=(70, 71, 72, 73, 74, 75, 77, 78), flags=(1073, 1074, 1076, 1077))
            before = save.read_bytes()
            reader = Mock()
            connection = SaveConnection(folder, save, store, live_factory=lambda: reader)
            update = connection.refresh()
            self.assertEqual({key for key, ident in ids.items() if update.states[ident] == 'completed'},
                             {74, 76})
            self.assertTrue(update.rows[ids[70]]['source_destroyed'])
            self.assertFalse(update.rows[ids[70]]['observed'])
            self.assertEqual(update.rows[ids[70]]['reward'], '')
            self.assertTrue(update.rows[ids[73]]['untracked'])
            self.assertFalse(update.rows[ids[73]]['observed'])
            self.assertFalse(update.rows[ids[77]]['observed'])
            self.assertFalse(update.rows[ids[77]].get('source_destroyed', False))
            self.assertEqual(update.rows[ids[76]]['source'], 'save')
            self.assertEqual(update.rows[ids[74]]['source'], 'save')
            self.assertEqual(update.rows[ids[74]]['reward'], 'Item_BombBag_Small')
            self.assertTrue(update.rows[ids[75]]['manual_confirmation'])
            reader.snapshot.return_value = dict(bool={100: True}, bool64_complete=False, sha256='partial')
            self.assertTrue(connection.refresh(live=True).rows[ids[70]]['source_destroyed'])
            self.assertEqual(save.read_bytes(), before)
            write_save(save)
            self.assertEqual(connection.refresh().states[ids[70]], 'unknown')
            reader.snapshot.return_value = dict(bool={100: True}, bool64={70: True},
                                                bool64_complete=True, sha256='broken-live')
            update = connection.refresh(live=True)
            self.assertEqual(update.states[ids[70]], 'unknown')
            self.assertTrue(update.rows[ids[70]]['source_destroyed'])
            reader.snapshot.return_value['bool'] = {100: False}
            self.assertEqual(connection.refresh(live=True).states[ids[70]], 'unknown')
            write_save(save, linked=False, broken=(70,))
            self.assertTrue(connection.refresh().reset)

    def test_prepared_drop_waits_for_pickup_even_with_a_native_break_flag(self):
        from oot_rando.patching.soul_adapter import murmur3
        from map_oot_rando.trigger_seed import trigger_flag_name

        ident = 'KokiriForest#rocks#70'
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            seed_id = write_seed(folder, source_rewards={ident: (70, 'TBox_Rupee_Green', 'Obj_BrokenRock_A_01')})
            tracking_path = folder / 'tracking.json'
            manifest_path = folder / 'manifest.json'
            trigger = murmur3(trigger_flag_name(ident))
            tracking = json.loads(tracking_path.read_bytes())
            tracking['trigger_flags'] = {ident: trigger}
            manifest = json.loads(manifest_path.read_bytes())
            for prepared in (False, True):
                with self.subTest(pickup_triggers=prepared):
                    if prepared:
                        tracking['pickup_triggers'] = True
                    payload = json.dumps(tracking).encode()
                    tracking_path.write_bytes(payload)
                    manifest['tracking']['sha256'] = hashlib.sha256(payload).hexdigest()
                    manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
                    write_save(save, broken=(70,), flags=(1070,))
                    session = SaveConnection(folder, save, StateStore(seed_id, (ident,)), manual_dir=folder / 'manual')
                    self.assertEqual(session.refresh().states[ident], 'unknown')
                    report = collection_diagnostic(folder, seed_id)
                    row = {'signal': 'prepared_mod' if prepared else 'none', 'source_destruction_signal': True}
                    if not prepared:
                        row['reason'] = 'native_flag_can_be_set_at_spawn'
                    self.assertEqual(report['checks'][ident], row)
                    write_save(save, broken=(70,), flags=(1070, trigger))
                    update = session.refresh()
                    self.assertEqual(update.states[ident], 'completed' if prepared else 'unknown')
                    self.assertEqual(update.rows[ident]['source'], 'instrumented_trigger' if prepared else '')
                    self.assertEqual(update.rows[ident]['reward'], '')

    def test_gifts_use_receipt_flags_and_ignore_preset_story_flags_and_legacy_triggers(self):
        from unittest.mock import Mock
        from oot_rando.patching.soul_adapter import murmur3
        from map_oot_rando.trigger_seed import trigger_flag_name

        impa = 'song#Song from Impa'
        malon = 'song#Song from Malon'
        fairy = 'fairy#ZF Great Fairy Reward'
        songs = {impa: 'Dm_MelodyGet_Zelda', malon: 'Dm_MelodyGet_Epona', fairy: 'Dm_FairyFountain_Frore'}
        early_flags = tuple(murmur3(name) for name in
                            ('HavePlayedEvent.Dm_MelodyGet_Zelda', 'HavePlayedEvent.Dm_MelodyGet_Epona',
                             'RandoGreatFairy_Frore'))
        for castle_skip in (False, True):
            with self.subTest(castle_skip=castle_skip), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                save = folder / 'progress.sav'
                seed_id = write_seed(folder, songs=songs, castle_skip=castle_skip)
                tracking_path = folder / 'tracking.json'
                manifest_path = folder / 'manifest.json'
                tracking = json.loads(tracking_path.read_bytes())
                manifest = json.loads(manifest_path.read_bytes())
                legacy = murmur3(trigger_flag_name(fairy))
                tracking['trigger_flags'] = {fairy: legacy}
                payload = json.dumps(tracking).encode()
                tracking_path.write_bytes(payload)
                manifest['tracking']['sha256'] = hashlib.sha256(payload).hexdigest()
                manifest.setdefault('skips', {}).setdefault('story_fixes', {})['great_fairy_frore'] = {
                    'flow': 'Event/EventFlow/Dm_FairyFountain_Frore.bfevfl.zs',
                    'before': 'Event174', 'flag': 'RandoGreatFairy_Frore',
                }
                manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
                reader = Mock()
                session = SaveConnection(folder, save, StateStore(seed_id, songs), live_factory=lambda: reader)
                write_save(save, flags=(*early_flags, legacy))
                update = session.refresh()
                self.assertEqual(set(update.states.values()), {'unknown'})
                native = murmur3(f'RandoCheck.synthetic.{malon}')
                reader.snapshot.return_value = dict(bool={100: True, native: True},
                                                    bool64_complete=False, sha256='song-received')
                update = session.refresh(live=True)
                self.assertEqual(update.states[malon], 'completed')
                self.assertEqual(update.rows[malon]['source'], 'save')
                self.assertEqual(update.rows[malon]['reward'], 'Test song reward')
                self.assertEqual(update.states[fairy], 'unknown')
                self.assertEqual(session.refresh().states[malon], 'unknown')

    def test_preserves_logic_versions_independent_of_the_app_release(self):
        from oot_rando.logic.world import World

        ident = 'ap#KF Kokiri Sword Chest'
        runtime_fingerprint = World().fingerprint()
        for fingerprint, generator in ((LEGACY_WORLD_FINGERPRINT, '0.12.8'),
                                       (OOTRR_085_WORLD_FINGERPRINT, '0.12.23'),
                                       (OOTRR_087_WORLD_FINGERPRINT, '0.12.26'),
                                       (runtime_fingerprint, None)):
            with self.subTest(fingerprint=fingerprint), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                save = folder / 'progress.sav'
                store = StateStore(write_seed(folder, world_fingerprint=fingerprint,
                                              generator_version=generator, app_version='0.8.99'), [ident])
                write_save(save)
                session = SaveConnection(folder, save, store, manual_dir=folder / 'manual')
                self.assertEqual(session.refresh().states[ident], 'blocked')
                write_save(save, bombs=True)
                self.assertEqual(session.refresh().states[ident], 'available')
                self.assertEqual(World().fingerprint(), runtime_fingerprint)

    def test_historical_big_poe_counts_keep_seed_identity_and_resource_validation(self):
        from oot_rando.randomizer.randomizer_core import Settings

        from map_oot_rando.seed_artifact import read_artifact

        for count in (1, 5):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                write_seed(folder, generator_version='0.12.23', world_fingerprint=OOTRR_085_WORLD_FINGERPRINT)
                manifest_path = folder / 'manifest.json'
                tracking_path = folder / 'tracking.json'
                catalogue_path = folder / 'checks.json'
                manifest = json.loads(manifest_path.read_bytes())
                settings = Settings('Synthetic Kokiri test', randomize_chests=False, full={}).to_dict()
                settings['full']['big_poe_count'] = count
                identity = dict(generator='0.12.23', adapter=manifest['adapter_version'], settings=settings)
                encoded = json.dumps(identity, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
                seed_id = hashlib.sha256(encoded).hexdigest()
                tracking = dict(json.loads(tracking_path.read_bytes()), seed_id=seed_id)
                payload = json.dumps(tracking).encode()
                tracking_path.write_bytes(payload)
                catalogue = dict(json.loads(catalogue_path.read_bytes()), seed_id=seed_id)
                catalogue_path.write_text(json.dumps(catalogue), encoding='utf-8')
                manifest.update(seed_id=seed_id, settings=settings, tracking={'sha256': hashlib.sha256(payload).hexdigest()})
                manifest_path.write_text(json.dumps(manifest), encoding='utf-8')

                self.assertEqual(read_artifact(folder)[0]['seed_id'], seed_id)
                save = folder / 'progress.sav'
                write_save(save, collected=True)
                connection = SaveConnection(folder, save, StateStore(seed_id, ['test']), manual_dir=folder / 'manual')
                self.assertEqual(connection.refresh().states['test'], 'completed')
                (folder / 'romfs' / 'fixture').write_bytes(b'modified')
                with self.assertRaisesRegex(ValueError, 'Modified or incomplete resource'):
                    read_artifact(folder)

    def test_seen_reward_flag_keeps_an_unclaimed_drop_open(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            store = StateStore(write_seed(folder), ['test'])
            tracking_path, manifest_path = folder / 'tracking.json', folder / 'manifest.json'
            tracking = json.loads(tracking_path.read_bytes())
            tracking['checks']['test']['seen'] = {'type': 'bool', 'hash': '102'}
            payload = json.dumps(tracking).encode()
            manifest = json.loads(manifest_path.read_bytes())
            manifest['tracking']['sha256'] = hashlib.sha256(payload).hexdigest()
            tracking_path.write_bytes(payload)
            manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
            write_save(save, flags=(102,))
            connection = SaveConnection(folder, save, store, manual_dir=folder / 'manual')
            self.assertFalse(connection.refresh().rows['test']['completed'])
            write_save(save, flags=(102,), collected=True)
            self.assertTrue(connection.refresh().rows['test']['completed'])

    def test_legacy_seed_keeps_the_original_approach_to_impas_house(self):
        from oot_rando.logic.world import World

        ident = 'ap#Kak Impas House Freestanding PoH'
        current = World().fingerprint() != LEGACY_WORLD_FINGERPRINT
        for legacy in (True, False):
            with self.subTest(legacy=legacy), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                save = folder / 'progress.sav'
                store = StateStore(write_seed(folder, legacy_world=legacy, open_forest=True), [ident])
                write_save(save, child=True)
                session = SaveConnection(folder, save, store, manual_dir=folder / 'manual')
                expected = 'unknown' if current and not legacy else 'available'
                self.assertEqual(session.refresh().states[ident], expected)

    def test_real_tracker_collection_rollback_disconnect_and_seed_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            store = StateStore(write_seed(folder), ['test', 'ap#KF Kokiri Sword Chest'])
            connection = SaveConnection(folder, save, store)
            write_save(save, child=True)
            first = connection.refresh()
            self.assertEqual(first.age, 'Child')
            apply_save_update(store, first)
            self.assertEqual(store.states['test'], 'unknown')
            self.assertEqual(store.states['ap#KF Kokiri Sword Chest'], 'blocked')
            write_save(save, collected=True, bombs=True, child=False)
            good = connection.refresh()
            self.assertEqual(good.age, 'Adult')
            self.assertEqual(connection.refresh().age, 'Adult')
            apply_save_update(store, good)
            self.assertEqual(store.states['test'], 'completed')
            self.assertEqual(store.states['ap#KF Kokiri Sword Chest'], 'available')
            self.assertEqual(good.rows['test']['reward'], 'Test item')
            contents = save.read_bytes()
            save.unlink()
            apply_save_update(store, connection.refresh())
            self.assertEqual(store.connection, 'disconnected')
            self.assertEqual(store.states['test'], 'completed')
            save.write_bytes(contents)
            apply_save_update(store, connection.refresh())
            self.assertEqual(store.connection, 'save')
            self.assertEqual(save.read_bytes(), contents)
            write_save(save)
            apply_save_update(store, connection.refresh())
            self.assertEqual(store.states['test'], 'unknown')
            write_save(save, collected=True)
            apply_save_update(store, connection.refresh())
            write_save(save, linked=False, collected=True)
            apply_save_update(store, connection.refresh())
            self.assertEqual(store.states['test'], 'unknown')
            self.assertIsNone(store.last_success)

    def test_manual_mark_is_isolated_by_save_and_rejected_when_already_automatic(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save, second = folder / 'progress.sav', folder / 'second.sav'
            manual = folder / 'app-data'
            untracked = 'ap#KF Kokiri Sword Chest'
            store = StateStore(write_seed(folder), ['test', untracked])
            write_save(save, collected=True)
            write_save(second)
            before = save.read_bytes()
            connection = SaveConnection(folder, save, store, manual_dir=manual)
            result = connection.refresh([(untracked, True), ('test', True)])
            self.assertEqual(result.states[untracked], 'completed')
            self.assertEqual(result.states['test'], 'completed')
            self.assertEqual(result.rows[untracked]['source'], 'manual')
            self.assertEqual(result.rows[untracked]['reward'], '')
            self.assertIn('confirmation manuelle', result.action_error)
            reopened = SaveConnection(folder, save, store, manual_dir=manual)
            self.assertEqual(reopened.refresh().states[untracked], 'completed')
            another = SaveConnection(folder, second, store, manual_dir=manual)
            self.assertEqual(another.refresh().states[untracked], 'blocked')
            self.assertEqual(reopened.refresh([(untracked, False)]).states[untracked], 'blocked')
            self.assertEqual(save.read_bytes(), before)
            write_save(save, linked=False)
            denied = reopened.refresh([(untracked, True)])
            self.assertTrue(denied.action_error)
            write_save(save)
            self.assertEqual(reopened.refresh().states[untracked], 'blocked')

    def test_manual_confirmation_recovers_a_tree_without_claiming_the_reward(self):
        tree = 'KokiriForest#trees#77'
        rock = 'KokiriForest#rocks#70'
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            manual = folder / 'manual'
            seed_id = write_seed(folder, source_rewards={
                tree: (77, 'Obj_Heart_Piece', 'Obj_Tree_A_01'),
                rock: (70, 'TBox_Rupee_Green', 'Obj_BrokenRock_A_01'),
            })
            store = StateStore(seed_id, (tree, rock))
            write_save(save)
            before = save.read_bytes()
            connection = SaveConnection(folder, save, store, manual_dir=manual)
            update = connection.refresh([(tree, True)])
            self.assertEqual(update.states[tree], 'completed')
            self.assertEqual(update.states[rock], 'unknown')
            self.assertTrue(update.rows[rock]['manual_confirmation'])
            self.assertFalse(update.rows[tree]['observed'])
            self.assertEqual(update.rows[tree]['reward'], '')
            self.assertEqual(update.rows[tree]['source'], 'manual')
            self.assertFalse(update.rows[tree]['manual_confirmation'])
            self.assertEqual(save.read_bytes(), before)
            connection = SaveConnection(folder, save, store, manual_dir=manual)
            self.assertEqual(connection.refresh().rows[tree]['source'], 'manual')
            write_save(save, flags=(1077,))
            automatic = connection.refresh([(tree, False)])
            self.assertEqual(automatic.rows[tree]['source'], 'save')
            self.assertEqual(automatic.rows[tree]['reward'], 'Obj_Heart_Piece')
            write_save(save)
            self.assertEqual(connection.refresh().states[tree], 'unknown')

    def test_folder_prefers_newest_readable_matching_save_and_follows_updates(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            store = StateStore(write_seed(folder), ['test'])
            root = folder / 'saves'
            paths = [root / str(i) / 'progress.sav' for i in range(4)]
            for path in paths:
                path.parent.mkdir(parents=True)
            write_save(paths[0])
            write_save(paths[1], collected=True)
            write_save(paths[2], linked=False, collected=True)
            paths[3].write_bytes(b'truncated')
            for i, path in enumerate(paths):
                os.utime(path, ns=(1_700_000_000_000_000_000 + i*10**9,) * 2)
            conn = SaveConnection(folder, root, store)
            self.assertEqual(conn.refresh().states['test'], 'completed')
            self.assertEqual(conn.path, paths[1])
            os.utime(paths[0], ns=(1_700_000_010_000_000_000,) * 2)
            self.assertEqual(conn.refresh().states['test'], 'unknown')
            self.assertEqual(conn.path, paths[0])

    def test_pending_manual_mark_is_rejected_when_discovery_switches_slots(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            seed_id = write_seed(folder)
            check = 'ap#KF Kokiri Sword Chest'
            root = folder / 'saves'
            first, second = (root / slot / 'progress.sav' for slot in ('first', 'second'))
            for path, mtime in ((first, 1_700_000_001), (second, 1_700_000_000)):
                path.parent.mkdir(parents=True)
                write_save(path)
                os.utime(path, (mtime, mtime))
            connection = SaveConnection(folder, root, StateStore(seed_id, [check]), manual_dir=folder / 'manual')
            self.assertEqual(connection.refresh().save_path, first)
            self.assertEqual(connection.refresh([(check, True)]).states[check], 'completed')

            os.utime(second, (1_700_000_002,) * 2)
            update = connection.refresh([(check, True)])
            self.assertEqual(update.save_path, second)
            self.assertEqual(update.states[check], 'blocked')
            self.assertIn('fichier de sauvegarde suivi a changé', update.action_error)
            os.utime(first, (1_700_000_003,) * 2)
            self.assertEqual(connection.refresh().states[check], 'completed')

    def test_temporary_rewrite_of_selected_slot_keeps_the_last_snapshot(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            store = StateStore(write_seed(folder), ['test'])
            root = folder / 'saves'
            older = root / 'older' / 'progress.sav'
            current = root / 'current' / 'progress.sav'
            for path in (older, current):
                path.parent.mkdir(parents=True)
            write_save(older)
            os.utime(older, (1_700_000_000,) * 2)
            write_save(current, collected=True)
            conn = SaveConnection(folder, root, store)
            apply_save_update(store, conn.refresh())
            self.assertEqual(store.states['test'], 'completed')

            current.write_bytes(b'truncated')
            paused = conn.refresh()
            apply_save_update(store, paused)
            self.assertEqual(conn.path, current)
            self.assertIsNone(paused.states)
            self.assertEqual(store.states['test'], 'completed')
            self.assertEqual(store.connection, 'disconnected')

            write_save(current)
            self.assertEqual(conn.refresh().states['test'], 'unknown')
            self.assertEqual(conn.path, current)
            current.write_bytes(b'truncated')
            self.assertIsNone(conn.refresh().states)
            self.assertEqual(conn.refresh().states['test'], 'unknown')
            self.assertEqual(conn.path, older)

    def test_save_rename_waits_once_before_returning_to_an_older_slot(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            store = StateStore(write_seed(folder), ['test'])
            root = folder / 'saves'
            older = root / 'older' / 'progress.sav'
            current = root / 'current' / 'progress.sav'
            for path in (older, current):
                path.parent.mkdir(parents=True)
            write_save(older)
            os.utime(older, (1_700_000_000,) * 2)
            write_save(current, collected=True)
            os.utime(current, (1_700_000_010,) * 2)
            conn = SaveConnection(folder, root, store)
            apply_save_update(store, conn.refresh())

            backup = current.rename(current.with_suffix('.bak'))
            interrupted = conn.refresh()
            self.assertIsNone(interrupted.states)
            apply_save_update(store, interrupted)
            self.assertEqual(conn.path, current)
            self.assertEqual(store.states['test'], 'completed')

            backup.rename(current)
            self.assertEqual(conn.refresh().save_path, current)
            current.rename(backup)
            self.assertIsNone(conn.refresh().states)
            self.assertEqual(conn.refresh().save_path, older)

            backup.rename(current)
            self.assertEqual(conn.refresh().save_path, current)
            current.rename(backup)
            os.utime(older, (1_700_000_020,) * 2)
            self.assertEqual(conn.refresh().save_path, older)

    def test_reopening_during_a_save_rewrite_retains_the_watched_slot(self):
        import os

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            seed_id = write_seed(folder)
            store = StateStore(seed_id, ['test'])
            saves = folder / 'saves'
            older = saves / 'older' / 'progress.sav'
            current = saves / 'current' / 'progress.sav'
            for path in (older, current):
                path.parent.mkdir(parents=True)
            write_save(older)
            os.utime(older, (1_700_000_000,) * 2)
            write_save(current, collected=True)
            initial = SaveConnection(folder, saves, store).refresh()
            self.assertEqual(initial.save_path, current)
            apply_save_update(store, initial)

            current.write_bytes(b'truncated')
            reopened = SaveConnection(folder, saves, store, preferred_save=initial.save_path)
            paused = reopened.refresh()
            self.assertIsNone(paused.states)
            self.assertIsNone(reopened.path)
            apply_save_update(store, paused)
            self.assertEqual(store.states['test'], 'completed')
            self.assertEqual(store.connection, 'disconnected')

            write_save(current, collected=True)
            resumed = reopened.refresh()
            self.assertEqual(resumed.save_path, current)
            apply_save_update(store, resumed)
            self.assertEqual(store.states['test'], 'completed')
            self.assertEqual(store.connection, 'save')

    def test_replaced_slot_for_another_seed_discards_the_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            store = StateStore(write_seed(folder), ['test'])
            saves = folder / 'saves'
            saves.mkdir()
            path = saves / 'progress.sav'
            write_save(path, collected=True)
            conn = SaveConnection(folder, saves, store)
            apply_save_update(store, conn.refresh())
            self.assertEqual(store.states['test'], 'completed')

            write_save(path, linked=False)
            update = conn.refresh()
            self.assertTrue(update.reset)
            apply_save_update(store, update)
            self.assertEqual(store.states['test'], 'unknown')
            self.assertIsNone(store.last_success)

    def test_link_samples_same_seed_memory_even_without_changes_to_check_flags(self):
        from unittest.mock import Mock
        from oot_rando.tracker.live_memory import SEQUENCE_IS_CHILDHOOD
        from test_link_position import PlayerMemory

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            store = StateStore(write_seed(folder), ['test'])
            write_save(save, child=True)
            live_flags = dict(bool={100: True, SEQUENCE_IS_CHILDHOOD: True}, sha256='steady')
            reader = Mock()
            reader.memory = PlayerMemory()
            reader.snapshot.return_value = live_flags
            connection = SaveConnection(folder, save, store, live_factory=lambda: reader)
            self.assertIsNone(connection.refresh(show_link=True).link)
            first = connection.refresh(live=True, show_link=True).link
            self.assertEqual(first.scene, 'KokiriForest')
            reader.memory = PlayerMemory(scene='LostWood_Child', x=14)
            second = connection.refresh(live=True, show_link=True).link
            self.assertEqual((second.scene, second.x), ('LostWood', 14))
            reader.snapshot.return_value = dict(bool={100: False}, sha256='other-seed')
            fallback = connection.refresh(live=True, show_link=True)
            self.assertEqual(fallback.mode, 'save')
            self.assertIsNone(fallback.link)
            reader.snapshot.return_value = live_flags
            resumed = connection.refresh(live=True, show_link=True)
            self.assertEqual(resumed.mode, 'live')
            self.assertEqual(resumed.link, second)
            write_save(save)
            reader.snapshot.return_value = dict(bool={100: True}, sha256='no-age')
            reader.memory = PlayerMemory(scene='SpiritTemple', appearance='Link_Adult')
            without_age_flag = connection.refresh(live=True, show_link=True)
            self.assertIsNone(without_age_flag.age)
            self.assertEqual((without_age_flag.link.scene, without_age_flag.link.age),
                             ('SpiritTemple', 'Adult'))

    def test_live_updates_before_save_and_falls_back_on_wrong_seed_or_disconnect(self):
        from unittest.mock import Mock
        from oot_rando.tracker.live_memory import LiveUnavailable, SEQUENCE_IS_CHILDHOOD

        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            save = folder / 'progress.sav'
            store = StateStore(write_seed(folder), ['test'])
            write_save(save, child=True)
            before = save.read_bytes()
            reader = Mock()
            reader.memory.pid = 41
            marker = {100: True, SEQUENCE_IS_CHILDHOOD: False}
            reader.snapshot.side_effect = [
                dict(bool=marker, bool64={42: True}, bool64_complete=True, sha256='live'),
                dict(bool=marker, bool64_complete=False, sha256='partial'),
                dict(bool=marker, bool64_complete=False, sha256='partial'),
                dict(bool=marker, bool64={42: True}, bool64_complete=True, sha256='live'),
                dict(bool=marker, bool64={}, bool64_complete=True, sha256='rollback'),
                dict(bool={100: False}, sha256='different-seed'),
                dict(bool=marker, bool64_complete=False, sha256='partial'),
                dict(bool=marker, bool64={42: True}, bool64_complete=True, sha256='live'),
                dict(bool=marker, bool64_complete=False, sha256='partial'),
                LiveUnavailable('game stopped'),
            ]
            factory = Mock(return_value=reader)
            session = SaveConnection(folder, save, store, live_factory=factory)
            session.refresh()
            factory.assert_not_called()
            update = session.refresh(live=True)
            apply_save_update(store, update)
            self.assertEqual(store.connection, 'live')
            self.assertEqual(store.states['test'], 'completed')
            self.assertEqual(update.age, 'Adult')
            partial = session.refresh(live=True)
            self.assertEqual(partial.mode, 'live')
            self.assertIn('collectes de la dernière lecture mémoire', partial.detail)
            self.assertEqual(partial.states['test'], 'completed')
            fallback = session.refresh(live=True)
            self.assertIn('chests at the latest save', fallback.detail)
            self.assertEqual(fallback.states['test'], 'unknown')
            self.assertEqual(session.refresh(live=True).states['test'], 'completed')
            self.assertEqual(session.refresh(live=True).states['test'], 'unknown')
            self.assertEqual(session.refresh(live=True).mode, 'save')
            self.assertEqual(session.refresh(live=True).states['test'], 'unknown')
            self.assertEqual(session.refresh(live=True).states['test'], 'completed')
            reader.memory.pid = 42
            self.assertEqual(session.refresh(live=True).states['test'], 'unknown')
            self.assertEqual(session.refresh(live=True).mode, 'save')
            session.refresh()
            reader.memory.close.assert_called_once()
            factory.assert_called_once()
            self.assertEqual(save.read_bytes(), before)
