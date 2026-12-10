from app.main import collect, loopback_payload, summarize


def test_collect_tolera_fallos():
    def falla():
        raise RuntimeError("sin acceso")

    def ok():
        return [{"nombre": "r1", "origen": "x", "estado": "online"}]
    devices, errors = collect({"a": ok, "b": falla})
    assert len(devices) == 1 and errors == ["b"]


def test_resumen_cuenta_alertas():
    devices = [{"nombre": "sw1", "origen": "Meraki", "estado": "offline"}]
    assert "1 con alerta" in summarize(devices, [])


def test_payload():
    data = loopback_payload(5, "10.0.0.5", "t")["ietf-interfaces:interface"]
    assert data["name"] == "Loopback5"
