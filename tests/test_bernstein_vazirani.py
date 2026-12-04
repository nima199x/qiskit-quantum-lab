import pytest

from algorithms.bernstein_vazirani import build_bv_circuit, find_secret
from utils.runner import run_circuit


@pytest.mark.parametrize("secret", [format(i, "03b") for i in range(8)])
def test_three_qubits_finds_every_secret(secret):
    assert find_secret(3, secret, seed=1) == secret


@pytest.mark.parametrize("secret", ["0000", "1111", "1011", "0110", "1000", "0001"])
def test_four_qubits_finds_secret(secret):
    assert find_secret(4, secret, seed=1) == secret


def test_single_qubit():
    assert find_secret(1, "1", seed=1) == "1"
    assert find_secret(1, "0", seed=1) == "0"


def test_result_is_deterministic():
    # One query gives the answer with certainty: every shot agrees.
    counts = run_circuit(build_bv_circuit(5, "10110"), shots=200, show_plot=False, seed=1)
    assert counts == {"10110": 200}


def test_zero_secret_needs_no_cnots():
    qc = build_bv_circuit(3, "000")
    assert "cx" not in qc.count_ops()


def test_number_of_cnots_equals_number_of_ones():
    qc = build_bv_circuit(5, "10110")
    assert qc.count_ops()["cx"] == 3


@pytest.mark.parametrize("n, secret", [(0, ""), (3, "10"), (3, "1a1"), (2, "101")])
def test_invalid_input_rejected(n, secret):
    with pytest.raises(ValueError):
        build_bv_circuit(n, secret)
