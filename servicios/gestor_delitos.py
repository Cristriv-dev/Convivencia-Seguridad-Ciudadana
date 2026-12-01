"""Servicio que administra delitos, instituciones y mediciones."""
from modelos.medicion import Medicion


class GestorDelitos:
    """Equivale a GestorCursos: maneja los delitos y las mediciones que los usan."""

    def __init__(self, repo_delitos=None, repo_mediciones=None):
        self.__instituciones = {}
        self.__delitos = {}
        self.__encuestas = {}
        self.__mediciones = []
        self.__repo_delitos = repo_delitos
        self.__repo_mediciones = repo_mediciones

    # ---------- instituciones y encuestas ----------
    def registrar_institucion(self, institucion, persistir: bool = True) -> None:
        """Agrega una institución (sin repetir código)."""
        if institucion.get_codigo() in self.__instituciones:
            raise ValueError(f"Ya existe la institución {institucion.get_codigo()}")
        if persistir and self.__repo_delitos:
            self.__repo_delitos.guardar_institucion(institucion)
        self.__instituciones[institucion.get_codigo()] = institucion

    def buscar_institucion(self, codigo: str):
        """Devuelve la institución o None."""
        return self.__instituciones.get(str(codigo).strip().upper())

    def listar_instituciones(self) -> list:
        """Lista las instituciones registradas."""
        return list(self.__instituciones.values())

    def registrar_encuesta(self, encuesta, persistir: bool = True) -> None:
        """Agrega una encuesta (si ya existe no hace nada)."""
        if encuesta.get_codigo() in self.__encuestas:
            return
        if persistir and self.__repo_mediciones:
            self.__repo_mediciones.guardar_encuesta(encuesta)
        self.__encuestas[encuesta.get_codigo()] = encuesta

    def buscar_encuesta(self, codigo: str):
        """Devuelve la encuesta o None."""
        return self.__encuestas.get(str(codigo).strip().upper())

    # ---------- delitos ----------
    def registrar_delito(self, delito, persistir: bool = True) -> None:
        """Agrega un delito (sin repetir código)."""
        if delito.get_codigo() in self.__delitos:
            raise ValueError(f"Ya existe el delito {delito.get_codigo()}")
        if persistir and self.__repo_delitos:
            self.__repo_delitos.guardar(delito)
        self.__delitos[delito.get_codigo()] = delito

    def asignar_institucion(self, codigo_delito: str, codigo_institucion: str) -> None:
        """Asocia un delito a una institución y guarda el cambio."""
        delito = self.buscar_delito(codigo_delito)
        institucion = self.buscar_institucion(codigo_institucion)
        if delito is None or institucion is None:
            raise ValueError("Delito o institución no encontrados")
        delito.asignar_institucion(institucion)
        if self.__repo_delitos:
            self.__repo_delitos.guardar(delito)

    def buscar_delito(self, codigo: str):
        """Devuelve el delito o None."""
        return self.__delitos.get(str(codigo).strip().upper())

    def listar_delitos(self) -> list:
        """Lista los delitos ordenados por cuadro del DANE."""
        return sorted(self.__delitos.values(), key=lambda d: d.get_cuadro())

    def eliminar_delito(self, codigo: str) -> bool:
        """Elimina un delito, sus mediciones y su asociación con la institución."""
        delito = self.buscar_delito(codigo)
        if delito is None:
            return False
        if self.__repo_delitos:
            self.__repo_delitos.eliminar(delito.get_codigo())
        delito.asignar_institucion(None)
        self.__mediciones = [m for m in self.__mediciones if m.get_delito() is not delito]
        del self.__delitos[delito.get_codigo()]
        return True

    # ---------- mediciones ----------
    def registrar_medicion(self, medicion: Medicion, persistir: bool = True) -> None:
        """Agrega una medición; no permite repetir territorio + delito + encuesta."""
        if self.buscar_medicion(medicion.get_territorio().get_codigo(),
                                medicion.get_delito().get_codigo(),
                                medicion.get_encuesta().get_codigo()) is not None:
            raise ValueError("Ya existe una medición para ese territorio, delito y encuesta")
        if not medicion.get_resultados():
            raise ValueError("La medición debe tener al menos un resultado")
        if persistir and self.__repo_mediciones:
            self.__repo_mediciones.guardar(medicion)
        self.__mediciones.append(medicion)

    def buscar_medicion(self, cod_territorio, cod_delito, cod_encuesta="ECSC-2024"):
        """Busca una medición por territorio, delito y encuesta."""
        for med in self.__mediciones:
            if (med.get_territorio().get_codigo() == str(cod_territorio).upper()
                    and med.get_delito().get_codigo() == str(cod_delito).upper()
                    and med.get_encuesta().get_codigo() == str(cod_encuesta).upper()):
                return med
        return None

    def mediciones_de_territorio(self, cod_territorio: str) -> list:
        """Todas las mediciones de un territorio."""
        cod = str(cod_territorio).strip().upper()
        return [m for m in self.__mediciones if m.get_territorio().get_codigo() == cod]

    def eliminar_medicion(self, medicion: Medicion) -> None:
        """Elimina la medición; sus resultados desaparecen con ella (composición)."""
        if self.__repo_mediciones and medicion.get_id() is not None:
            self.__repo_mediciones.eliminar(medicion.get_id())
        self.__mediciones.remove(medicion)

    def quitar_mediciones_de_territorio(self, cod_territorio: str) -> int:
        """Quita de memoria las mediciones de un territorio eliminado.

        En MySQL ya se borran solas por ON DELETE CASCADE.
        """
        antes = len(self.__mediciones)
        cod = str(cod_territorio).strip().upper()
        self.__mediciones = [m for m in self.__mediciones
                             if m.get_territorio().get_codigo() != cod]
        return antes - len(self.__mediciones)

    def cantidad_mediciones(self) -> int:
        """Número de mediciones registradas."""
        return len(self.__mediciones)

    # ---------- reportes ----------
    def ranking(self, cod_delito: str, categoria: str = "Total", solo_ciudades=True) -> list:
        """Lista de (territorio, resultado) ordenada de mayor a menor porcentaje."""
        filas = []
        for med in self.__mediciones:
            if med.get_delito().get_codigo() != str(cod_delito).upper():
                continue
            if solo_ciudades and med.get_territorio().get_tipo() != "ciudad":
                continue
            resultado = med.buscar_resultado(categoria)
            if resultado is not None:
                filas.append((med.get_territorio(), resultado))
        return sorted(filas, key=lambda fila: fila[1].get_porcentaje(), reverse=True)

    def comparar(self, cod_territorio: str, cod_referencia: str = "NAC") -> list:
        """Compara un territorio contra otro (por defecto el total nacional).

        Devuelve una lista de (delito, % territorio, % referencia, diferencia).
        """
        comparacion = []
        for med in self.mediciones_de_territorio(cod_territorio):
            ref = self.buscar_medicion(cod_referencia, med.get_delito().get_codigo(),
                                       med.get_encuesta().get_codigo())
            if ref is None:
                continue
            propio, base = med.porcentaje_total(), ref.porcentaje_total()
            comparacion.append((med.get_delito(), propio, base, round(propio - base, 3)))
        return comparacion

    def poco_confiables(self) -> list:
        """Mediciones cuyo resultado Total tiene cve mayor al aceptable."""
        return [m for m in self.__mediciones
                if m.buscar_resultado("Total") and not m.buscar_resultado("Total").es_confiable()]

    # ---------- carga desde MySQL ----------
    def cargar_desde_bd(self, territorios: dict) -> None:
        """Reconstruye instituciones, delitos, encuestas y mediciones desde MySQL."""
        if not (self.__repo_delitos and self.__repo_mediciones):
            return
        for inst in self.__repo_delitos.listar_instituciones():
            self.__instituciones.setdefault(inst.get_codigo(), inst)
        for delito in self.__repo_delitos.listar_todos(self.__instituciones):
            self.__delitos.setdefault(delito.get_codigo(), delito)
        for enc in self.__repo_mediciones.listar_encuestas():
            self.__encuestas.setdefault(enc.get_codigo(), enc)
        self.__mediciones = self.__repo_mediciones.listar_todas(
            territorios, self.__delitos, self.__encuestas)
