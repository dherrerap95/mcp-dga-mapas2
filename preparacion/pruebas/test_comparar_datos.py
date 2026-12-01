# Pruebas de la comparación entre versiones de los datos procesados.
import json

import comparar_datos as cd


# Arma una carpeta de datos con un catálogo y una serie.
def carpeta(base, fecha, serie=b"\x01\x02", altitud=None):
    base.mkdir()
    (base / "series").mkdir()
    (base / "catalogo.json").write_text(json.dumps({"fuente": "Mapas DGA", "fecha_descarga": fecha}), encoding="utf-8")
    (base / "estaciones.json").write_text(json.dumps({"altitud": [altitud]}), encoding="utf-8")
    (base / "series" / "05410002.bin").write_bytes(serie)
    return base


# Dos versiones que solo difieren en la fecha de descarga no tienen cambios.
def test_solo_fecha(tmp_path):
    a = carpeta(tmp_path / "a", "2026-11-24")
    b = carpeta(tmp_path / "b", "2026-11-30")
    assert cd.comparar(a, b) == ([], [], [])


# Un cambio de metadatos o de una serie se detecta.
def test_cambios_reales(tmp_path):
    a = carpeta(tmp_path / "a", "2026-11-24")
    b = carpeta(tmp_path / "b", "2026-11-30", serie=b"\x01\x03", altitud=730.0)
    assert cd.comparar(a, b) == ([], [], ["estaciones.json", "series/05410002.bin"])


# Archivos agregados y quitados se detectan, y la cantidad de cambios queda en el archivo de entorno.
def test_agregados_quitados(tmp_path, monkeypatch):
    a = carpeta(tmp_path / "a", "2026-11-24")
    b = carpeta(tmp_path / "b", "2026-11-24")
    (a / "series" / "viejo.bin").write_bytes(b"x")
    (b / "series" / "nuevo.bin").write_bytes(b"y")
    assert cd.comparar(a, b) == (["series/nuevo.bin"], ["series/viejo.bin"], [])
    entorno = tmp_path / "entorno"
    monkeypatch.setattr("sys.argv", ["comparar_datos.py", str(a), str(b), "--entorno", str(entorno)])
    cd.main()
    assert entorno.read_text(encoding="utf-8") == "CAMBIOS=2\n"
