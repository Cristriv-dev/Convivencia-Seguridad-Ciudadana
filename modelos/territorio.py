"""Clase base abstracta Territorio (equivale a Persona en el SGA)."""
from abc import ABC, abstractmethod


class Territorio(ABC):
    """Cualquier unidad geográfica que mide la ECSC, sin ser ciudad ni zona concreta."""

    def __init__(self, codigo: str, nombre: str):
        self.__codigo = ""
        self.__nombre = ""
        self.set_codigo(codigo)
        self.set_nombre(nombre)

    def get_codigo(self) -> str:
        """Devuelve el código del territorio."""
        return self.__codigo

    def set_codigo(self, codigo: str) -> None:
        """Asigna el código validando que no esté vacío."""
        if not str(codigo).strip():
            raise ValueError("El código del territorio no puede estar vacío")
        self.__codigo = str(codigo).strip().upper()

    def get_nombre(self) -> str:
        """Devuelve el nombre del territorio."""
        return self.__nombre

    def set_nombre(self, nombre: str) -> None:
        """Asigna el nombre validando que no esté vacío."""
        if not str(nombre).strip():
            raise ValueError("El nombre del territorio no puede estar vacío")
        self.__nombre = str(nombre).strip()

    @abstractmethod
    def get_tipo(self) -> str:
        """Tipo de territorio ('ciudad' o 'zona')."""

    @abstractmethod
    def mostrar_info(self) -> str:
        """Datos comunes de todo territorio; cada hija lo amplía (polimorfismo)."""
        return f"{self.__nombre} - código {self.__codigo}"

    def __str__(self) -> str:
        return self.mostrar_info()
