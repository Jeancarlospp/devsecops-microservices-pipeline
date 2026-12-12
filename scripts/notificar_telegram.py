#!/usr/bin/env python3
"""Avisa al grupo de Telegram del equipo que un PR quedó bloqueado por el análisis de seguridad (sección 4.5).

El mensaje sigue la Figura 9 del enunciado y lleva los diez campos obligatorios. No incluye fragmentos de código
ni rutas de archivos: solo la clasificación de cada hallazgo. Los datos del PR salen del evento de GitHub Actions
(``GITHUB_EVENT_PATH``) y los del análisis, del reporte de vulnminer.

El envío usa HTTPS con tiempo límite y las credenciales ``TELEGRAM_BOT_TOKEN`` y ``TELEGRAM_CHAT_ID`` (GitHub Secrets,
sección 4.5.2). Un fallo de Telegram solo se registra como advertencia y el script termina siempre en 0: el bloqueo
del merge depende del job de análisis, no de la notificación.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from resumen_analisis import SEVERIDADES, cargar_reporte, hallazgos_del_reporte, objeto, una_linea

API_TELEGRAM = "https://api.telegram.org"
TIEMPO_LIMITE = 10
MAXIMO_VULNERABILIDADES = 10
MAXIMO_MOTIVO = 200
ICONOS_SEVERIDAD = {"Crítica": "🔴", "Alta": "🟠", "Media": "🟡", "Baja": "🔵"}


def texto(valor: object) -> str:
    """Valor seguro para el modo HTML de Telegram: ramas, nombres y motivos los controla el autor del PR."""
    if valor is None or valor == "":
        return "—"
    return html.escape(una_linea(valor))


def cargar_pull_request(ruta: str | None) -> dict:
    """El objeto ``pull_request`` del evento, o uno vacío si no se puede leer."""
    if not ruta:
        return {}
    return objeto(objeto(cargar_reporte(Path(ruta))).get("pull_request"))


def contexto_del_run(entorno: dict[str, str]) -> dict:
    """Repositorio, PR, desarrollador, commit, ramas y enlace del run según GitHub Actions."""
    pull_request = cargar_pull_request(entorno.get("GITHUB_EVENT_PATH"))
    cabeza, destino = objeto(pull_request.get("head")), objeto(pull_request.get("base"))
    repositorio = entorno.get("GITHUB_REPOSITORY", "")
    servidor = entorno.get("GITHUB_SERVER_URL", "https://github.com")
    run = entorno.get("GITHUB_RUN_ID", "")
    return {
        "repositorio": repositorio,
        "desarrollador": objeto(pull_request.get("user")).get("login"),
        "pull_request": pull_request.get("number"),
        "commit": cabeza.get("sha"),
        "rama_origen": cabeza.get("ref"),
        "rama_destino": destino.get("ref"),
        "enlace": f"{servidor}/{repositorio}/actions/runs/{run}" if repositorio and run else "",
    }


def microservicios_afectados(hallazgos: list[dict]) -> str:
    """Solo los microservicios con hallazgos: el resumen del reporte también cuenta los que quedaron en cero."""
    return ", ".join(sorted({str(h["microservicio"]) for h in hallazgos if h.get("microservicio")}))


def linea_vulnerabilidad(numero: int, hallazgo: dict) -> str:
    categoria = objeto(hallazgo.get("categoria"))
    severidad = hallazgo.get("severidad")
    nombre = f"{categoria.get('codigo', '')} {categoria.get('nombre', '')}".strip()
    icono = ICONOS_SEVERIDAD.get(severidad, "⚠️")
    detalle = f"{texto(severidad)} · {texto(hallazgo.get('microservicio'))}"
    return f"{icono} Vulnerabilidad {numero}: {texto(nombre)} ({detalle})"


def resultados(reporte: dict | None, hallazgos: list[dict], codigo: str) -> list[str]:
    """Sección «Resultados del análisis»: cada vulnerabilidad con su categoría y severidad, o el motivo del error."""
    if reporte is None and codigo == "1":
        return ["⚠️ Se detectaron vulnerabilidades, pero el reporte no está disponible: consúltalo en GitHub Actions."]
    if codigo != "1" or reporte is None:
        # El motivo puede traer rutas o la salida de git: se recorta para no divulgar de más ni pasar el límite de
        # Telegram (4096 caracteres).
        motivo = una_linea(objeto(reporte).get("error") or "el análisis no generó un reporte válido")
        if len(motivo) > MAXIMO_MOTIVO:
            motivo = motivo[:MAXIMO_MOTIVO] + "…"
        return [f"⚠️ El análisis no pudo completarse (código {texto(codigo)}): {texto(motivo)}"]
    lineas = [linea_vulnerabilidad(n, h) for n, h in enumerate(hallazgos[:MAXIMO_VULNERABILIDADES], start=1)]
    if len(hallazgos) > MAXIMO_VULNERABILIDADES:
        lineas.append(f"… y {len(hallazgos) - MAXIMO_VULNERABILIDADES} más en el reporte.")
    por_severidad = objeto(objeto(reporte.get("resumen")).get("por_severidad"))
    conteo = " · ".join(f"{s} {texto(por_severidad.get(s, 0))}" for s in SEVERIDADES)
    total = reporte.get("total_hallazgos", len(hallazgos))
    return [*lineas, f"🛡 <b>Total de vulnerabilidades detectadas:</b> {texto(total)}", f"📊 {conteo}"]


def generar_mensaje(reporte: dict | None, contexto: dict, codigo: str) -> str:
    """Mensaje en HTML de Telegram con los diez campos de la sección 4.5."""
    datos = objeto(reporte)
    hallazgos = hallazgos_del_reporte(datos)
    # El evento manda; el reporte completa lo que falte (el análisis guarda los mismos datos del PR).
    pr = {
        **contexto,
        **{k: contexto[k] or datos.get(k) for k in ("commit", "pull_request", "rama_origen", "rama_destino")},
    }
    estado = "Integración rechazada" if codigo == "1" else "Integración bloqueada por un error del análisis"
    enlace = pr["enlace"]
    lineas = [
        "🚨 <b>ALERTA DE SEGURIDAD: MERGE BLOQUEADO</b>",
        "",
        f"📦 <b>Repositorio:</b> {texto(pr['repositorio'])}",
        f"👤 <b>Desarrollador:</b> {texto(pr['desarrollador'])}",
        f"🔀 <b>Pull Request:</b> #{texto(pr['pull_request'])}",
        f"🔖 <b>Commit:</b> <code>{texto(str(pr['commit'] or '')[:7])}</code>",
        f"🌿 <b>Integración:</b> {texto(pr['rama_origen'])} → {texto(pr['rama_destino'])}",
        f"🧩 <b>Microservicios:</b> {texto(microservicios_afectados(hallazgos))}",
        "──────────────",
        "🔍 <b>Resultados del análisis</b>",
        *resultados(reporte, hallazgos, codigo),
        "",
        f"🔒 <b>Estado:</b> {estado}",
        "",
        f'🔗 <a href="{html.escape(enlace)}">Consultar reporte en GitHub Actions</a>' if enlace else "🔗 —",
    ]
    return "\n".join(lineas)


def descripcion_http(error: urllib.error.HTTPError) -> str:
    """Código HTTP y descripción que devuelve Telegram (por ejemplo «Bad Request: chat not found»)."""
    try:
        descripcion = objeto(json.loads(error.read())).get("description")
    except (OSError, ValueError):
        descripcion = None
    return f"HTTP {error.code}" + (f": {descripcion}" if descripcion else "")


def enviar(token: str, chat_id: str, mensaje: str) -> str | None:
    """Envía el mensaje; devuelve None si Telegram lo aceptó o el motivo del fallo, nunca con el token."""
    cuerpo = {"chat_id": chat_id, "text": mensaje, "parse_mode": "HTML", "disable_web_page_preview": True}
    # La URL es siempre la constante HTTPS de Telegram: no hay esquemas file: ni personalizados.
    solicitud = urllib.request.Request(  # noqa: S310
        f"{API_TELEGRAM}/bot{token}/sendMessage",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(solicitud, timeout=TIEMPO_LIMITE) as respuesta:  # noqa: S310
            aceptado = objeto(json.loads(respuesta.read())).get("ok") is True
        motivo = None if aceptado else "Telegram no confirmó el envío"
    except urllib.error.HTTPError as error:
        motivo = descripcion_http(error)
    except urllib.error.URLError as error:
        motivo = f"sin conexión con Telegram ({error.reason})"
    except (OSError, ValueError) as error:  # incluye TimeoutError
        motivo = f"sin respuesta válida de Telegram ({type(error).__name__})"
    return una_linea(motivo.replace(token, "***")) if motivo else None


def notificar(reporte: Path, codigo: str, entorno: dict[str, str]) -> str | None:
    """Genera el mensaje, lo deja en el log y lo envía; devuelve el motivo si no se pudo enviar."""
    mensaje = generar_mensaje(cargar_reporte(reporte), contexto_del_run(entorno), codigo)
    print(mensaje)
    token, chat_id = entorno.get("TELEGRAM_BOT_TOKEN", ""), entorno.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id:
        return "faltan los secretos TELEGRAM_BOT_TOKEN o TELEGRAM_CHAT_ID"
    return enviar(token, chat_id, mensaje)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reporte", type=Path, help="ruta de analisis.json")
    parser.add_argument("--codigo", default="", help="código de salida de vulnminer")
    args = parser.parse_args()
    try:
        motivo = notificar(args.reporte, args.codigo, dict(os.environ))
    except Exception as error:  # noqa: BLE001 — la notificación nunca debe cambiar el resultado del pipeline
        motivo = f"error inesperado al notificar ({type(error).__name__})"
    if motivo:
        print(f"::warning::No se pudo enviar la notificación a Telegram: {motivo}. El merge sigue bloqueado.")
    else:
        print("Notificación enviada a Telegram.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
