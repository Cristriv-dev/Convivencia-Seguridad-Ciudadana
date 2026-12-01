"""Clase Institucion: entidad que atiende un delito (asociación con Delito)."""


class Institucion:
    """Institución de referencia para denunciar o atender delitos.

    Asociación 1 -> *: una institución atiende muchos delitos, y si la
    institución desaparece los delitos siguen existiendo.
    """

    def __init__(self, codigo: str, nombre: str):
        self.__codigo = ""
        self.__nombre = ""
        self.__delitos = []
        self.set_codigo(codigo)
        self.set_nombre(nombre)

    def get_codigo(self) -> str:
        """Devuelve el código de la institución."""
        return self.__codigo

    def set_codigo(self, codigo: str) -> None:
        """Asigna el código validando que no esté vacío."""
        if not str(codigo).strip():
            raise ValueError("El código de la institución no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def get_nombre(self) -> str:
        """Devuelve el nombre de la institución."""
        return self.__nombre

    def set_nombre(self, nombre: str) -> None:
        """Asigna el nombre validando que no esté vacío."""
        if not str(nombre).strip():
            raise ValueError("El nombre de la institución no puede estar vacío")
        self.__nombre = str(nombre).strip()

    def agregar_delito(self, delito) -> None:
        """Registra un delito atendido por la institución (sin duplicar)."""
        if delito not in self.__delitos:
            self.__delitos.append(delito)

    def quitar_delito(self, delito) -> None:
        """Quita un delito de la lista de la institución."""
        if delito in self.__delitos:
            self.__delitos.remove(delito)

    def get_delitos(self) -> tuple:
        """Devuelve los delitos atendidos (copia de solo lectura)."""
        return tuple(self.__delitos)

    def mostrar_info(self) -> str:
        """Texto descriptivo de la institución."""
        return f"[Institución] {self.__nombre} - atiende {len(self.__delitos)} delito(s)"
