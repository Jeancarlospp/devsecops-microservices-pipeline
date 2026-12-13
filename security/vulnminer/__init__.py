"""vulnminer: clasificador de posibles vulnerabilidades en microservicios basado en minería de datos."""

__version__ = "1.0.0"


class ErrorVulnminer(Exception):
    """Error conocido del motor: su mensaje se muestra tal cual y el análisis termina con código 2."""
