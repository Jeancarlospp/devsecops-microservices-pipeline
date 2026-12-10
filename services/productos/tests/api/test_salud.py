def test_health_responde_sin_token(cliente):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_no_expone_documentacion_automatica(cliente):
    for ruta in ("/docs", "/redoc", "/openapi.json"):
        assert cliente.get(ruta).status_code == 404


def test_agrega_cabeceras_de_seguridad(cliente):
    cabeceras = cliente.get("/productos").headers
    assert cabeceras["x-content-type-options"] == "nosniff"
    assert cabeceras["x-frame-options"] == "DENY"
    assert cabeceras["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"


def test_las_cabeceras_tambien_van_en_errores(cliente):
    assert cliente.get("/productos/abc").headers["x-content-type-options"] == "nosniff"
