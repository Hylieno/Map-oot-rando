"""Read-only connection to the pinned OotrR save tracker."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import struct
from types import FunctionType

from .link_position import LinkPosition, read_link_position
from .metadata import CATALOGUE_PLACEMENT_ALIASES, CRATER_CHILD_SKULLTULAS
from .save_discovery import SaveDirectory
from .save_profiles import local_tracker_dir
from .seed_artifact import read_artifact
from .state import tracker_states
from .trigger_seed import event_collection_hooks, trigger_flag_name

LEGACY_WORLD_FINGERPRINT = '9320b6448b1fb4af4bce35da746e3b593e4dd2c460ac1169d511723a312101e5'
OOTRR_085_WORLD_FINGERPRINT = '69aeb96ae9130caa7c62334be1b5b5286d031e2e12039e82022e28784ad61cb8'
OOTRR_087_WORLD_FINGERPRINT = 'bf71c161d9c5f44de6a9cc8bbe774df596f6d97de02a6beb5348d050880f6e9d'
LEGACY_WORLDS = Path(__file__).with_name('assets') / 'legacy-ootrr'
BREAKABLE_SOURCES = {
    'beehives': ('Obj_Kokiri_Beehive_',),
    'bushes': ('Obj_Plant_Grass_',),
    'crates': ('Obj_BrokenBox_',),
    'pots': ('Obj_Pot_',),
    'rocks': ('Obj_BrokenRock_', 'Obj_LiftRock_'),
}


def restore_legacy_world(world, fingerprint):
    # Restore the previous tables on this session's private World. The save
    # metadata fingerprint verifies the reconstructed tables before use.
    path = LEGACY_WORLDS / 'restore-0.8.7.json'
    tables = {'helpers': world.helpers, 'regions': {row['region_name']: row for row in world.regions},
              'remake': world.remake}
    for keys, previous in json.loads(path.read_text(encoding='utf-8')):
        section = tables
        for key in keys[:-1]:
            section = section[key]
        if previous is None:
            section.pop(keys[-1], None)
        else:
            section[keys[-1]] = previous
    if fingerprint != OOTRR_087_WORLD_FINGERPRINT:
        world.remake = json.loads((LEGACY_WORLDS / 'remake.json').read_text(encoding='utf-8'))
    if fingerprint == LEGACY_WORLD_FINGERPRINT:
        world.remake['exit_rules'].pop('Kakariko Village -> Kak Impas Ledge', None)
        world.remake['events'].pop('GC Woods Warp', None)


@dataclass
class SaveUpdate:
    detail: str
    timestamp: str | None = None
    states: dict | None = None
    rows: dict | None = None
    reset: bool = False
    action_error: str = ''
    age: str | None = None
    mode: str = 'save'
    kakariko_burned: bool | None = None
    link: LinkPosition | None = None
    save_path: Path | None = None


def kakariko_variant(flags, medallions, story_played, uses_medallions):
    """Read the pinned release's scene condition from the accepted snapshot."""
    if uses_medallions:
        values = [flags.get(key) for key in medallions]
        if False in values:
            return False
        if all(value is True for value in values):
            return True
    # The burning event itself is proof for seeds with the original condition,
    # but an unplayed event alone does not tell us which scene has loaded.
    return True if flags.get(story_played) is True else None


def source_break_flags(metadata):
    """Resolve registered destruction keys of shuffled physical sources."""
    known = set(metadata.get('known_bool64', ()))
    checks = metadata.get('checks', {})
    flags = {}
    for record in metadata.get('repeatables', ()):
        ident = record.get('id', '')
        _, _, suffix = ident.partition('#')
        category, _, key = suffix.partition('#')
        actors = BREAKABLE_SOURCES.get(category)
        variants = record.get('variants')
        if (actors and key in known and key.isdecimal() and record.get('kind') == 'pickup' and variants
                and all(v.get('source', '').startswith(actors) for v in variants)
                and checks.get(ident, {}).get('collection') == {'type': 'bool', 'hash': str(record.get('flag_hash'))}):
            flags[ident] = int(key)
    return flags


def repeatable_drop_collections(metadata):
    """Find OotrR's per-drop flags and identify those writable as soon as the drop appears."""
    from oot_rando.patching.repeatable_adapter import is_minor_reward

    checks = metadata.get('checks', {})
    return {
        record['id']: (str(record['flag_hash']), is_minor_reward(record.get('canonical', '')))
        for record in metadata.get('repeatables', ())
        if record.get('kind') == 'pickup' and 'flag_hash' in record
        and checks.get(record['id'], {}).get('collection') == {'type': 'bool', 'hash': str(record['flag_hash'])}
    }


def chest_opening_checks(metadata, manifest):
    from oot_rando.patching.soul_adapter import murmur3

    records = ((manifest.get('skips') or {}).get('chest_flags') or {}).get('records', ())
    checks = metadata.get('checks', {})
    return {record['id'] for record in records if record.get('flag')
            and checks.get(record['id'], {}).get('collection') == {'type': 'bool', 'hash': str(murmur3(record['flag']))}}


@dataclass(frozen=True)
class CollectionSignals:
    catalogue_ids: set[str]
    native: set[str]
    spawn_collections: dict[str, str]
    trigger_flags: dict[str, int]
    native_pickup_flags: dict[str, int]
    aliases: dict[str, str]
    break_flags: dict[str, int]


def collection_signals(metadata, catalogue_ids):
    """Resolve the signals that both the tracker and the diagnostic can trust."""
    from oot_rando.game.extra_sources import SCRUB_GIFTS
    from oot_rando.patching.soul_adapter import murmur3

    checks = metadata['checks']
    known = set(metadata.get('known_bool64', ()))
    drop_flags = repeatable_drop_collections(metadata)
    spawn_collections = {ident: key for ident, (key, on_spawn) in drop_flags.items() if on_spawn}
    pickup_triggers = metadata.get('pickup_triggers') is True
    reward_triggers = metadata.get('reward_triggers') is True
    early_rewards = {ident for _, _, ident in event_collection_hooks(metadata)}
    early_rewards.update('scrub#' + location for location, _, _, _ in SCRUB_GIFTS)
    triggers = {ident: key for ident, key in metadata.get('trigger_flags', {}).items()
                if ident in catalogue_ids and type(key) is int and key == murmur3(trigger_flag_name(ident))
                and (pickup_triggers or ident not in drop_flags and '#gs#' not in ident)
                and (reward_triggers or ident not in early_rewards)}
    native = set()
    for ident in catalogue_ids - spawn_collections.keys():
        ref = checks.get(ident, {}).get('collection') or {}
        if ref.get('type') == 'bool' or (ref.get('type') == 'bool64' and ref.get('hash') in known):
            native.add(ident)
    # Vanilla crater tokens record the owner only after Link takes the token.
    pickups = {ident: key for (_, key), ident in CRATER_CHILD_SKULLTULAS.items()
               if ident in catalogue_ids and str(key) in known
               and not checks.get(ident, {}).get('collection') and ident not in triggers}
    aliases = {ident: target for ident, target in CATALOGUE_PLACEMENT_ALIASES.items()
               if ident in catalogue_ids and not checks.get(ident, {}).get('collection') and ident not in triggers
               and (target in native or target in triggers)}
    return CollectionSignals(catalogue_ids, native, spawn_collections, triggers, pickups, aliases,
                             source_break_flags(metadata))


def collection_diagnostic(seed_folder, seed_id):
    """Describe available signals without reading save data or game memory."""
    from hashlib import sha256

    manifest, catalogue = read_artifact(seed_folder)
    if manifest['seed_id'] != seed_id or not manifest.get('tracking'):
        return {'status': 'unavailable'}
    raw = (Path(seed_folder) / 'tracking.json').read_bytes()
    # Recheck the digest in case an in-place preparation ran during the read.
    if sha256(raw).hexdigest() != manifest['tracking']['sha256']:
        return {'status': 'unavailable'}
    metadata = json.loads(raw)
    if not metadata.get('seed_marker'):
        return {'status': 'unavailable'}
    signals = collection_signals(metadata, {row['id'] for row in catalogue['checks']})
    result = {}
    totals = Counter()
    for ident in sorted(signals.catalogue_ids):
        if ident in signals.trigger_flags:
            row = {'signal': 'prepared_mod'}
        elif ident in signals.native or ident in signals.native_pickup_flags:
            row = {'signal': 'native'}
        elif ident in signals.aliases:
            row = {'signal': 'shared', 'check': signals.aliases[ident]}
        else:
            row = {'signal': 'none'}
            if ident in signals.spawn_collections:
                row['reason'] = 'native_flag_can_be_set_at_spawn'
            elif ident in metadata.get('trigger_flags', {}):
                row['reason'] = 'incompatible_prepared_flag'
            elif metadata['checks'].get(ident, {}).get('collection'):
                row['reason'] = 'unreadable_native_flag'
        if ident in signals.break_flags:
            row['source_destruction_signal'] = True
        if skipped := metadata.get('pickup_preparation_skipped', {}).get(ident):
            row['preparation_skipped'] = skipped
        result[ident] = row
        totals[row['signal']] += 1
    return {'status': 'available', 'counts': dict(totals), 'checks': result}


class SaveConnection:
    def __init__(self, seed_folder, save_path, store, *, preferred_save=None, manual_dir=None, live_factory=None):
        from oot_rando.tracker.auto_tracker import TrackerSession
        from oot_rando.tracker import check_twins
        from oot_rando.tracker.manual_tracker import ManualTracker
        from oot_rando.tracker.live_memory import LiveGameData, SEQUENCE_IS_CHILDHOOD
        from oot_rando.formats.save_file import load_snapshot
        from oot_rando.patching.soul_adapter import murmur3
        from oot_rando.patching.story_fixes import KAKARIKO_MEDALS

        medallions = tuple(murmur3(name) for name in KAKARIKO_MEDALS)
        story_played = murmur3('HavePlayedEvent.Dm_Kakariko_0030')
        # Use the compatibility reader for this session without patching OotrR.
        initialize_session = TrackerSession.__init__
        initialize_map_session = FunctionType(initialize_session.__code__,
                                              dict(initialize_session.__globals__, read_artifact=read_artifact),
                                              argdefs=initialize_session.__defaults__)

        class MapSession(TrackerSession):
            # Reuse the accepted snapshot rather than reading progress.sav
            # twice. OotrR 0.8 invokes this only for a changed, matched save.
            age = None
            kakariko_burned = None
            broken_sources = frozenset()
            instrumented_triggers = frozenset()
            native_pickups = frozenset()
            last_live_checks = None
            carried_live_checks = False

            def __init__(self, directory, slot):
                initialize_map_session(self, directory, slot)
                paired = check_twins.merge(self.checks, check_twins.Twins().find(self.checks))
                self.twins = {row['id']: row['twin'] for row in check_twins.same_rule(paired) if row.get('twin')}

            def _merge_live(self, snapshot, marker):
                self.carried_live_checks = False
                digest = super()._merge_live(snapshot, marker)
                previous, self.last_live_checks = self.last_live_checks, None
                if digest is None:
                    return None
                anchor = (self.save_path, snapshot['sha256'], getattr(self.live.memory, 'pid', None))
                if self.live_bool64:
                    self.last_live_checks = (anchor, snapshot['bool64'])
                elif previous is not None and previous[0] == anchor:
                    # One partial read must not undo a collection reported in
                    # the immediately preceding complete read.
                    snapshot['bool64'] = previous[1]
                    self.carried_live_checks = True
                    return digest + ':last-complete-collection'
                return digest

            def check_state(self, ident):
                state = super().check_state(ident)
                if not state['observed']:
                    if ident in self.instrumented_triggers:
                        state.update(completed=True, source='instrumented_trigger')
                    elif ident in self.native_pickups:
                        state.update(completed=True, source='save', observed=True)
                signals = self.signals
                state['untracked'] = (ident not in signals.native and ident not in signals.native_pickup_flags
                                      and ident not in signals.trigger_flags and ident not in signals.aliases)
                if ident in self.broken_sources and not state['completed']:
                    state['source_destroyed'] = True
                if target := signals.aliases.get(ident):
                    original = self.check_state(target)
                    if original['observed'] or original['source'] == 'instrumented_trigger':
                        state.update(completed=True, source=original['source'], observed=original['observed'])
                if ident in self.manual.completed:
                    state['manual_confirmation'] = False
                elif not state['completed'] and ident in signals.catalogue_ids and ident not in self.action_checks:
                    state['manual_confirmation'] = True
                return state

            def _collected(self, ref, snapshot, metadata):
                if ref['type'] == 'bool' and ref['hash'] in self.spawn_flag_hashes:
                    return None
                return super()._collected(ref, snapshot, metadata)

            def _get_logic(self):
                fingerprint = (self.metadata or {}).get('logic_world_sha256')
                if (self._logic is not None or self._logic_error
                        or fingerprint not in (LEGACY_WORLD_FINGERPRINT, OOTRR_085_WORLD_FINGERPRINT,
                                               OOTRR_087_WORLD_FINGERPRINT)
                        or not (graph := self.metadata.get('logic'))):
                    return super()._get_logic()
                from oot_rando.logic.rules import Logic
                from oot_rando.logic.world import World

                try:
                    world = World()
                    restore_legacy_world(world, fingerprint)
                    if world.fingerprint() != fingerprint:
                        return super()._get_logic()
                    exits = {(a, b): set(items) for a, b, items in graph['exits']}
                    # OotrR's constructor reads three module-level tables.
                    # Give it this world's verified tables without changing
                    # the rules used by other sessions.
                    initialize = Logic.__init__
                    tables = dict(initialize.__globals__,
                                  REMAKE_EXIT_RULES=world.remake['exit_rules'],
                                  REMAKE_LOCATION_RULES=world.remake['location_rules'],
                                  REMAKE_LOCATION_REGIONS={name: tuple(move) for name, move
                                                           in world.remake['location_regions'].items()})
                    initialize_legacy = FunctionType(initialize.__code__, tables,
                                                     argdefs=initialize.__defaults__)
                    logic = Logic.__new__(Logic)
                    initialize_legacy(logic, world, graph['settings'], exits, graph['locations'])
                    # The old evaluator required the actual Scarecrow Song in soul guards.
                    logic.waived = frozenset()
                    logic.virtual = graph['virtual']
                    self._fixed = self.fixed_items(world, logic)
                    self._earned = self.earned_items(world, self._fixed)
                    self._logic = logic
                except (OSError, ValueError, KeyError, ImportError) as error:
                    self._logic_error = str(error)
                return self._logic

            def _availability(self, snapshot, metadata):
                native = snapshot['bool64'] if snapshot.get('bool64_complete') else {}
                self.broken_sources = {ident for ident, key in self.signals.break_flags.items() if native.get(key) is True}
                flags = snapshot['bool']
                self.instrumented_triggers = {ident for ident, key in self.signals.trigger_flags.items()
                                              if flags.get(key) is True}
                self.native_pickups = {ident for ident, key in self.signals.native_pickup_flags.items()
                                       if native.get(key) is True}
                flag = flags.get(SEQUENCE_IS_CHILDHOOD)
                self.age = {True: 'Child', False: 'Adult'}.get(flag)
                patch = ((self.manifest.get('skips') or {}).get('story_fixes') or {}).get(
                    'kakariko_burning_medallions')
                self.kakariko_burned = kakariko_variant(flags, medallions, story_played, bool(patch))
                return super()._availability(snapshot, metadata)

        path = Path(save_path).resolve()
        self.session = MapSession(seed_folder, str(path))
        if self.session.seed_id != store.seed_id:
            raise ValueError('Ce dossier de seed ne correspond pas à la carte.')
        if not self.session.metadata or not self.session.metadata.get('seed_marker'):
            raise ValueError('Cette seed OotrR ne contient pas de marqueur de suivi.')
        # A minor reward appearing on the ground is not proof of pickup.
        self.session.check_off_saved = False
        check_ids = {row['id'] for row in self.session.checks}
        self.session.signals = collection_signals(self.session.metadata, check_ids)
        self.session.spawn_flag_hashes = set(self.session.signals.spawn_collections.values())
        self.session.action_checks = chest_opening_checks(self.session.metadata, self.session.manifest)
        self.ids = tuple(store.states)
        self.directory = manual_dir if manual_dir is not None else local_tracker_dir() / 'manual'
        self.manual_factory = ManualTracker
        self.live_factory = live_factory or LiveGameData
        self.selector = SaveDirectory(path, int(self.session.metadata['seed_marker']),
                                      load_snapshot) if path.is_dir() else None
        self.preferred_save = Path(preferred_save) if self.selector is not None and preferred_save else None
        self.path = None
        if self.selector is None:
            self._select(path)

    def _select(self, path):
        self.session.manual = self.manual_factory(self.directory, self.session.seed_id, str(path), self.ids)
        self.session.save_path = str(path)
        self.path = path

    def close(self):
        if self.session.live is not None:
            self.session.live.memory.close()
            self.session.live = None
        self.session.last_live_checks = None

    def refresh(self, manual_changes=(), *, live=False, show_link=False):
        from oot_rando.tracker.live_memory import LiveUnavailable

        if self.selector is not None:
            watched = self.path or self.preferred_save
            path = self.selector.newest(current=watched)
            if path is None:
                self.close()
                return SaveUpdate('En attente d’un progress.sav lisible lié à cette seed.',
                                  reset=watched is None or self.selector.is_unlinked(watched),
                                  action_error='Aucune sauvegarde liée à cette seed.' if manual_changes else '')
            if path != self.path:
                self._select(path)
                changed_slot = bool(manual_changes)
                manual_changes = ()
            else:
                changed_slot = False
        else:
            changed_slot = False
        if live:
            if self.session.live is None:
                self.session.live = self.live_factory()
        else:
            self.close()
        summary = self.session.refresh()
        detail = summary['status']
        # TrackerSession's pinned refresh contract keeps updated_at during
        # transient errors and clears it for a save belonging to another seed.
        realtime = detail.startswith('Real time (game memory)')
        if not realtime and not detail.startswith('Synced with the latest save'):
            self.session.last_live_checks = None
            return SaveUpdate(detail, reset=not summary.get('updated_at'),
                              action_error='Synchronise la sauvegarde avant de cocher un check.'
                              if manual_changes else '')
        if realtime and self.session.carried_live_checks:
            detail = detail.replace('chests at the latest save', 'collectes de la dernière lecture mémoire')
        action_error = 'Le fichier de sauvegarde suivi a changé.' if changed_slot else ''
        for ident, checked in manual_changes:
            try:
                if ident not in self.ids or self.session.check_state(ident).get('manual_confirmation') is not checked:
                    raise ValueError('L’état actuel de ce check ne permet pas cette confirmation manuelle.')
                self.session.set_completed(ident, checked)
            except (OSError, ValueError) as error:
                action_error = str(error)
        position = None
        if show_link and realtime and self.session.live is not None:
            try:
                position = read_link_position(self.session.live.memory, self.session.age)
            except (LiveUnavailable, OSError, struct.error):
                pass
        return SaveUpdate(detail,
                          datetime.now(timezone.utc).isoformat(timespec='seconds'),
                          tracker_states(self.session, self.ids),
                          {ident: self.session.check_state(ident) for ident in self.ids},
                          action_error=action_error, age=self.session.age, mode='live' if realtime else 'save',
                          kakariko_burned=self.session.kakariko_burned, link=position, save_path=self.path)


def apply_save_update(store, update):
    if update.states is not None:
        store.publish(store.seed_id, update.states, mode=update.mode, timestamp=update.timestamp)
    elif update.reset:
        store.reset(store.seed_id, store.states)
    else:
        store.disconnect()
