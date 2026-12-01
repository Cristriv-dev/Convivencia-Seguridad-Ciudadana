"""Servicio que administra los territorios (agregación con Territorio)."""


class GestorTerritorios:
    """Agrupa Ciudades y Zonas que existen de forma independiente al gestor.

    Si recibe un repositorio, también guarda los cambios en MySQL.
    """

    def __init__(self, repositorio=None):
        self.__territorios = []  # agregación
        self.__repositorio = repositorio

    def registrar(self, territorio, persistir: bool = True) -> None:
        """Agrega un territorio nuevo; no permite códigos repetidos."""
        if self.buscar(territorio.get_codigo()) is not None:
            raise ValueError(f"Ya existe un territorio con código {territorio.get_codigo()}")
        if persistir and self.__repositorio:
            self.__repositorio.guardar(territorio)  # primero BD: si falla, no queda a medias
        self.__territorios.append(territorio)

    def cargar_desde_bd(self) -> int:
        """Carga en memoria los territorios guardados en MySQL."""
        if not self.__repositorio:
            return 0
        for territorio in self.__repositorio.listar_todos():
            if self.buscar(territorio.get_codigo()) is None:
                self.__territorios.append(territorio)
        return len(self.__territorios)

    def buscar(self, codigo: str):
        """Busca por código; devuelve None si no existe."""
        codigo = str(codigo).strip().upper()
        for territorio in self.__territorios:
            if territorio.get_codigo() == codigo:
                return territorio
        return None

    def buscar_por_nombre(self, texto: str) -> list:
        """Busca territorios cuyo nombre contenga el texto (sin importar mayúsculas)."""
        texto = str(texto).strip().lower()
        return [t for t in self.__territorios if texto in t.get_nombre().lower()]

    def listar(self, tipo: str = None) -> list:
        """Lista todos los territorios o solo los de un tipo ('ciudad'/'zona')."""
        if tipo is None:
            return list(self.__territorios)
        return [t for t in self.__territorios if t.get_tipo() == tipo]

    def como_diccionario(self) -> dict:
        """Devuelve {codigo: territorio}, útil para reconstruir mediciones."""
        return {t.get_codigo(): t for t in self.__territorios}

    def eliminar(self, codigo: str) -> bool:
        """Elimina un territorio de la lista (y de MySQL si hay repositorio)."""
        territorio = self.buscar(codigo)
        if territorio is None:
            return False
        if self.__repositorio:
            self.__repositorio.eliminar(territorio.get_codigo())
        self.__territorios.remove(territorio)
        return True

    def cantidad(self) -> int:
        """Número de territorios registrados."""
        return len(self.__territorios)
