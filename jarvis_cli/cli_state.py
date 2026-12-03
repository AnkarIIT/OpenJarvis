#!/usr/bin/env python3
"""CLI state — process-wide state shared across the CLI subsystem.

Holds singletons and mutable globals that the CLI command mixin classes need
without threading them through every call. This is deliberately small: only
what is genuinely cross-cutting belongs here. Add a key/value store to a
persistent store or the config system before enlarging this module again.

Scope:
  - PetLoop (voice companion) singleton
  - other process-wide CLI state
"""

import threading
from pathlib import Path
from typing import Optional

_pet_loop: Optional["PetLoop"] = None
_pet_loop_lock = threading.Lock()


def get_pet_loop():
    """Return the current PetLoop instance, or None."""
    global _pet_loop
    return _pet_loop


def set_pet_loop(loop: "PetLoop"):
    """Set the PetLoop singleton."""
    global _pet_loop
    _pet_loop = loop
