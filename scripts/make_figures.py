"""
Generate the circuit diagrams and result histograms used in the README.

Run from the project root:

    python -m scripts.make_figures

Images are written to docs/images/ (circuit: <name>_circuit.png,
results: <name>_histogram.png). Needs matplotlib and pylatexenc
(both are installed by requirements-dev.txt).
"""

import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files only, never open windows

import matplotlib.pyplot as plt  # noqa: E402
from qiskit.visualization import plot_histogram  # noqa: E402

from algorithms.deutsch import build_deutsch_circuit, oracle_balanced  # noqa: E402
from algorithms.deutsch_jozsa import balanced_oracle, build_dj_circuit  # noqa: E402
from algorithms.grover import build_grover_circuit  # noqa: E402
from algorithms.qft import qft_circuit  # noqa: E402
from algorithms.qpe import build_qpe_circuit  # noqa: E402
from algorithms.shor import build_period_finding_circuit  # noqa: E402
from algorithms.teleportation import build_teleportation_circuit  # noqa: E402
from basics.cnot_bell_state import build_bell_circuit  # noqa: E402
from utils.runner import run_circuit  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "images"
SEED = 42
SHOTS = 1000


def figure_specs():
    """(name, circuit, has_histogram) for every figure. Histograms need measurements."""
    return [
        ("bell", build_bell_circuit(), True),
        ("deutsch", build_deutsch_circuit(oracle_balanced), False),
        ("deutsch_jozsa", build_dj_circuit(3, balanced_oracle), False),
        ("grover", build_grover_circuit(3, "101"), True),
        ("teleportation", build_teleportation_circuit(math.pi / 3, math.pi / 4), True),
        ("qft", qft_circuit(4), False),
        ("qpe", build_qpe_circuit(1 / 3, 5), True),
        ("shor", build_period_finding_circuit(7), True),
    ]


def save_circuit(qc, path):
    fig = qc.draw("mpl")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_histogram(qc, path):
    counts = run_circuit(qc, shots=SHOTS, show_plot=False, seed=SEED)
    fig = plot_histogram(counts)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    failures = []

    for name, qc, has_histogram in figure_specs():
        try:
            circuit_path = OUTPUT_DIR / f"{name}_circuit.png"
            save_circuit(qc, circuit_path)
            print(f"saved {circuit_path.relative_to(OUTPUT_DIR.parent.parent)}")
            if has_histogram:
                histogram_path = OUTPUT_DIR / f"{name}_histogram.png"
                save_histogram(qc, histogram_path)
                print(f"saved {histogram_path.relative_to(OUTPUT_DIR.parent.parent)}")
        except Exception as error:  # keep going so one failure doesn't hide the rest
            failures.append(name)
            print(f"FAILED {name}: {error}")

    if failures:
        print(f"\nFailed: {', '.join(failures)}")
        sys.exit(1)
    print("\nDone.")


if __name__ == "__main__":
    main()
