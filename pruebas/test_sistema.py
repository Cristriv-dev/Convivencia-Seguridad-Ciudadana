"""Pruebas unitarias del SICSC. Ejecutar desde la raíz: pytest pruebas/ -v

No necesitan MySQL: los gestores se crean sin repositorio.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# pylint: disable=wrong-import-position
from modelos.ciudad import Ciudad
from modelos.delito import Delito
from modelos.encuesta import Encuesta
from modelos.institucion import Institucion
from modelos.medicion import Medicion
from modelos.resultado import Resultado
from modelos.territorio import Territorio
from modelos.zona import Zona
from servicios.gestor_delitos import GestorDelitos
from servicios.gestor_territorios import GestorTerritorios


@pytest.fixture(name="pereira")
def fixture_pereira():
    """Ciudad de prueba."""
    return Ciudad("66001", "Pereira", "Risaralda")


@pytest.fixture(name="encuesta")
def fixture_encuesta():
    """Encuesta de prueba."""
    return Encuesta("ECSC-2024", "Encuesta de Convivencia y Seguridad Ciudadana", 2023, 2024)


@pytest.fixture(name="hurto")
def fixture_hurto():
    """Delito de prueba."""
    return Delito("HPE", "Hurto a personas", "personas", 12)


# ---------- encapsulamiento y validaciones ----------
def test_ciudad_valida(pereira):
    """Los getters devuelven lo que se asignó."""
    assert pereira.get_nombre() == "Pereira"
    assert pereira.get_departamento() == "Risaralda"


def test_nombre_vacio_lanza_error():
    """El setter valida que el nombre no esté vacío."""
    with pytest.raises(ValueError):
        Ciudad("66001", "   ", "Risaralda")


def test_porcentaje_invalido():
    """Un porcentaje mayor a 100 debe lanzar ValueError."""
    with pytest.raises(ValueError):
        Resultado("Total", 22.3, 120.0, 8.3)


def test_total_negativo():
    """El total de víctimas no puede ser negativo."""
    with pytest.raises(ValueError):
        Resultado("Total", -5, 6.3, 8.3)


# ---------- abstracción, herencia y polimorfismo ----------
def test_territorio_es_abstracto():
    """No se puede instanciar la clase abstracta."""
    with pytest.raises(TypeError):
        Territorio("X", "Cualquier lugar")  # pylint: disable=abstract-class-instantiated


def test_mostrar_info_polimorfismo(pereira):
    """Ciudad y Zona responden distinto al mismo método."""
    nacional = Zona("NAC", "Total nacional", "nacional")
    assert isinstance(pereira, Territorio) and isinstance(nacional, Territorio)
    assert pereira.mostrar_info() != nacional.mostrar_info()
    assert "Ciudad" in pereira.mostrar_info() and "Zona" in nacional.mostrar_info()


# ---------- relaciones ----------
def test_asociacion_delito_institucion(hurto):
    """Una institución atiende varios delitos y el delito conoce a su institución."""
    policia = Institucion("PONAL", "Policía Nacional")
    rinas = Delito("RIN", "Riñas y peleas", "personas", 22)
    hurto.asignar_institucion(policia)
    rinas.asignar_institucion(policia)
    assert hurto.get_institucion() is policia
    assert len(policia.get_delitos()) == 2


def test_composicion_medicion_resultados(pereira, hurto, encuesta):
    """La medición crea sus propios resultados y calcula la brecha de género."""
    med = Medicion(pereira, hurto, encuesta)
    med.agregar_resultado("Total", 5.6, 1.617, 15.0)
    med.agregar_resultado("Hombres", 3.0, 1.8, 18.0)
    med.agregar_resultado("Mujeres", 2.6, 1.4, 19.0)
    assert len(med.get_resultados()) == 3
    assert med.porcentaje_total() == 1.617
    assert med.brecha_genero() == 0.4


def test_categoria_repetida_en_medicion(pereira, hurto, encuesta):
    """No se puede agregar dos veces la misma categoría."""
    med = Medicion(pereira, hurto, encuesta)
    med.agregar_resultado("Total", 5.6, 1.617, 15.0)
    with pytest.raises(ValueError):
        med.agregar_resultado("total", 1, 1, 1)


def test_agregacion_gestor_no_duplica(pereira):
    """El gestor agrega territorios pero no permite códigos repetidos."""
    gestor = GestorTerritorios()
    gestor.registrar(pereira)
    with pytest.raises(ValueError):
        gestor.registrar(Ciudad("66001", "Otra", "Risaralda"))
    assert gestor.cantidad() == 1


# ---------- reportes ----------
def test_ranking_ordena_de_mayor_a_menor(encuesta, hurto):
    """El ranking pone primero la ciudad con mayor porcentaje."""
    gestor = GestorDelitos()
    gestor.registrar_delito(hurto)
    for codigo, nombre, porcentaje in [("66001", "Pereira", 1.6), ("11001", "Bogotá", 4.9)]:
        med = Medicion(Ciudad(codigo, nombre, "X"), hurto, encuesta)
        med.agregar_resultado("Total", 10, porcentaje, 5)
        gestor.registrar_medicion(med)
    primero, _resultado = gestor.ranking("HPE")[0]
    assert primero.get_nombre() == "Bogotá"


def test_eliminar_territorio_quita_sus_mediciones(pereira, hurto, encuesta):
    """Al borrar un territorio no quedan mediciones huérfanas en memoria."""
    gestor = GestorDelitos()
    gestor.registrar_delito(hurto)
    med = Medicion(pereira, hurto, encuesta)
    med.agregar_resultado("Total", 5.6, 1.617, 15.0)
    gestor.registrar_medicion(med)
    assert gestor.quitar_mediciones_de_territorio("66001") == 1
    assert gestor.cantidad_mediciones() == 0
