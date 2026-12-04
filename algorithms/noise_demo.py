"""
How much does noise hurt? Run a few circuits with growing noise and compare
how often the correct answer is measured.

Cases:
  * Bell state                 - correct outcomes are 00 and 11
  * Grover (3 qubits, "101")   - ideal success is about 94%, not 100%
  * Bernstein-Vazirani ("1011") - ideally always exactly 1011

Deeper circuits (more CNOTs) lose accuracy faster: Grover needs many CNOTs
because its Toffoli gates are decomposed into CNOTs on a real device.
"""

from algorithms.bernstein_vazirani import build_bv_circuit
from algorithms.grover import build_grover_circuit
from basics.cnot_bell_state import build_bell_circuit
from utils.noise import scaled_noise_model
from utils.runner import run_circuit

DEFAULT_SCALES = (0, 1, 3, 10)


def demo_cases():
    """name -> (circuit, set of outcomes counted as correct)."""
    return {
        "Bell state": (build_bell_circuit(), {"00", "11"}),
        "Grover (n=3)": (build_grover_circuit(3, "101"), {"101"}),
        "Bernstein-Vazirani (n=4)": (build_bv_circuit(4, "1011"), {"1011"}),
    }


def success_rate(qc, accepted, noise_model=None, shots=4000, seed=7):
    """Fraction of shots whose outcome is in `accepted`."""
    counts = run_circuit(qc, shots=shots, show_plot=False, seed=seed, noise_model=noise_model)
    return sum(c for key, c in counts.items() if key in accepted) / shots


def run_demo(scales=DEFAULT_SCALES, shots=4000, seed=7):
    """Return {case name: [success rate for each noise scale]}."""
    results = {}
    for name, (qc, accepted) in demo_cases().items():
        results[name] = [
            success_rate(qc, accepted, scaled_noise_model(s), shots, seed) for s in scales
        ]
    return results


if __name__ == "__main__":
    import matplotlib.pyplot as plt

    scales = DEFAULT_SCALES
    results = run_demo(scales)

    print("\nSuccess rate by noise scale (1 = p1 0.1%, CNOT 1%, readout 2%)")
    print(f"{'':28}" + "".join(f"{'x' + str(s):>9}" for s in scales))
    for name, rates in results.items():
        print(f"{name:28}" + "".join(f"{r:9.3f}" for r in rates))

    for name, rates in results.items():
        plt.plot(scales, rates, marker="o", label=name)
    plt.xlabel("noise scale (1 = p1 0.1%, CNOT 1%, readout 2%)")
    plt.ylabel("success rate")
    plt.ylim(0, 1.05)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.title("Accuracy vs noise")
    plt.show()
