"""
Shared utility functions for running Qiskit circuits and displaying results.
"""

import matplotlib.pyplot as plt
from qiskit.compiler import transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator


def run_circuit(qc, shots=1000, show_plot=True, save_path=None, seed=None, noise_model=None):
    """
    Transpile and run a quantum circuit on the AerSimulator, then print
    and optionally display/save a histogram of the results.

    Args:
        qc: The QuantumCircuit to run.
        shots (int): Number of times to run the circuit. Default 1000.
        show_plot (bool): Whether to display the histogram window. Default True.
        save_path (str): If provided, save the histogram to this file path
                          instead of (or in addition to) showing it.
        seed (int): Optional simulator seed for reproducible results
                    (useful in tests).
        noise_model: Optional qiskit_aer NoiseModel (see utils/noise.py).
                     The circuit is then transpiled into the gates the noise
                     model describes, so errors act like on real hardware.

    Returns:
        dict: The measurement counts.
    """
    simulator = AerSimulator(noise_model=noise_model)
    compiled_circuit = transpile(qc, simulator)

    run_options = {"shots": shots}
    if seed is not None:
        run_options["seed_simulator"] = seed

    result = simulator.run(compiled_circuit, **run_options).result()
    counts = result.get_counts()

    print("Result:", counts)

    if save_path or show_plot:
        fig = plot_histogram(counts)
        if save_path:
            fig.savefig(save_path)
        if show_plot:
            plt.show()
        plt.close(fig)

    return counts
