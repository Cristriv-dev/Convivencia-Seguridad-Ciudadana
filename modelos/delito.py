"""Clase Delito: tipo de delito medido por la ECSC (equivale a Curso)."""


class Delito:
    """Delito medido en un cuadro del anexo DANE."""

    UNIDADES = ("personas", "hogares")

    def __init__(self, codigo: str, nombre: str, unidad: str, cuadro: int):
        self.__codigo = ""
        self.__nombre = ""
        self.__unidad = ""
        self.__cuadro = 0
        self.__institucion = None  # asociación: puede o no tener institución
        self.set_codigo(codigo)
        self.set_nombre(nombre)
        self.set_unidad(unidad)
        self.set_cuadro(cuadro)

    def get_codigo(self) -> str:
        """Devuelve el código del delito."""
        return self.__codigo

    def set_codigo(self, codigo: str) -> None:
        """Asigna el código validando que no esté vacío."""
        if not str(codigo).strip():
            raise ValueError("El código del delito no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def get_nombre(self) -> str:
        """Devuelve el nombre del delito."""
        return self.__nombre

    def set_nombre(self, nombre: str) -> None:
        """Asigna el nombre validando que no esté vacío."""
        if not str(nombre).strip():
            raise ValueError("El nombre del delito no puede estar vacío")
        self.__nombre = str(nombre).strip()

    def get_unidad(self) -> str:
        """Devuelve la unidad de medida (personas u hogares)."""
        return self.__unidad

    def set_unidad(self, unidad: str) -> None:
        """Asigna la unidad validando que sea 'personas' u 'hogares'."""
        unidad = str(unidad).strip().lower()
        if unidad not in self.UNIDADES:
            raise ValueError("La unidad debe ser 'personas' u 'hogares'")
        self.__unidad = unidad

    def get_cuadro(self) -> int:
        """Devuelve el número de cuadro del anexo DANE de donde sale el dato."""
        return self.__cuadro

    def set_cuadro(self, cuadro: int) -> None:
        """Asigna el cuadro validando que esté entre 1 y 43."""
        cuadro = int(cuadro)
        if not 1 <= cuadro <= 43:
            raise ValueError("El cuadro debe estar entre 1 y 43")
        self.__cuadro = cuadro

    def get_institucion(self):
        """Devuelve la institución asociada o None."""
        return self.__institucion

    def asignar_institucion(self, institucion) -> None:
        """Asocia el delito a una institución (y la institución al delito)."""
        if self.__institucion is not None:
            self.__institucion.quitar_delito(self)
        self.__institucion = institucion
        if institucion is not None:
            institucion.agregar_delito(self)

    def mostrar_info(self) -> str:
        """Texto descriptivo del delito."""
        inst = self.__institucion.get_nombre() if self.__institucion else "Sin asignar"
        return (f"[Delito {self.__codigo}] {self.__nombre} | unidad: {self.__unidad} "
                f"| cuadro {self.__cuadro} | atiende: {inst}")
