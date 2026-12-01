"""Repositorio MySQL de encuestas, mediciones y sus resultados."""
from database.conexion import obtener_conexion
from modelos.encuesta import Encuesta
from modelos.medicion import Medicion


class MedicionRepositorio:
    """Guarda cada Medicion junto con sus Resultados (composición) en una transacción."""

    def guardar_encuesta(self, encuesta: Encuesta) -> None:
        """Inserta la encuesta si no existe."""
        sql = "INSERT IGNORE INTO encuestas VALUES (%s, %s, %s, %s)"
        datos = (encuesta.get_codigo(), encuesta.get_nombre(),
                 encuesta.get_anio_referencia(), encuesta.get_anio_publicacion())
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql, datos)
            con.commit()

    def listar_encuestas(self) -> list:
        """Devuelve todas las encuestas."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("SELECT * FROM encuestas")
                return [Encuesta(*f) for f in cur.fetchall()]

    def guardar(self, medicion: Medicion) -> None:
        """Inserta la medición y todos sus resultados; asigna el id generado."""
        sql_med = ("INSERT INTO mediciones (territorio_codigo, delito_codigo, encuesta_codigo) "
                   "VALUES (%s, %s, %s)")
        sql_res = ("INSERT INTO resultados (medicion_id, categoria, total_miles, porcentaje, cve) "
                   "VALUES (%s, %s, %s, %s, %s)")
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql_med, (medicion.get_territorio().get_codigo(),
                                      medicion.get_delito().get_codigo(),
                                      medicion.get_encuesta().get_codigo()))
                medicion.set_id(cur.lastrowid)
                filas = [(medicion.get_id(), r.get_categoria(), r.get_total_miles(),
                          r.get_porcentaje(), r.get_cve()) for r in medicion.get_resultados()]
                cur.executemany(sql_res, filas)
            con.commit()

    def listar_todas(self, territorios: dict, delitos: dict, encuestas: dict) -> list:
        """Reconstruye las mediciones con sus resultados a partir de la BD."""
        sql = ("SELECT m.id, m.territorio_codigo, m.delito_codigo, m.encuesta_codigo, "
               "r.categoria, r.total_miles, r.porcentaje, r.cve "
               "FROM mediciones m JOIN resultados r ON r.medicion_id = m.id ORDER BY m.id, r.id")
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute(sql)
                filas = cur.fetchall()
        mediciones = {}
        for fila in filas:
            id_med = fila[0]
            if id_med not in mediciones:
                mediciones[id_med] = Medicion(territorios[fila[1]], delitos[fila[2]],
                                              encuestas[fila[3]], id_med)
            mediciones[id_med].agregar_resultado(*fila[4:])  # categoria, total, %, cve
        return list(mediciones.values())

    def eliminar(self, id_medicion: int) -> bool:
        """Elimina una medición; MySQL borra sus resultados por ON DELETE CASCADE."""
        with obtener_conexion() as con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM mediciones WHERE id = %s", (id_medicion,))
                borrados = cur.rowcount
            con.commit()
        return borrados > 0
