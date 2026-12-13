"""Interfaz de línea de comandos de vulnminer (RF07).

vulnminer scan . --standards owasp2025,api2023 --format json,html --output ./reportes
vulnminer scan ../services --base origin/dev   (solo los archivos modificados respecto a la rama base)
vulnminer fragmento archivo.py            (analiza un fragmento suelto)
vulnminer fragmento --codigo "os.system('ping ' + host)" --lenguaje python
vulnminer info                            (modelo, métricas y categorías evaluadas)

Códigos de salida de ``scan`` (Tabla 1 del enunciado): 0 sin hallazgos que incumplan la política,
1 hallazgos que incumplen la política (el merge se bloquea), 2 error de ejecución (bloqueo preventivo).
"""

import argparse
import sys
from pathlib import Path

from . import ErrorVulnminer, __version__
from .integracion import datos_integracion
from .severidad import NIVELES

EXITO = 0
VULNERABILIDADES = 1
ERROR_EJECUCION = 2
RESULTADO_GENERAL = {EXITO: "APROBADO", VULNERABILIDADES: "RECHAZADO", ERROR_EJECUCION: "ERROR"}
# --fail-on: severidad mínima que bloquea el merge. Por defecto (acordado por el equipo) bloquea cualquier hallazgo.
SEVERIDAD_MINIMA = {"cualquiera": "Baja", "baja": "Baja", "media": "Media", "alta": "Alta", "critica": "Crítica"}
POLITICA_POR_DEFECTO = "cualquiera"


def _lista(valor, validos, nombre):
    elementos = [v.strip().lower() for v in valor.split(",") if v.strip()]
    malos = [v for v in elementos if v not in validos]
    if malos:
        raise ErrorVulnminer(f"{nombre} no válido(s): {', '.join(malos)}. Opciones: {', '.join(validos)}")
    return elementos


def _carpeta_salida(output):
    salida = Path(output)
    salida = salida if salida.is_absolute() else Path.cwd() / salida
    salida.mkdir(parents=True, exist_ok=True)
    # Un reporte de una ejecución anterior nunca debe quedar junto al de esta.
    for nombre in ("analisis.json", "analisis.html"):
        (salida / nombre).unlink(missing_ok=True)
    return salida


def _cabecera(raiz, args, codigo, total_hallazgos, hallazgos_bloqueantes):
    """Datos de la integración y decisión del análisis: van al inicio del reporte JSON."""
    return {
        **datos_integracion(raiz, args.base),
        "resultado_general": RESULTADO_GENERAL[codigo],
        "politica": args.fail_on,
        "total_hallazgos": total_hallazgos,
        "hallazgos_bloqueantes": hallazgos_bloqueantes,
    }


def _marcar_bloqueantes(hallazgos, politica):
    """Marca los hallazgos cuya severidad alcanza la mínima de la política y devuelve cuántos son."""
    minima = NIVELES.index(SEVERIDAD_MINIMA[politica])
    for hallazgo in hallazgos:
        hallazgo["bloqueante"] = NIVELES.index(hallazgo["severidad"]) >= minima
    return sum(h["bloqueante"] for h in hallazgos)


def comando_scan(args):
    from .analizador import analizar_proyecto, cargar_modelo
    from .cambios import archivos_modificados
    from .reportes import consola, encabezado, escribir_html, escribir_json

    raiz = Path(args.ruta).resolve()
    if not raiz.is_dir():
        raise ErrorVulnminer(f"{raiz} no es un directorio")
    estandares = _lista(args.standards, ["owasp2025", "api2023"], "estándar")
    formatos = _lista(args.format, ["json", "html"], "formato")
    if not estandares or not formatos:
        raise ErrorVulnminer("indique al menos un estándar y un formato")
    if args.threshold is not None and not 0 < args.threshold < 1:
        raise ErrorVulnminer("el umbral debe estar entre 0 y 1")
    modificados = archivos_modificados(raiz, args.base) if args.base is not None else None
    if not args.quiet:
        alcance = f"cambios respecto a {args.base}" if args.base is not None else "proyecto completo"
        print(f"Analizando {raiz} ({alcance}) ...", file=sys.stderr)
    modelo = cargar_modelo(args.modelo)
    progreso = None if args.quiet else (lambda m: print("  " + m, file=sys.stderr))
    resultado = analizar_proyecto(
        raiz, modelo, estandares, args.threshold, args.include_tests, progreso, solo_archivos=modificados
    )
    bloqueantes = _marcar_bloqueantes(resultado["hallazgos"], args.fail_on)
    codigo = VULNERABILIDADES if bloqueantes else EXITO
    cabecera = _cabecera(raiz, args, codigo, len(resultado["hallazgos"]), bloqueantes)
    # Mismo orden que el reporte de error: encabezado, integración y decisión, y después el análisis.
    resultado = {**encabezado(raiz), **cabecera, **resultado}
    salida = _carpeta_salida(args.output)
    rutas = []
    if "json" in formatos:
        rutas.append(escribir_json(resultado, salida / "analisis.json"))
    if "html" in formatos:
        rutas.append(escribir_html(resultado, salida / "analisis.html"))
    rel = [p.relative_to(Path.cwd()) if p.is_relative_to(Path.cwd()) else p for p in rutas]
    print(consola(resultado, rel, max_hallazgos=args.max_console, detalle=not args.summary))
    return codigo


def _escribir_reporte_de_error(args, detalle):
    """Si el análisis falla, deja igualmente analisis.json con resultado ERROR como evidencia (E08).

    Siempre es JSON, sin importar --format, porque es el reporte que lee el pipeline.
    """
    if args.comando != "scan":
        return
    try:
        from .reportes import encabezado, volcar_json

        raiz = Path(args.ruta).resolve()
        reporte = {**encabezado(raiz), **_cabecera(raiz, args, ERROR_EJECUCION, None, None), "error": detalle}
        volcar_json(reporte, _carpeta_salida(args.output) / "analisis.json")
    except Exception as e:
        # Escribir la evidencia no debe cambiar el resultado: el análisis ya terminó con código 2.
        print(f"aviso: no se pudo escribir el reporte de error ({type(e).__name__}: {e})", file=sys.stderr)


def comando_fragmento(args):
    from . import caracteristicas as C
    from .analizador import analizar_unidades, cargar_modelo
    from .catalogo import nombre_categoria
    from .segmentacion import EXT_LENGUAJE, Unidad, segmentar

    if args.codigo:
        codigo = args.codigo
    elif args.archivo and args.archivo != "-":
        codigo = Path(args.archivo).read_text(encoding="utf-8", errors="ignore")
    else:
        codigo = sys.stdin.read()
    lenguaje = args.lenguaje
    if not lenguaje and args.archivo and args.archivo != "-":
        lenguaje = EXT_LENGUAJE.get(Path(args.archivo).suffix.lower())
    lenguaje = lenguaje or _adivinar_lenguaje(codigo)
    extensiones = {"python": "py", "java": "java", "javascript": "js", "typescript": "ts"}
    nombre = args.archivo if args.archivo and args.archivo != "-" else f"fragmento.{extensiones.get(lenguaje, 'txt')}"
    unidades = segmentar(nombre, codigo) if args.archivo and args.archivo != "-" else []
    if not unidades:
        lineas = codigo.splitlines()
        unidades = [Unidad(nombre, lenguaje, "codigo", "fragmento", list(range(1, len(lineas) + 1)), codigo)]
    modelo = cargar_modelo(args.modelo)
    detectados = {id(d["unidad"]): d for d in analizar_unidades(modelo, unidades, umbral=args.threshold)}
    probas = modelo.predecir(unidades, args.threshold)
    print(f"Lenguaje: {lenguaje} | unidades analizadas: {len(unidades)} | umbral: {args.threshold or modelo.umbral}")
    for u, p in zip(unidades, probas, strict=False):
        d = detectados.get(id(u))
        print("\n" + "-" * 60)
        print(f"{u.nombre} (líneas {u.linea_inicio}-{u.linea_fin})")
        print(
            f"Predicción: {'VULNERABLE' if p['vulnerable'] else 'no vulnerable'}  P(vulnerable)={p['probabilidad']:.3f}"
        )
        if d:
            cats = [f"{c} ({q:.2f}) {nombre_categoria(c)}" for c, q in d["t10"] + d["api"]]
            categoria, confianza = p["categoria_sugerida"]
            pendiente = f"pendiente de revisión (sugerida {categoria} {confianza:.2f})"
            print("Categorías: " + ("; ".join(cats) if cats else pendiente))
            if d["cwe"]:
                print(f"CWE: {d['cwe']}")
            print(f"Línea más relevante: {d['linea']}")
        activos = [
            n for n, v in zip(C.nombres_caracteristicas(), C.vector(u), strict=False) if v > 0 and n.startswith("x_")
        ]
        ev = C.evidencias(u)
        if ev:
            print("Indicadores:")
            for n, lin, t in ev[:8]:
                print(f"  línea {lin}: {C.DESCRIPCION[n]} -> {t[:90]}")
        if activos:
            print("Patrones combinados: " + ", ".join(activos))
    return 0


def _adivinar_lenguaje(codigo):
    import re

    puntos = {
        "python": len(re.findall(r"^\s*(def |import |from \w+ import|@\w+)|:\s*$|\bself\b|\bNone\b", codigo, re.M)),
        "java": len(re.findall(r"\b(public|private|protected|void|String|new \w+\(|@\w+Mapping|throws)\b", codigo)),
        "typescript": len(
            re.findall(
                r":\s*(string|number|boolean|any|Promise<)|@(Controller|Injectable|Get|Post)\(|\binterface\b", codigo
            )
        ),
        "javascript": len(re.findall(r"\b(const|let|var|function|require\(|=>|module\.exports|req\.|res\.)", codigo)),
    }
    return max(puntos, key=puntos.get)


def comando_info(args):
    from .analizador import cargar_modelo
    from .catalogo import CATEGORIAS, nombre_categoria

    m = cargar_modelo(args.modelo)
    md = m.metadatos
    print(f"vulnminer {__version__}")
    from .modelo import NOMBRES_ALGORITMO

    print(
        f"Detector: {NOMBRES_ALGORITMO.get(m.algoritmo_detector, m.algoritmo_detector)} (umbral {m.umbral}) | "
        f"Categorías: {NOMBRES_ALGORITMO.get(m.algoritmo_categorias, m.algoritmo_categorias)}"
    )
    print(f"Entrenado: {md.get('fecha')} | particiones: {md.get('particiones')}")
    d = md.get("detector_prueba", {})
    if d:
        print(
            f"Prueba (modelo base): precision={d['precision']:.3f} recall={d['recall']:.3f} "
            f"f1={d['f1']:.3f} auc={d['roc_auc']:.3f}"
        )
    if m.combinador is not None:
        print(
            f"Combinación con la evidencia estática (código de servidor): vulnerable si p >= {m.umbral_base_codigo} "
            f"o probabilidad combinada >= {m.umbral_combinado}"
        )
        f = md.get("detector_prueba_final", {})
        if f:
            print(f"Prueba (decisión final): precision={f['precision']:.3f} recall={f['recall']:.3f} f1={f['f1']:.3f}")
    print("\nCategorías:")
    for c in CATEGORIAS:
        if c in m.categorias:
            x = md.get("por_categoria", {}).get(c, {})
            print(f"  {c:11s} evaluada     F1 prueba={x.get('f1', float('nan')):.2f}  {nombre_categoria(c)}")
        else:
            print(f"  {c:11s} NO evaluada  {m.no_evaluadas.get(c, 'sin clasificador')}  {nombre_categoria(c)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="vulnminer",
        description="Clasificador de posibles vulnerabilidades en microservicios "
        "(OWASP Top 10:2025 y OWASP API Security Top 10:2023) basado en minería de datos.",
    )
    ap.add_argument("--version", action="version", version=f"vulnminer {__version__}")
    sub = ap.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("scan", help="analiza un proyecto de microservicios desde su directorio raíz")
    s.add_argument("ruta", nargs="?", default=".", help="directorio raíz del proyecto (por defecto: el actual)")
    s.add_argument("--standards", "--estandares", default="owasp2025,api2023", help="owasp2025,api2023")
    s.add_argument("--format", "--formato", default="json,html", help="json,html")
    s.add_argument("--output", "--salida", default="./reportes", help="carpeta de los reportes")
    s.add_argument(
        "--fail-on",
        choices=list(SEVERIDAD_MINIMA),
        default=POLITICA_POR_DEFECTO,
        help="severidad mínima que bloquea el merge (por defecto: cualquiera, todo hallazgo bloquea)",
    )
    s.add_argument(
        "--base",
        default=None,
        help="rama o commit base: analiza solo los archivos modificados entre la base y HEAD (git diff base...HEAD)",
    )
    s.add_argument(
        "--threshold", "--umbral", type=float, default=None, help="umbral de decisión (por defecto, el calibrado)"
    )
    s.add_argument("--include-tests", action="store_true", help="incluye carpetas y archivos de pruebas")
    s.add_argument("--max-console", type=int, default=None, help="máximo de hallazgos detallados en consola")
    s.add_argument("--summary", action="store_true", help="solo el resumen en consola")
    s.add_argument("--modelo", default=None, help=argparse.SUPPRESS)
    s.add_argument("-q", "--quiet", action="store_true")
    s.set_defaults(func=comando_scan)

    f = sub.add_parser("fragmento", help="analiza un fragmento de código suelto")
    f.add_argument("archivo", nargs="?", help="archivo con el fragmento ('-' = entrada estándar)")
    f.add_argument("--codigo", help="fragmento como texto")
    f.add_argument("--lenguaje", choices=["python", "java", "javascript", "typescript"])
    f.add_argument("--threshold", "--umbral", type=float, default=None)
    f.add_argument("--modelo", default=None, help=argparse.SUPPRESS)
    f.set_defaults(func=comando_fragmento)

    i = sub.add_parser("info", help="muestra el modelo, sus métricas y las categorías evaluadas")
    i.add_argument("--modelo", default=None, help=argparse.SUPPRESS)
    i.set_defaults(func=comando_info)

    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except KeyboardInterrupt:
        detalle = "análisis interrumpido"
    except (ErrorVulnminer, OSError) as e:
        detalle = str(e)
    except Exception as e:
        # Cualquier otro fallo también bloquea el merge, pero sin mostrar el traceback crudo.
        detalle = f"error interno ({type(e).__name__}: {e})"
    print(f"error de ejecución: {detalle}. El análisis no se completó.", file=sys.stderr)
    _escribir_reporte_de_error(args, detalle)
    return ERROR_EJECUCION


if __name__ == "__main__":
    sys.exit(main())
