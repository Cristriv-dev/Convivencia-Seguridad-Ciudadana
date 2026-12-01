"""Clase Ciudad: una de las 13 ciudades de la ECSC (equivale a Estudiante)."""
from modelos.territorio import Territorio


class Ciudad(Territorio):
    """Ciudad capital medida en la encuesta, con su departamento."""

    def __init__(self, codigo: str, nombre: str, departamento: str):
        super().__init__(codigo, nombre)
        self.__departamento = ""
        self.set_departamento(departamento)

    def get_departamento(self) -> str:
        """Devuelve el departamento de la ciudad."""
        return self.__departamento

    def set_departamento(self, departamento: str) -> None:
        """Asigna el departamento validando que no esté vacío."""
        if not str(departamento).strip():
            raise ValueError("El departamento no puede estar vacío")
        self.__departamento = str(departamento).strip()

    def get_tipo(self) -> str:
        return "ciudad"

    def mostrar_info(self) -> str:
        return f"[Ciudad] {super().mostrar_info()} | departamento: {self.__departamento}"
