#!/usr/bin/env python3
"""Offline stub mask for drill tests: mimics playback/mask.py without reading any real .env secret file."""
import sys
for line in sys.stdin:
    sys.stdout.write(line.replace("DUMMY_TEST_OFX_KEY", "<OFX_KEY>"))
    sys.stdout.flush()
