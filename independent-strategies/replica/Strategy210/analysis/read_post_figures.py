#!/usr/bin/env python3
"""Read the three archived strategy-comparison figures for published settings."""
import subprocess
from pathlib import Path

FIGURES = Path('/mnt/data/ats-strategies/content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/images')
SELECTED = ('25381800-b616-4fa3-b353-cee3739c8251_1010x473.png',
            '01d2f878-4b52-4419-b875-6ea8b60b1280_1068x1463.png',
            'eebec30a-5ca7-4113-bb95-a6980b371c99_1024x465.png')

for name in SELECTED:
    print(name, flush=True)
    subprocess.run(['tesseract', str(FIGURES / name), 'stdout'], check=True)
