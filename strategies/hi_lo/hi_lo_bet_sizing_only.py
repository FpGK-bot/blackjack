"""Hi-Lo initial stakes with basic-strategy decisions."""

if not __package__:
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hi_lo_strategy_bet_sizing import run_variant, simulate_variant


def simulate(rounds, seed=1):
    return simulate_variant(rounds, seed, active=False)


if __name__ == "__main__":
    run_variant(__doc__, simulate)
