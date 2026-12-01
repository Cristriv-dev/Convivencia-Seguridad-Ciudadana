"""Carga los datos de la ECSC 2024 (DANE) desde un CSV, solo con Python estándar.

El CSV datos/ecsc_2024_mediciones.csv tiene los 8 cuadros usados del anexo
original datos/ECSC_2024_anexo.xlsx, copiados sin cambiar ningún valor.
"""
import csv

from modelos.ciudad import Ciudad
from modelos.delito import Delito
from modelos.encuesta import Encuesta
from modelos.institucion import Institucion
from modelos.medicion import Medicion
from modelos.zona import Zona

# código -> (nombre, ámbito)
ZONAS = {
    "NAC": ("Total nacional", "nacional"),
    "CAB": ("Cabeceras", "cabecera"),
    "RUR": ("Centro poblado y rural disperso", "rural"),
    "T28": ("Total 28 ciudades", "agregado"),
    "T13": ("Total 13 ciudades", "agregado"),
}

# código DIVIPOLA -> (nombre, departamento)
CIUDADES = {
    "08001": ("Barranquilla", "Atlántico"), "11001": ("Bogotá D.C.", "Bogotá D.C."),
    "68001": ("Bucaramanga", "Santander"), "76001": ("Cali", "Valle del Cauca"),
    "13001": ("Cartagena", "Bolívar"), "54001": ("Cúcuta", "Norte de Santander"),
    "73001": ("Ibagué", "Tolima"), "17001": ("Manizales", "Caldas"),
    "05001": ("Medellín", "Antioquia"), "23001": ("Montería", "Córdoba"),
    "52001": ("Pasto", "Nariño"), "66001": ("Pereira", "Risaralda"),
    "50001": ("Villavicencio", "Meta"),
}

INSTITUCIONES = {
    "PONAL": "Policía Nacional",
    "FGN": "Fiscalía General de la Nación",
    "GAULA": "GAULA - Policía y Ejército",
    "CCP": "Centro Cibernético Policial",
}

# código -> (cuadro, nombre, unidad, institución)
DELITOS = {
    "VIC": (5, "Victimización general", "personas", "FGN"),
    "HRE": (9, "Hurto a residencias", "hogares", "PONAL"),
    "HPE": (12, "Hurto a personas", "personas", "PONAL"),
    "HVE": (17, "Hurto a vehículos", "personas", "PONAL"),
    "HBI": (20, "Hurto a bicicletas", "personas", "PONAL"),
    "RIN": (22, "Riñas y peleas", "personas", "PONAL"),
    "EXT": (25, "Extorsión o intento de extorsión", "personas", "GAULA"),
    "DIG": (30, "Incidentes de seguridad digital", "personas", "CCP"),
}

ENCUESTA_ECSC = ("ECSC-2024", "Encuesta de Convivencia y Seguridad Ciudadana - DANE", 2023, 2024)


class CargadorDatos:
    """Convierte las filas del CSV del DANE en objetos del sistema."""

    def __init__(self, ruta_csv: str):
        self.__ruta = ruta_csv

    def get_ruta(self) -> str:
        """Ruta del archivo CSV."""
        return self.__ruta

    def cargar_catalogo(self, gestor_territorios, gestor_delitos) -> None:
        """Registra territorios, instituciones, delitos y la encuesta base."""
        for codigo, (nombre, ambito) in ZONAS.items():
            if gestor_territorios.buscar(codigo) is None:
                gestor_territorios.registrar(Zona(codigo, nombre, ambito))
        for codigo, (nombre, depto) in CIUDADES.items():
            if gestor_territorios.buscar(codigo) is None:
                gestor_territorios.registrar(Ciudad(codigo, nombre, depto))
        for codigo, nombre in INSTITUCIONES.items():
            if gestor_delitos.buscar_institucion(codigo) is None:
                gestor_delitos.registrar_institucion(Institucion(codigo, nombre))
        for codigo, (cuadro, nombre, unidad, inst) in DELITOS.items():
            if gestor_delitos.buscar_delito(codigo) is None:
                delito = Delito(codigo, nombre, unidad, cuadro)
                delito.asignar_institucion(gestor_delitos.buscar_institucion(inst))
                gestor_delitos.registrar_delito(delito)
        gestor_delitos.registrar_encuesta(Encuesta(*ENCUESTA_ECSC))

    def leer_filas(self) -> dict:
        """Agrupa las filas del CSV por (territorio, delito).

        Devuelve {(territorio, delito): [(categoria, total, porcentaje, cve), ...]}
        """
        grupos = {}
        with open(self.__ruta, encoding="utf-8", newline="") as archivo:
            for fila in csv.DictReader(archivo):
                clave = (fila["territorio"], fila["delito"])
                grupos.setdefault(clave, []).append(
                    (fila["categoria"], float(fila["total_miles"]),
                     float(fila["porcentaje"]), float(fila["cve"])))
        return grupos

    def cargar_mediciones(self, gestor_territorios, gestor_delitos) -> int:
        """Registra las mediciones que todavía no existan. Devuelve cuántas creó."""
        encuesta = gestor_delitos.buscar_encuesta(ENCUESTA_ECSC[0])
        creadas = 0
        for (cod_territorio, cod_delito), resultados in self.leer_filas().items():
            territorio = gestor_territorios.buscar(cod_territorio)
            delito = gestor_delitos.buscar_delito(cod_delito)
            if territorio is None or delito is None or gestor_delitos.buscar_medicion(
                    cod_territorio, cod_delito, encuesta.get_codigo()):
                continue
            medicion = Medicion(territorio, delito, encuesta)
            for resultado in resultados:
                medicion.agregar_resultado(*resultado)
            gestor_delitos.registrar_medicion(medicion)
            creadas += 1
        return creadas
