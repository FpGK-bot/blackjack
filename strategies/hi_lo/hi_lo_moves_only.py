"""Hi-Lo decisions with a fixed one-unit initial stake."""

if not __package__:  # Direct execution from VS Code.
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from hi_lo_strategy import main, simulate


if __name__ == "__main__":
    main()
