import pytest

from algorithms.noise_demo import demo_cases, success_rate
from utils.noise import build_noise_model, scaled_noise_model
from utils.runner import run_circuit

CASES = demo_cases()


def rate(name, scale=None):
    qc, accepted = CASES[name]
    model = None if scale is None else scaled_noise_model(scale)
    return success_rate(qc, accepted, model, shots=4000, seed=7)


@pytest.mark.parametrize("name", list(CASES))
def test_zero_noise_matches_ideal_simulation(name):
    assert abs(rate(name, scale=0) - rate(name)) < 0.05


@pytest.mark.parametrize("name", list(CASES))
def test_strong_noise_hurts_accuracy(name):
    assert rate(name, scale=10) < rate(name) - 0.1


@pytest.mark.parametrize("name", list(CASES))
def test_more_noise_is_worse(name):
    assert rate(name, scale=1) > rate(name, scale=10) + 0.05


def test_deeper_circuit_suffers_more():
    # Grover uses far more CNOTs than a Bell state, so it loses more accuracy.
    grover_loss = rate("Grover (n=3)") - rate("Grover (n=3)", scale=3)
    bell_loss = rate("Bell state") - rate("Bell state", scale=3)
    assert grover_loss > bell_loss


def test_runner_accepts_noise_model():
    qc, _ = CASES["Bell state"]
    counts = run_circuit(qc, shots=300, show_plot=False, seed=1, noise_model=scaled_noise_model(3))
    assert sum(counts.values()) == 300


def test_zero_noise_model_is_ideal():
    assert build_noise_model(0, 0, 0).is_ideal()
    assert not build_noise_model().is_ideal()


@pytest.mark.parametrize("kwargs", [{"p1": -0.1}, {"p2": 1.5}, {"p_readout": 2}])
def test_invalid_probabilities_rejected(kwargs):
    with pytest.raises(ValueError):
        build_noise_model(**kwargs)


def test_negative_scale_rejected():
    with pytest.raises(ValueError):
        scaled_noise_model(-1)
