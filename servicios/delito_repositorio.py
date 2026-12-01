"""Repositorio MySQL de delitos e instituciones."""
from database.conexion import obtener_conexion
from modelos.delito import Delito
from modelos.institucion import Institucion


class DelitoRepositorio:
    """CRUD de Delito e Institucion (la asociación se guarda como FK)."""

    def guardar_institucion(self, institucion: Institucion) -> None:
        """Inserta o actualiza una institución."""
        sql = ("INSERT INTO instituciones VALUES (%s, %s) "
               "ON DUPLICATE KEY UPDATE nombre = VALUES(nombre)")
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, (institucion.get_codigo(), institucion.get_nombre()))
            con.commit()

    def listar_instituciones(self) -> list:
        """Devuelve todas las instituciones."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("SELECT codigo, nombre FROM instituciones ORDER BY nombre")
                return [Institucion(*f) for f in cur.fetchall()]

    def guardar(self, delito: Delito) -> None:
        """Inserta o actualiza un delito con su institución asociada."""
        inst = delito.get_institucion()
        datos = (delito.get_codigo(), delito.get_nombre(), delito.get_unidad(),
                 delito.get_cuadro(), inst.get_codigo() if inst else None)
        sql = ("INSERT INTO delitos VALUES (%s, %s, %s, %s, %s) "
               "ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), unidad = VALUES(unidad), "
               "cuadro = VALUES(cuadro), institucion_id = VALUES(institucion_id)")
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, datos)
            con.commit()

    def listar_todos(self, instituciones: dict) -> list:
        """Devuelve los delitos y les reasigna su institución.

        instituciones: diccionario {codigo: Institucion} ya cargado.
        """
        sql = "SELECT codigo, nombre, unidad, cuadro, institucion_id FROM delitos ORDER BY cuadro"
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql)
                filas = cur.fetchall()
        delitos = []
        for codigo, nombre, unidad, cuadro, inst_id in filas:
            delito = Delito(codigo, nombre, unidad, cuadro)
            if inst_id in instituciones:
                delito.asignar_institucion(instituciones[inst_id])
            delitos.append(delito)
        return delitos

    def eliminar(self, codigo: str) -> bool:
        """Elimina un delito (y en cascada sus mediciones)."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM delitos WHERE codigo = %s", (codigo,))
                borrados = cur.rowcount
            con.commit()
        return borrados > 0
