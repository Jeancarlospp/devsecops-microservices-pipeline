"""Comprueba el mensaje de Telegram (sección 4.5, Figura 9) y que un fallo del envío no cambie el resultado (E12)."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import urllib.error
from html.parser import HTMLParser
from pathlib import Path

import pytest

CARPETA_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(CARPETA_SCRIPTS))

import notificar_telegram  # noqa: E402

TOKEN = "123456:TOKEN-DE-PRUEBA"  # noqa: S105 (token ficticio, nunca uno real)
FRAGMENTO_DE_CODIGO = 'db.query("SELECT * FROM productos WHERE nombre = " + req.query.q)'
ENLACE = "https://github.com/equipo/proyecto/actions/runs/99"


def hallazgo(numero: int, severidad: str = "Crítica", nombre: str = "Control de acceso deficiente") -> dict:
    return {
        "id": f"VM-{numero:03d}",
        "microservicio": "pedidos",
        "archivo": "src/rutas/secreto_interno.js",
        "linea": 7,
        "categoria": {"codigo": "A01:2025", "nombre": nombre, "probabilidad": 0.99},
        "severidad": severidad,
        "evidencia": {"fragmento": [{"linea": 7, "codigo": FRAGMENTO_DE_CODIGO, "resaltada": True}]},
        "recomendacion": "Verificar el rol antes de responder.",
        "bloqueante": True,
    }


def reporte(hallazgos: list[dict], **extra) -> dict:
    return {
        "commit": "a8c42f1aa0000000000000000000000000000000",
        "pull_request": 25,
        "rama_origen": "feature/login",
        "rama_destino": "dev",
        "resultado_general": "RECHAZADO",
        "total_hallazgos": len(hallazgos),
        "resumen": {
            "por_severidad": {"Crítica": 1, "Alta": 1, "Media": 0, "Baja": 0},
            "por_microservicio": {"auth": 0, "pedidos": len(hallazgos), "productos": 0},
        },
        "hallazgos": hallazgos,
        **extra,
    }


def contexto(**cambios) -> dict:
    return {
        "repositorio": "equipo/proyecto",
        "desarrollador": "developer01",
        "pull_request": 25,
        "commit": "a8c42f1aa0000000000000000000000000000000",
        "rama_origen": "feature/login",
        "rama_destino": "dev",
        "enlace": ENLACE,
        **cambios,
    }


def mensaje_con_dos_hallazgos() -> str:
    hallazgos = [hallazgo(1), hallazgo(2, "Alta", "Configuración de seguridad incorrecta")]
    return notificar_telegram.generar_mensaje(reporte(hallazgos), contexto(), "1")


def test_el_mensaje_lleva_los_diez_campos_de_la_figura_9():
    mensaje = mensaje_con_dos_hallazgos()

    assert "ALERTA DE SEGURIDAD: MERGE BLOQUEADO" in mensaje
    assert "<b>Repositorio:</b> equipo/proyecto" in mensaje
    assert "<b>Desarrollador:</b> developer01" in mensaje
    assert "<b>Pull Request:</b> #25" in mensaje
    assert "<b>Commit:</b> <code>a8c42f1</code>" in mensaje
    assert "<b>Integración:</b> feature/login → dev" in mensaje
    assert "<b>Microservicios:</b> pedidos\n" in mensaje
    assert "🔴 Vulnerabilidad 1: A01:2025 Control de acceso deficiente (Crítica · pedidos)" in mensaje
    assert "🟠 Vulnerabilidad 2: A01:2025 Configuración de seguridad incorrecta (Alta · pedidos)" in mensaje
    assert "<b>Total de vulnerabilidades detectadas:</b> 2" in mensaje
    assert "Crítica 1 · Alta 1 · Media 0 · Baja 0" in mensaje
    assert "<b>Estado:</b> Integración rechazada" in mensaje
    assert f'<a href="{ENLACE}">Consultar reporte en GitHub Actions</a>' in mensaje


def test_el_mensaje_no_incluye_codigo_rutas_ni_recomendaciones():
    mensaje = mensaje_con_dos_hallazgos()

    assert "SELECT" not in mensaje
    assert "secreto_interno" not in mensaje
    assert "Verificar el rol" not in mensaje


def test_escapa_el_html_que_controla_el_autor_del_pr():
    datos = contexto(rama_origen='feature/<a href="x">&', desarrollador="<b>dev</b>")
    mensaje = notificar_telegram.generar_mensaje(reporte([hallazgo(1)]), datos, "1")

    assert "feature/&lt;a href=&quot;x&quot;&gt;&amp;" in mensaje
    assert "&lt;b&gt;dev&lt;/b&gt;" in mensaje
    assert '<a href="x">' not in mensaje


class EtiquetasHTML(HTMLParser):
    """Registra las etiquetas del mensaje para comprobar que Telegram podrá interpretarlo (modo HTML)."""

    def __init__(self):
        super().__init__()
        self.abiertas: list[str] = []
        self.usadas: set[str] = set()

    def handle_starttag(self, etiqueta, atributos):
        self.abiertas.append(etiqueta)
        self.usadas.add(etiqueta)

    def handle_endtag(self, etiqueta):
        assert self.abiertas.pop() == etiqueta


@pytest.mark.parametrize("hostil", ["<script>x</script>", 'a & b < c > "d"', "</b><a href='http://malo'>", "<code>"])
def test_telegram_siempre_puede_interpretar_el_html(hostil):
    hallazgos = [hallazgo(1, severidad=hostil, nombre=hostil) | {"microservicio": hostil}]
    datos = reporte(hallazgos, error=hostil)
    contexto_hostil = contexto(repositorio=hostil, desarrollador=hostil, rama_origen=hostil, rama_destino=hostil)
    for codigo in ("1", "2"):
        analizador = EtiquetasHTML()
        analizador.feed(notificar_telegram.generar_mensaje(datos, contexto_hostil, codigo))
        analizador.close()

        assert analizador.abiertas == []
        assert analizador.usadas <= {"b", "code", "a"}


def test_un_error_del_analisis_muestra_el_motivo_y_bloquea():
    datos = reporte([], resultado_general="ERROR", error="modelo alterado: la huella SHA256 no coincide")
    mensaje = notificar_telegram.generar_mensaje(datos, contexto(), "2")

    assert "El análisis no pudo completarse (código 2): modelo alterado" in mensaje
    assert "<b>Estado:</b> Integración bloqueada por un error del análisis" in mensaje


def test_un_motivo_largo_se_recorta():
    datos = reporte([], resultado_general="ERROR", error="git diff falló: " + "x" * 5000)
    mensaje = notificar_telegram.generar_mensaje(datos, contexto(), "2")

    assert "x" * notificar_telegram.MAXIMO_MOTIVO not in mensaje
    assert "…" in mensaje
    assert len(mensaje) < 1500


def test_con_vulnerabilidades_y_sin_reporte_no_lo_presenta_como_error():
    mensaje = notificar_telegram.generar_mensaje(None, contexto(), "1")

    assert "Se detectaron vulnerabilidades, pero el reporte no está disponible" in mensaje
    assert "no pudo completarse" not in mensaje
    assert "<b>Estado:</b> Integración rechazada" in mensaje


def test_sin_reporte_usa_los_datos_del_evento():
    mensaje = notificar_telegram.generar_mensaje(None, contexto(), "")

    assert "el análisis no generó un reporte válido" in mensaje
    assert "<b>Pull Request:</b> #25" in mensaje
    assert "<b>Integración:</b> feature/login → dev" in mensaje


def test_limita_la_cantidad_de_vulnerabilidades_listadas():
    hallazgos = [hallazgo(n) for n in range(1, 14)]
    mensaje = notificar_telegram.generar_mensaje(reporte(hallazgos), contexto(), "1")

    assert "Vulnerabilidad 10:" in mensaje
    assert "Vulnerabilidad 11:" not in mensaje
    assert "… y 3 más en el reporte." in mensaje
    assert "<b>Total de vulnerabilidades detectadas:</b> 13" in mensaje


def test_el_contexto_sale_del_evento_del_pull_request(tmp_path):
    evento = tmp_path / "evento.json"
    pull_request = {
        "number": 7,
        "user": {"login": "josu4ss"},
        "head": {"ref": "feature/x", "sha": "abc1234def"},
        "base": {"ref": "dev"},
    }
    evento.write_text(json.dumps({"pull_request": pull_request}), encoding="utf-8")
    entorno = {"GITHUB_EVENT_PATH": str(evento), "GITHUB_REPOSITORY": "equipo/proyecto", "GITHUB_RUN_ID": "99"}

    datos = notificar_telegram.contexto_del_run(entorno)

    assert datos == contexto(desarrollador="josu4ss", pull_request=7, commit="abc1234def", rama_origen="feature/x")


def simular_urlopen(monkeypatch, resultado) -> list:
    llamadas = []

    def urlopen(solicitud, timeout):
        llamadas.append((solicitud, timeout))
        if isinstance(resultado, BaseException):
            raise resultado
        return io.BytesIO(json.dumps(resultado).encode("utf-8"))

    monkeypatch.setattr(notificar_telegram.urllib.request, "urlopen", urlopen)
    return llamadas


def test_envia_por_https_con_tiempo_limite(monkeypatch):
    llamadas = simular_urlopen(monkeypatch, {"ok": True})

    assert notificar_telegram.enviar(TOKEN, "-100123", "hola") is None

    solicitud, timeout = llamadas[0]
    assert solicitud.full_url == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert solicitud.get_method() == "POST"
    assert timeout == notificar_telegram.TIEMPO_LIMITE
    cuerpo = json.loads(solicitud.data)
    assert cuerpo["chat_id"] == "-100123"
    assert cuerpo["parse_mode"] == "HTML"


def error_http(codigo: int, descripcion: str) -> urllib.error.HTTPError:
    cuerpo = io.BytesIO(json.dumps({"ok": False, "description": descripcion}).encode("utf-8"))
    return urllib.error.HTTPError(f"https://api.telegram.org/bot{TOKEN}/sendMessage", codigo, "x", {}, cuerpo)


@pytest.mark.parametrize(
    ("resultado", "motivo_esperado"),
    [
        (error_http(400, "Bad Request: chat not found"), "HTTP 400: Bad Request: chat not found"),
        (error_http(401, f"Unauthorized {TOKEN}\n::error::inyectado"), "HTTP 401: Unauthorized *** ::error::inyectado"),
        (urllib.error.URLError("Name or service not known"), "sin conexión con Telegram (Name or service not known)"),
        (TimeoutError("timed out"), "sin respuesta válida de Telegram (TimeoutError)"),
        ({"ok": False}, "Telegram no confirmó el envío"),
    ],
)
def test_los_errores_de_envio_se_informan_sin_el_token(monkeypatch, resultado, motivo_esperado):
    simular_urlopen(monkeypatch, resultado)

    motivo = notificar_telegram.enviar(TOKEN, "-100123", "hola")

    assert motivo == motivo_esperado
    assert TOKEN not in motivo
    assert "\n" not in motivo


def test_un_error_inesperado_no_cambia_el_resultado(monkeypatch, capsys, tmp_path):
    def falla(*_):
        raise RuntimeError(TOKEN)

    monkeypatch.setattr(notificar_telegram, "notificar", falla)
    monkeypatch.setattr(sys, "argv", ["notificar_telegram.py", str(tmp_path / "analisis.json"), "--codigo", "1"])

    assert notificar_telegram.main() == 0
    salida = capsys.readouterr().out
    assert "::warning::No se pudo enviar la notificación a Telegram: error inesperado" in salida
    assert TOKEN not in salida


def test_sin_secretos_registra_el_aviso_y_termina_en_cero(tmp_path):
    ruta = tmp_path / "analisis.json"
    ruta.write_text(json.dumps(reporte([hallazgo(1)])), encoding="utf-8")
    entorno = {k: v for k, v in os.environ.items() if not k.startswith("TELEGRAM_")}
    entorno["PYTHONIOENCODING"] = "utf-8"

    resultado = subprocess.run(
        [sys.executable, str(CARPETA_SCRIPTS / "notificar_telegram.py"), str(ruta), "--codigo", "1"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=entorno,
        timeout=10,
        check=False,
    )

    assert resultado.returncode == 0
    assert "ALERTA DE SEGURIDAD: MERGE BLOQUEADO" in resultado.stdout
    assert "faltan los secretos TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID" in resultado.stdout
