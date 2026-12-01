# Pruebas de la conversión de texto a número de los informes originales.
import numpy as np
import pandas as pd
import pytest

import comun


# Cada texto numérico da exactamente el mismo valor que float() de Python, con redondeo correcto.
@pytest.mark.parametrize("dtype", [object, "string"])
def test_redondeo_correcto(dtype):
    textos = ["2.78", "3.8", " 3.818458355377116 ", "0.1", "1.36", "2.53", "3.2214", "-0.14", "1e3", "12", "0.0001"]
    r = comun.a_numero(pd.Series(textos, dtype=dtype))
    for t, v in zip(textos, r):
        assert v == float(t.strip())


# El mismo texto da siempre el mismo valor, aunque se repita muchas veces en la serie.
def test_mismo_texto_mismo_valor():
    textos = ["2.78", "2.7800", "2.78 "] * 1000
    r = comun.a_numero(pd.Series(textos))
    assert r.nunique() == 1 and r.iloc[0] == 2.78


# Vacíos, faltantes y textos que no son números quedan como faltantes; el índice se conserva.
def test_no_numeros():
    s = pd.Series(["", "  ", None, "abc", "1,5", "7"], index=[10, 11, 12, 13, 14, 15])
    r = comun.a_numero(s)
    assert list(r.index) == [10, 11, 12, 13, 14, 15]
    assert r.isna().tolist() == [True, True, True, True, True, False]
    assert r.iloc[-1] == 7.0 and r.dtype == np.float64
