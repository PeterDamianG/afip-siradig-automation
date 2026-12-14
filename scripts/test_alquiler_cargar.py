"""Pruebas del cargador de alquiler. Correr antes de cargar:
    ./.venv/bin/python scripts/test_alquiler_cargar.py

Errores reales que cubren estas pruebas (no repetir):
- El POST editó un registro existente y la grilla devolvió el total del registro
  completo, no el de los meses nuevos. El cargador buscaba el total nuevo, no
  encontraba el id y dejaba el control sin actualizar aunque la carga hubiera
  funcionado.
- Un registro enviado no se puede editar. Si el contrato ya tiene un registro
  enviado y hay meses nuevos, hay que crear un registro nuevo, no reusar el
  `registro_id` viejo.
"""
from alquiler_cargar import _buscar_id, fusionar_meses, registro_editable


def _contrato(registros):
    return {"registros": registros}


def prueba_registro_editable():
    contrato = _contrato([
        {"registro_id": "1", "meses": [{"mes": 1}], "estado": "enviado"},
        {"registro_id": "2", "meses": [{"mes": 2}], "estado": "cargado"},
    ])
    elegido = registro_editable(contrato)
    assert elegido and elegido["registro_id"] == "2", elegido

    contrato["registros"][1]["estado"] = "enviado"
    assert registro_editable(contrato) is None, "todos enviados: debe crear uno nuevo"

    # Sin registros también debe devolver None.
    assert registro_editable(_contrato([])) is None


def prueba_fusionar_en_registro_existente():
    contrato = _contrato([
        {"registro_id": "2", "meses": [{"mes": 2}], "estado": "cargado"},
    ])
    fusionar_meses(contrato, "2", [{"mes": 2}, {"mes": 3}, {"mes": 1}])
    regs = contrato["registros"]
    assert len(regs) == 1, "no debe crear un registro nuevo al editar"
    assert [m["mes"] for m in regs[0]["meses"]] == [1, 2, 3], regs[0]["meses"]

    # Volver a fusionar los mismos meses no debe duplicarlos.
    fusionar_meses(contrato, "2", [{"mes": 3}])
    assert [m["mes"] for m in regs[0]["meses"]] == [1, 2, 3], "mes duplicado"


def prueba_fusionar_registro_nuevo():
    contrato = _contrato([])
    fusionar_meses(contrato, "9", [{"mes": 12}, {"mes": 11}])
    regs = contrato["registros"]
    assert len(regs) == 1 and regs[0]["registro_id"] == "9", regs
    assert [m["mes"] for m in regs[0]["meses"]] == [11, 12], regs[0]["meses"]


def prueba_buscar_id_nuevo():
    respuesta = {"datos": {"filas": [
        {"idReg": 1, "celdas": ["20123456789", "PROVEEDOR", "Marzo - Diciembre", "1000000.00"]},
        {"idReg": 2, "celdas": ["20123456789", "PROVEEDOR", "Noviembre - Diciembre", "250000.00"]},
        {"idReg": 3, "celdas": ["99999999999", "OTRO", "Noviembre - Diciembre", "250000.00"]},
    ]}}
    assert _buscar_id(respuesta, "20123456789", 250000.00) == 2
    assert _buscar_id(respuesta, "20123456789", 250000.01) is None
    assert _buscar_id(respuesta, "20123456789", 1000000.00) == 1


def main():
    fallos = []
    for prueba in (
        prueba_registro_editable,
        prueba_fusionar_en_registro_existente,
        prueba_fusionar_registro_nuevo,
        prueba_buscar_id_nuevo,
    ):
        try:
            prueba()
        except AssertionError as e:
            fallos.append(f"{prueba.__name__}: {e}")
        except Exception as e:
            fallos.append(f"{prueba.__name__}: {type(e).__name__}: {e}")
    for f in fallos:
        print("FALLA:", f)
    print("OK" if not fallos else f"{len(fallos)} fallas")
    raise SystemExit(1 if fallos else 0)


if __name__ == "__main__":
    main()
