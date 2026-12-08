"""Earned-Gil tuning (operator's request, 2026-11-16), same shape as `lapis_economy.py`'s Lapis multiplier.

  EXVIUS_GIL_MULTIPLIER (default 1, i.e. off)   every earned Gil amount is multiplied: battle clear Gil
                                                (ffbe_battle._credit_mission_rewards) and a quest's own
                                                fixed clear-Gil bonus (mission_gil.pay).

Selling items/units/equipment for Gil is NOT multiplied (same policy as Lapis: a Shop-side credit, not
something "earned" by playing). Set to 1 for the stock economy.
"""

from __future__ import annotations

import os


def multiplier() -> float:
    try:
        return max(0.0, float(os.environ.get("EXVIUS_GIL_MULTIPLIER", "1")))
    except ValueError:
        return 1.0


def earned(amount: int) -> int:
    """`amount` of earned Gil after the multiplier."""
    amount = int(amount)
    return amount if amount <= 0 else int(round(amount * multiplier()))
