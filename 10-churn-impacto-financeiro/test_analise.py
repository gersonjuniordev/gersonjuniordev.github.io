import numpy as np
import pytest

from analise import lucro


def test_lucro_conta_so_abordados():
    mens = np.array([100.0, 100.0, 100.0])
    churn = np.array([1, 0, 1])
    # vale 100*0,4*12 = 480; sucesso 30% -> 144; menos 50 da oferta
    assert lucro(np.array([1, 0, 0]), churn, mens) == pytest.approx(94)
    assert lucro(np.array([1, 1, 0]), churn, mens) == pytest.approx(44)
    assert lucro(np.zeros(3), churn, mens) == 0
