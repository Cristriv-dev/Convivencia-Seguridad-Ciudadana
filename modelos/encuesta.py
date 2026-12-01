"""Clase Encuesta: la fuente de los datos (ECSC del DANE)."""


class Encuesta:
    """Encuesta de Convivencia y Seguridad Ciudadana de un año."""

    def __init__(self, codigo: str, nombre: str, anio_referencia: int, anio_publicacion: int):
        self.__codigo = ""
        self.__nombre = ""
        self.__anio_referencia = 0
        self.__anio_publicacion = 0
        self.set_codigo(codigo)
        self.set_nombre(nombre)
        self.set_anios(anio_referencia, anio_publicacion)

    def get_codigo(self) -> str:
        """Devuelve el código de la encuesta."""
        return self.__codigo

    def set_codigo(self, codigo: str) -> None:
        """Asigna el código validando que no esté vacío."""
        if not str(codigo).strip():
            raise ValueError("El código de la encuesta no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def get_nombre(self) -> str:
        """Devuelve el nombre de la encuesta."""
        return self.__nombre

    def set_nombre(self, nombre: str) -> None:
        """Asigna el nombre validando que no esté vacío."""
        if not str(nombre).strip():
            raise ValueError("El nombre de la encuesta no puede estar vacío")
        self.__nombre = str(nombre).strip()

    def get_anio_referencia(self) -> int:
        """Año en que ocurrieron los hechos medidos (victimización)."""
        return self.__anio_referencia

    def get_anio_publicacion(self) -> int:
        """Año en que se aplicó/publicó la encuesta."""
        return self.__anio_publicacion

    def set_anios(self, anio_referencia: int, anio_publicacion: int) -> None:
        """Valida que el año de referencia no sea posterior al de publicación."""
        anio_referencia, anio_publicacion = int(anio_referencia), int(anio_publicacion)
        if anio_referencia > anio_publicacion:
            raise ValueError("El año de referencia no puede ser mayor al de publicación")
        self.__anio_referencia = anio_referencia
        self.__anio_publicacion = anio_publicacion

    def mostrar_info(self) -> str:
        """Texto descriptivo de la encuesta."""
        return (f"[Encuesta] {self.__nombre} {self.__anio_publicacion} "
                f"(hechos de {self.__anio_referencia})")
