"""Clase Medicion: une Territorio y Delito (equivale a Matricula)."""
from modelos.resultado import Resultado


class Medicion:
    """Cuánta gente fue víctima de un delito en un territorio, según una encuesta.

    - Territorio <-> Delito es muchos a muchos; Medicion conecta ambos extremos.
    - Composición con Resultado: los resultados nacen y mueren con la medición.
    """

    def __init__(self, territorio, delito, encuesta, id_medicion=None):
        if territorio is None or delito is None or encuesta is None:
            raise ValueError("La medición necesita territorio, delito y encuesta")
        self.__id = id_medicion
        self.__territorio = territorio
        self.__delito = delito
        self.__encuesta = encuesta
        self.__resultados = []  # composición

    def get_id(self):
        """Devuelve el id asignado por la base de datos (o None)."""
        return self.__id

    def set_id(self, id_medicion: int) -> None:
        """Asigna el id que devuelve MySQL al guardar."""
        self.__id = int(id_medicion)

    def get_territorio(self):
        """Devuelve el territorio medido."""
        return self.__territorio

    def get_delito(self):
        """Devuelve el delito medido."""
        return self.__delito

    def get_encuesta(self):
        """Devuelve la encuesta fuente."""
        return self.__encuesta

    def agregar_resultado(self, categoria, total_miles, porcentaje, cve) -> Resultado:
        """Crea un Resultado dentro de la medición (composición)."""
        if self.buscar_resultado(categoria) is not None:
            raise ValueError(f"Ya existe un resultado para la categoría '{categoria}'")
        resultado = Resultado(categoria, total_miles, porcentaje, cve)
        self.__resultados.append(resultado)
        return resultado

    def get_resultados(self) -> tuple:
        """Devuelve los resultados (copia de solo lectura)."""
        return tuple(self.__resultados)

    def buscar_resultado(self, categoria: str):
        """Busca un resultado por categoría, o None si no existe."""
        categoria = str(categoria).strip().capitalize()
        for resultado in self.__resultados:
            if resultado.get_categoria() == categoria:
                return resultado
        return None

    def porcentaje_total(self) -> float:
        """Porcentaje de la categoría Total."""
        total = self.buscar_resultado("Total")
        if total is None:
            raise ValueError("La medición no tiene resultado 'Total'")
        return total.get_porcentaje()

    def brecha_genero(self):
        """Puntos porcentuales Hombres - Mujeres, o None si no hay datos por sexo."""
        hombres = self.buscar_resultado("Hombres")
        mujeres = self.buscar_resultado("Mujeres")
        if hombres is None or mujeres is None:
            return None
        return round(hombres.get_porcentaje() - mujeres.get_porcentaje(), 3)

    def mostrar_info(self) -> str:
        """Texto descriptivo de la medición con sus resultados."""
        encabezado = (f"{self.__delito.get_nombre()} en {self.__territorio.get_nombre()} "
                      f"({self.__encuesta.get_codigo()})")
        lineas = [encabezado] + ["   " + r.mostrar_info() for r in self.__resultados]
        return "\n".join(lineas)
