"""
Bernstein-Vazirani algorithm.

A hidden bitstring s of n bits defines the function f(x) = s . x mod 2
(the bitwise inner product). Classically you need n queries, one per bit,
to find s. Quantumly, a single oracle call is enough:

  1. Put the ancilla in |-> and the n input qubits in uniform superposition.
  2. The oracle (a CNOT from input qubit i to the ancilla for every 1 in s)
     writes (-1)^(s . x) into the phase of each basis state |x>
     (phase kickback).
  3. A final layer of Hadamards turns that phase pattern into the basis
     state |s>, so measuring the input qubits reveals s directly.

This is the same circuit as Deutsch-Jozsa with a "balanced parity" oracle:
there it only answers constant-or-balanced, here we read the whole mask.
"""

from qiskit import QuantumCircuit

from utils.runner import run_circuit


def _validate(n, secret):
    if n < 1:
        raise ValueError("n must be at least 1")
    if len(secret) != n or set(secret) - {"0", "1"}:
        raise ValueError(f"secret must be a bitstring of length {n}")


def build_bv_circuit(n, secret):
    """Build the Bernstein-Vazirani circuit for the hidden bitstring `secret`."""
    _validate(n, secret)

    qc = QuantumCircuit(n + 1, n)
    ancilla = n

    qc.x(ancilla)  # ancilla starts in |1>, becomes |-> after the Hadamard
    qc.h(range(n + 1))
    qc.barrier()

    # Oracle: Qiskit is little-endian, so qubit i corresponds to secret[n - 1 - i]
    for i in range(n):
        if secret[n - 1 - i] == "1":
            qc.cx(i, ancilla)
    qc.barrier()

    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def find_secret(n, secret, shots=100, seed=None):
    """Run the algorithm and return the recovered bitstring."""
    qc = build_bv_circuit(n, secret)
    counts = run_circuit(qc, shots=shots, show_plot=False, seed=seed)
    return max(counts, key=counts.get)


if __name__ == "__main__":
    n, secret = 4, "1011"
    print(build_bv_circuit(n, secret).draw())
    print(f"Hidden string: {secret} -> found: {find_secret(n, secret)}")
    run_circuit(build_bv_circuit(n, secret), shots=1000)
