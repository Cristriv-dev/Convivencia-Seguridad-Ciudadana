"""Conexión centralizada a MySQL."""
try:
    import mysql.connector
    from mysql.connector import Error as ErrorMySQL
except ImportError:  # el conector no está instalado: el sistema trabaja en modo sin base de datos
    mysql = None  # pylint: disable=invalid-name

    class ErrorMySQL(Exception):
        """Reemplazo cuando mysql-connector-python no está instalado."""

try:
    from database.config import CONFIG_BD
except ImportError:  # si no existe config.py se usa la plantilla
    from database.config_ejemplo import CONFIG_BD


def obtener_conexion():
    """Abre y devuelve una conexión a la base de datos convivencia_seguridad."""
    if mysql is None:
        raise ConnectionError("Falta instalar el conector: pip install mysql-connector-python")
    try:
        return mysql.connector.connect(**CONFIG_BD)
    except ErrorMySQL as error:
        raise ConnectionError(f"No se pudo conectar a MySQL: {error}") from error
