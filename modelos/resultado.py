"""Clase Resultado: valor de una categoría dentro de una Medición (equivale a Calificacion)."""


class Resultado:
    """Dato de una categoría (Total, Hombres, Mujeres) con su precisión estadística.

    - total_miles: víctimas en miles de personas u hogares.
    - porcentaje: proporción de víctimas, entre 0 y 100.
    - cve: coeficiente de variación estimado (precisión del dato).
    """

    CVE_ACEPTABLE = 15.0  # criterio DANE: por encima de 15 % la precisión es baja

    def __init__(self, categoria: str, total_miles: float, porcentaje: float, cve: float):
        self.__categoria = ""
        self.__total_miles = 0.0
        self.__porcentaje = 0.0
        self.__cve = 0.0
        self.set_categoria(categoria)
        self.set_total_miles(total_miles)
        self.set_porcentaje(porcentaje)
        self.set_cve(cve)

    def get_categoria(self) -> str:
        """Devuelve la categoría (Total, Hombres, Mujeres)."""
        return self.__categoria

    def set_categoria(self, categoria: str) -> None:
        """Asigna la categoría validando que no esté vacía."""
        if not str(categoria).strip():
            raise ValueError("La categoría no puede estar vacía")
        self.__categoria = str(categoria).strip().capitalize()

    def get_total_miles(self) -> float:
        """Devuelve el total de víctimas en miles."""
        return self.__total_miles

    def set_total_miles(self, total_miles: float) -> None:
        """Asigna el total validando que no sea negativo."""
        total_miles = float(total_miles)
        if total_miles < 0:
            raise ValueError("El total no puede ser negativo")
        self.__total_miles = total_miles

    def get_porcentaje(self) -> float:
        """Devuelve el porcentaje de victimización."""
        return self.__porcentaje

    def set_porcentaje(self, porcentaje: float) -> None:
        """Asigna el porcentaje validando que esté entre 0 y 100."""
        porcentaje = float(porcentaje)
        if not 0.0 <= porcentaje <= 100.0:
            raise ValueError("El porcentaje debe estar entre 0 y 100")
        self.__porcentaje = porcentaje

    def get_cve(self) -> float:
        """Devuelve el coeficiente de variación."""
        return self.__cve

    def set_cve(self, cve: float) -> None:
        """Asigna el cve validando que no sea negativo."""
        cve = float(cve)
        if cve < 0:
            raise ValueError("El coeficiente de variación no puede ser negativo")
        self.__cve = cve

    def es_confiable(self) -> bool:
        """True si el cve está dentro del rango aceptable del DANE."""
        return self.__cve <= self.CVE_ACEPTABLE

    def mostrar_info(self) -> str:
        """Texto descriptivo del resultado."""
        alerta = "" if self.es_confiable() else "  (precisión baja)"
        return (f"{self.__categoria:<8} {self.__total_miles:>10.3f} mil  "
                f"{self.__porcentaje:>6.2f} %  cve {self.__cve:.1f}{alerta}")
