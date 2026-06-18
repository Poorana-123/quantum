"""
Neural-network next-step load predictor (feedforward).

## What it does
Given a 1D sequence of historical server loads (normalized to [0, 1]), this module:
- builds a supervised dataset using a sliding window (last `window` points -> next point)
- trains a simple feedforward neural network regressor
- predicts the next load value from the most recent `window` points

## Why feedforward works here
For "next value" forecasting, a small MLP can approximate non-linear patterns in recent history.
This keeps dependencies light (scikit-learn) and avoids the overhead of recurrent models.
"""

from __future__ import annotations

# Fix for numpy 2.x platform compatibility issue
import platform
if not hasattr(platform, 'machine'):
    platform.machine = lambda: 'unknown'

from dataclasses import dataclass
from typing import Iterable, Sequence, Tuple

import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class ValidationError(ValueError):
    """Raised when inputs are invalid (wrong type, shape, or range)."""


def _to_1d_float_array(values: Sequence[float], *, name: str) -> np.ndarray:
    """Convert to a 1D float numpy array with basic validation."""
    try:
        arr = np.asarray(values, dtype=float).reshape(-1)
    except Exception as e:  # pragma: no cover
        raise ValidationError(f"{name} must be an array/list of numbers.") from e
    if arr.size == 0:
        raise ValidationError(f"{name} must not be empty.")
    if not np.all(np.isfinite(arr)):
        raise ValidationError(f"{name} must contain only finite numbers.")
    return arr


def _validate_normalized(loads: np.ndarray, *, name: str) -> None:
    """Ensure loads are normalized utilization values in [0, 1]."""
    if np.any(loads < 0.0) or np.any(loads > 1.0):
        raise ValidationError(f"{name} values must be in [0, 1].")


def _make_dataset(series: np.ndarray, *, window: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create (X, y) from a 1D series using a sliding window.

    X[t] = [s[t-window], ..., s[t-1]]
    y[t] = s[t]
    """
    if window <= 0:
        raise ValidationError("window must be a positive integer.")
    if series.size < window + 1:
        raise ValidationError(f"Need at least window+1={window+1} points to train.")

    # Efficiently generate rolling windows.
    X = np.lib.stride_tricks.sliding_window_view(series, window_shape=window)[:-1]
    y = series[window:]
    return X.astype(float), y.astype(float)


@dataclass(frozen=True)
class ModelConfig:
    """Hyperparameters for the feedforward neural net."""

    window: int = 5
    hidden_layer_sizes: Tuple[int, ...] = (32, 16)
    max_iter: int = 500
    random_state: int = 42


def train_model(history_loads: Sequence[float], config: ModelConfig = ModelConfig()) -> Pipeline:
    """
    Train a feedforward model to predict the next server load.

    Args:
        history_loads: 1D sequence of past loads (normalized to [0, 1]).
        config: ModelConfig controlling window size and MLP settings.

    Returns:
        A scikit-learn Pipeline (StandardScaler -> MLPRegressor).
    """
    series = _to_1d_float_array(history_loads, name="history_loads")
    _validate_normalized(series, name="history_loads")

    X, y = _make_dataset(series, window=config.window)

    # Simple feedforward neural network with standardized inputs.
    model: Pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            (
                "mlp",
                MLPRegressor(
                    hidden_layer_sizes=config.hidden_layer_sizes,
                    max_iter=config.max_iter,
                    random_state=config.random_state,
                    activation="relu",
                    solver="adam",
                ),
            ),
        ]
    )
    model.fit(X, y)
    return model


def predict_next_load(
    history_loads: Sequence[float],
    model: Pipeline,
    config: ModelConfig = ModelConfig(),
) -> float:
    """
    Predict the next load from the most recent `window` values.

    Args:
        history_loads: 1D sequence of past loads (normalized to [0, 1]).
        model: A trained model returned by train_model().
        config: Must match the window size used during training.

    Returns:
        Predicted next load in [0, 1].
    """
    series = _to_1d_float_array(history_loads, name="history_loads")
    _validate_normalized(series, name="history_loads")

    if series.size < config.window:
        raise ValidationError(f"Need at least window={config.window} points to predict.")

    recent = series[-config.window :].reshape(1, -1)
    yhat = float(model.predict(recent)[0])
    return float(np.clip(yhat, 0.0, 1.0))


if __name__ == "__main__":
    # Minimal example usage.
    example = [0.10, 0.12, 0.11, 0.15, 0.18, 0.20, 0.22]
    cfg = ModelConfig(window=5)
    m = train_model(example, cfg)
    print("Predicted next load:", predict_next_load(example, m, cfg))

