import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import backend


def test_project_environment():
    root = Path(__file__).resolve().parents[1]
    assert sys.prefix != sys.base_prefix
    assert Path(sys.prefix).samefile(root / ".venv")
    assert Path(backend.__file__).samefile(root / "backend" / "__init__.py")
    for module in (np, pd, pytest):
        assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())


def test_numerical_operations():
    values = np.array([1, 2, 3])
    assert values.sum() == 6
    assert pd.Series(values).mean() == pytest.approx(2.0)
