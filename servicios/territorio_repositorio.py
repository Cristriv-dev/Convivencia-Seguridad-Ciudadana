"""Repositorio MySQL de territorios. Solo esta clase conoce el SQL de territorios."""
from database.conexion import obtener_conexion
from modelos.ciudad import Ciudad
from modelos.zona import Zona


class TerritorioRepositorio:
    """CRUD de Ciudad y Zona sobre la tabla territorios."""

    @staticmethod
    def _a_objeto(fila):
        """Convierte una fila de la BD en Ciudad o Zona según la columna tipo."""
        codigo, nombre, tipo, departamento, ambito = fila
        if tipo == "ciudad":
            return Ciudad(codigo, nombre, departamento)
        return Zona(codigo, nombre, ambito)

    def guardar(self, territorio) -> None:
        """Inserta o actualiza un territorio."""
        es_ciudad = territorio.get_tipo() == "ciudad"
        datos = (
            territorio.get_codigo(), territorio.get_nombre(), territorio.get_tipo(),
            territorio.get_departamento() if es_ciudad else None,
            None if es_ciudad else territorio.get_ambito(),
        )
        sql = ("INSERT INTO territorios VALUES (%s, %s, %s, %s, %s) "
               "ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), "
               "departamento = VALUES(departamento), ambito = VALUES(ambito)")
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, datos)
            con.commit()

    def buscar_por_codigo(self, codigo: str):
        """Devuelve el territorio con ese código o None."""
        sql = "SELECT * FROM territorios WHERE codigo = %s"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, (codigo,))
                fila = cur.fetchone()
        return self._a_objeto(fila) if fila else None

    def listar_todos(self) -> list:
        """Devuelve todos los territorios: primero zonas y luego ciudades."""
        sql = "SELECT * FROM territorios ORDER BY tipo DESC, nombre"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql)
                return [self._a_objeto(f) for f in cur.fetchall()]

    def eliminar(self, codigo: str) -> bool:
        """Elimina un territorio (y en cascada sus mediciones)."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM territorios WHERE codigo = %s", (codigo,))
                borrados = cur.rowcount
            con.commit()
        return borrados > 0
