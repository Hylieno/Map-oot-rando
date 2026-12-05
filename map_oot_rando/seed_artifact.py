"""Read OotrR artifacts while preserving historical seed identities."""
from hashlib import sha256
import json
from types import FunctionType


def read_artifact(directory):
    from oot_rando.randomizer.artifact import Settings, settings_identity
    from oot_rando.randomizer.artifact import read_artifact as verify

    try:
        return verify(directory)
    except ValueError as error:
        if str(error) != 'Seed identity does not match its settings.':
            raise

    class HistoricalSettings(Settings):
        @classmethod
        def from_dict(cls, value):
            settings = super().from_dict(value)
            full = value.get('full') or {}
            settings.historical_poe_count = None if 'big_poe_first_count' in full else full.get('big_poe_count')
            return settings

    def historical_identity(normalized, generator, adapter):
        count = normalized.historical_poe_count
        version = generator.split('.')
        if (version[:2] != ['0', '12'] or len(version) != 3 or not version[2].isdigit()
                or int(version[2]) > 23 or type(count) is not int or not 1 <= count <= 5):
            return settings_identity(normalized, generator, adapter)

        # The validator derives a first-reward threshold and may raise the
        # second to two. Preserve the settings the generator originally hashed.
        recorded = normalized.to_dict()
        recorded['full'].pop('big_poe_first_count', None)
        recorded['full']['big_poe_count'] = count
        canonical = json.dumps({'generator': generator, 'adapter': adapter, 'settings': recorded},
                               ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        return sha256(canonical.encode('utf-8')).hexdigest()

    # Keep the upstream manifest, resource and tracking validations intact.
    namespace = dict(verify.__globals__, Settings=HistoricalSettings, settings_identity=historical_identity)
    return FunctionType(verify.__code__, namespace)(directory)
