"""
Simple, hardware-like noise models for the Aer simulator.

Three error sources, each described by a probability:
  * p1        - depolarizing error after every single-qubit gate (sx, x)
  * p2        - depolarizing error after every CNOT
  * p_readout - each measured bit is flipped with this probability

Circuits are transpiled into rz / sx / x / cx, as on real devices, so a
gate like SWAP or Toffoli is paid for by the several CNOTs it needs.
rz is a virtual rotation and has no error.
"""

from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

# Typical-looking values for a decent superconducting device
BASE_P1 = 0.001
BASE_P2 = 0.01
BASE_READOUT = 0.02


def _check_probability(name, value):
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1, got {value}")


def build_noise_model(p1=BASE_P1, p2=BASE_P2, p_readout=BASE_READOUT):
    """Build a noise model with the given error probabilities (0 = no error)."""
    _check_probability("p1", p1)
    _check_probability("p2", p2)
    _check_probability("p_readout", p_readout)

    noise_model = NoiseModel()
    if p1 > 0:
        noise_model.add_all_qubit_quantum_error(depolarizing_error(p1, 1), ["sx", "x"])
    if p2 > 0:
        noise_model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cx"])
    if p_readout > 0:
        noise_model.add_all_qubit_readout_error(
            ReadoutError([[1 - p_readout, p_readout], [p_readout, 1 - p_readout]])
        )
    return noise_model


def scaled_noise_model(scale):
    """
    Noise model with all three error rates multiplied by `scale`.
    scale = 0 is noiseless, 1 is the base rates, 10 is very noisy.
    """
    if scale < 0:
        raise ValueError("scale must not be negative")
    return build_noise_model(
        min(BASE_P1 * scale, 1), min(BASE_P2 * scale, 1), min(BASE_READOUT * scale, 1)
    )
