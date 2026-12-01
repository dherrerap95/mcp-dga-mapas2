# Pruebas de la conversión de texto a número de los informes originales.
import numpy as np
import pandas as pd
import pytest

import comun


# Cada texto numérico da el valor de float() de Python redondeado a 15 cifras significativas.
@pytest.mark.parametrize("dtype", [object, "string"])
def test_redondeo_correcto(dtype):
    textos = ["2.78", "3.8", " 3.818458355377116 ", "0.1", "1.36", "2.53", "3.2214", "-0.14", "1e3", "12", "0.0001"]
    r = comun.a_numero(pd.Series(textos, dtype=dtype))
    for t, v in zip(textos, r):
        assert v == float(f"{float(t.strip()):.15g}")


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


# El ruido de redondeo binario con que la fuente exporta algunos valores se elimina: ambos textos dan el mismo número.
@pytest.mark.parametrize("ruido, limpio", [("2.7800000000000002", "2.78"), ("-0.13999999999998636", "-0.1399999999999863"),
                                           ("23.199507854465406", "23.19950785446541"), ("1.3599999999999999", "1.36")])
def test_ruido_de_redondeo(ruido, limpio):
    r = comun.a_numero(pd.Series([ruido, limpio]))
    assert r.iloc[0] == r.iloc[1]
