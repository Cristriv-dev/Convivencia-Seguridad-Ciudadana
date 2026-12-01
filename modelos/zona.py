"""Clase Zona: agregados territoriales de la ECSC (equivale a Docente)."""
from modelos.territorio import Territorio


class Zona(Territorio):
    """Zona agregada: total nacional, cabeceras, rural o grupo de ciudades."""

    AMBITOS = ("nacional", "cabecera", "rural", "agregado")

    def __init__(self, codigo: str, nombre: str, ambito: str):
        super().__init__(codigo, nombre)
        self.__ambito = ""
        self.set_ambito(ambito)

    def get_ambito(self) -> str:
        """Devuelve el ámbito de la zona."""
        return self.__ambito

    def set_ambito(self, ambito: str) -> None:
        """Asigna el ámbito validando que sea uno de los permitidos."""
        ambito = str(ambito).strip().lower()
        if ambito not in self.AMBITOS:
            raise ValueError(f"Ámbito inválido. Use uno de: {', '.join(self.AMBITOS)}")
        self.__ambito = ambito

    def get_tipo(self) -> str:
        return "zona"

    def mostrar_info(self) -> str:
        return f"[Zona] {super().mostrar_info()} | ámbito: {self.__ambito}"
