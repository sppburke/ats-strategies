"""Show field names and container shape only, excluding sensitive names."""
import json

from characterize import ORACLES

FILE = ORACLES['doc'] / 'meta.json'


def allowed(name):
    return not any(part in name.lower() for part in ('licen', 'key', 'fp'))


def describe(value, depth=0):
    if depth > 3:
        return type(value).__name__
    if isinstance(value, dict):
        return {name: describe(value[name], depth + 1) for name in value if allowed(name)}
    if isinstance(value, list):
        return [len(value), *[describe(item, depth + 1) for item in value[:2]]]
    return type(value).__name__


with FILE.open() as handle:
    print(json.dumps(describe(json.load(handle)), indent=2))
