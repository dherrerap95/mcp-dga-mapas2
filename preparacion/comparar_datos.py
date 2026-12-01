# Compara dos versiones de los datos procesados sin considerar la fecha de descarga y lista los archivos que cambian.
import argparse
import json
import sys
from pathlib import Path

IGNORAR = {"catalogo.json": ["fecha_descarga"]}


# Lee un archivo como bytes, o como JSON sin los campos que solo registran la fecha de descarga.
def contenido(ruta, relativa):
    if relativa in IGNORAR:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        for campo in IGNORAR[relativa]:
            datos.pop(campo, None)
        return json.dumps(datos, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return ruta.read_bytes()


# Devuelve los archivos agregados, quitados y modificados entre dos carpetas.
def comparar(anterior, nuevo):
    a = {p.relative_to(anterior).as_posix(): p for p in anterior.rglob("*") if p.is_file()}
    b = {p.relative_to(nuevo).as_posix(): p for p in nuevo.rglob("*") if p.is_file()}
    agregados = sorted(set(b) - set(a))
    quitados = sorted(set(a) - set(b))
    modificados = sorted(r for r in set(a) & set(b) if contenido(a[r], r) != contenido(b[r], r))
    return agregados, quitados, modificados


# Imprime el resumen y, si se pide, escribe la cantidad de cambios en el archivo de entorno de GitHub Actions.
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("anterior", type=Path)
    ap.add_argument("nuevo", type=Path)
    ap.add_argument("--entorno", type=Path)
    a = ap.parse_args()
    agregados, quitados, modificados = comparar(a.anterior, a.nuevo)
    total = len(agregados) + len(quitados) + len(modificados)
    print(f"Archivos agregados: {len(agregados)}, quitados: {len(quitados)}, modificados: {len(modificados)}")
    for titulo, lista in (("agregado", agregados), ("quitado", quitados), ("modificado", modificados)):
        for r in lista[:20]:
            print(f"  {titulo}: {r}")
    if a.entorno:
        with open(a.entorno, "a", encoding="utf-8") as f:
            f.write(f"CAMBIOS={total}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
