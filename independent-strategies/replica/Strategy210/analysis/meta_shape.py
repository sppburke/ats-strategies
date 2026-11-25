#!/usr/bin/env python3
"""List line numbers for the allowlisted fields of each analyzer panel."""
from profile import RUNS, RUN_NAMES, settings

for name in RUN_NAMES:
    path = RUNS / name / 'meta.json'
    print(name)
    for field, (line, _) in settings(path, include_lines=True).items():
        print(f'{line:3d} {field}')
