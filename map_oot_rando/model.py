"""Versioned coordinate metadata and renderer-independent queries."""
from dataclasses import dataclass
import math

UPSTREAM_REVISION = '1a01d6051f66ee8805205a39f9d9bca288aa8210'
OLDER_EXPORT_REVISIONS = frozenset({
    '553c00e1b8be2ae47da2d480ddc4ba328934d8c5',
    'd3fe85e79e31000ce4aeae268c5152608d17419e',
    '9bdc6d36dac7a659afd75441884f0ef3d25db4f2',
    '283d3ec0f161d32e168afac45e502442c1ffb081',
    'eb6682704f7589b5a0c07ac0e49d89fef4108545',
})
STATUSES = frozenset({'available', 'blocked', 'unknown', 'completed', 'partial'})
REGION_NAMES = {
    'KokiriForest': 'Kokiri Forest',
    'KokiriBridge': 'Pont de Kokiri',
    'LostWood': 'Bois Perdus',
    'HyruleField': 'Plaine d’Hyrule',
    'SacredForestMeadow': 'Bosquet sacré',
    'KakarikoVillage': 'Cocorico',
    'Graveyard': 'Cimetière',
    'DeathMountainTrail': 'Mont du Péril',
    'GoronCity': 'Village Goron',
    'DodongoCavern': 'Caverne Dodongo',
    'DeathMountainCrater': 'Cratère du Péril',
    'FireTemple': 'Temple du Feu',
    'ZoraRiver': 'Rivière Zora',
    'ZoraDomain': 'Domaine Zora',
    'ZoraFountain': 'Fontaine Zora',
    'IceCavern': 'Caverne de glace',
    'InsideJabuJabuBelly': 'Ventre de Jabu-Jabu',
    'InsideTheDekuTree': 'Intérieur de l’Arbre Mojo',
    'ForestTemple': 'Temple de la Forêt',
    'BottomOfTheWell': 'Puits de Cocorico',
    'ShadowTemple': 'Temple de l’Ombre',
    'Market': 'Citadelle d’Hyrule',
    'TempleOfTime': 'Temple du Temps',
    'SageRoom': 'Chambre des Sages',
    'DreamWorld': 'Monde des rêves',
    'HyruleCastle': 'Château d’Hyrule',
    'GanonCastle': 'Château de Ganon',
    'InsideGanonCastle': 'Intérieur du Château de Ganon',
    'GerudoValley': 'Vallée Gerudo',
    'GerudoFortress': 'Forteresse Gerudo',
    'GerudoTrainingGround': 'Centre d’entraînement Gerudo',
    'HountedWasteland': 'Désert hanté',
    'DesertColossus': 'Colosse du désert',
    'SpiritTemple': 'Temple de l’Esprit',
    'LakeHylia': 'Lac Hylia',
    'WaterTemple': 'Temple de l’Eau',
    'LonLonRanch': 'Ranch Lon Lon',
}
# These scenes have buried actor placements below their surface.
SURFACE_MIN_Y = {'Graveyard': 92, 'DeathMountainTrail': 80, 'DeathMountainCrater': 90}


def resource_region(resource):
    banc, _, remainder = resource.partition('/')
    region, separator, _ = remainder.partition('/')
    return region if banc == 'Banc' and separator and region in REGION_NAMES else None


@dataclass(frozen=True)
class Location:
    id: str
    name: str
    category: str
    resource: str
    position: tuple[float, float, float] | None

    alias: str = ''
    region: str = 'KokiriForest'
    entrance: tuple[float, float, float] | None = None
    underground: bool = False
    dungeon_room: int | None = None
    dungeon_floor: int | None = None

    def project(self):
        """Raw X/Z plan, +Z downward; Y retained, orientation unverified in game."""
        point = self.entrance or self.position
        return None if point is None else (point[0], point[2])


def read_position(position):
    if position is None:
        return None
    if (not isinstance(position, (list, tuple)) or len(position) != 3
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in position)):
        raise ValueError('Expected three finite coordinates')
    return tuple(position)


def load_metadata(document):
    if document.get('schema_version') != 1 or document.get('region') != 'KokiriForest':
        raise ValueError('Unsupported metadata schema or region')
    if document.get('upstream_revision') not in OLDER_EXPORT_REVISIONS | {UPSTREAM_REVISION}:
        raise ValueError('Unsupported upstream revision')
    if document.get('provenance') not in {'synthetic', 'ootrr-scan'}:
        raise ValueError('Explicit coordinate provenance required')
    regions = document.get('regions', ('KokiriForest',))
    if (not isinstance(regions, (list, tuple)) or not regions or regions[0] != document['region']
            or any(not isinstance(region, str) or region not in REGION_NAMES for region in regions)
            or len(set(regions)) != len(regions)):
        raise ValueError('Régions de la carte invalides')
    result, seen = [], set()
    for row in document['locations']:
        for field in ('id', 'name', 'category', 'resource'):
            if not isinstance(row.get(field), str) or not row[field]:
                raise ValueError('Missing location field: ' + field)
        position = read_position(row.get('position'))
        entrance = read_position(row.get('entrance'))
        if entrance is not None and position is None:
            raise ValueError('Une entrée requiert les coordonnées du check')
        alias = row.get('alias', '')
        if not isinstance(alias, str):
            raise ValueError('Invalid search alias')
        frame = resource_region(row['resource'])
        region = row.get('region', frame or document['region'])
        if region not in regions or (frame is not None and frame != region):
            raise ValueError('Région de l’emplacement invalide')
        underground = row.get('underground', False)
        if type(underground) is not bool or (underground and (region not in SURFACE_MIN_Y or position is None)):
            raise ValueError('Niveau de carte invalide')
        dungeon_room = row.get('dungeon_room')
        if dungeon_room is not None and (type(dungeon_room) is not int or dungeon_room < 0 or position is None):
            raise ValueError('Salle de donjon invalide')
        dungeon_floor = row.get('dungeon_floor')
        if dungeon_floor is not None and (type(dungeon_floor) is not int or position is None):
            raise ValueError('Étage de donjon invalide')
        location = Location(row['id'], row['name'], row['category'], row['resource'],
                            position, alias, region, entrance, underground, dungeon_room, dungeon_floor)
        # The tracker identifies the check, while the scan may report multiple
        # placements in a single resource. Collapse only identical records.
        if location not in seen:
            seen.add(location)
            result.append(location)
    return tuple(result)


def select(locations, states, query='', statuses=STATUSES, categories=None, resource=None):
    query = query.strip().casefold()
    return tuple(row for row in locations
                 if any(query in value.casefold() for value in (row.id, row.name, row.alias))
                 and states.get(row.id, 'unknown') in statuses
                 and (categories is None or row.category in categories)
                 and (resource is None or row.resource == resource))
