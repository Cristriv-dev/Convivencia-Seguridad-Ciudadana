"""SICSC - Sistema de Indicadores de Convivencia y Seguridad Ciudadana (ECSC 2024 - DANE).

Programa de consola. Ejecutar con: python main.py
"""
from pathlib import Path

from database.conexion import ErrorMySQL
from modelos.ciudad import Ciudad
from modelos.delito import Delito
from modelos.medicion import Medicion
from modelos.zona import Zona
from servicios.cargador_datos import ENCUESTA_ECSC, CargadorDatos
from servicios.delito_repositorio import DelitoRepositorio
from servicios.gestor_delitos import GestorDelitos
from servicios.gestor_territorios import GestorTerritorios
from servicios.medicion_repositorio import MedicionRepositorio
from servicios.territorio_repositorio import TerritorioRepositorio

RUTA_DATOS = Path(__file__).parent / "datos" / "ecsc_2024_mediciones.csv"
LINEA = "-" * 60


# ------------------------- utilidades de entrada -------------------------
def leer_texto(mensaje: str) -> str:
    """Pide un texto no vacío."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("  ! No puede estar vacío.")


def leer_numero(mensaje: str) -> float:
    """Pide un número decimal; acepta coma o punto."""
    while True:
        try:
            return float(input(mensaje).strip().replace(",", "."))
        except ValueError:
            print("  ! Escriba un número válido.")


def pausar() -> None:
    """Espera a que el usuario presione Enter."""
    input("\nPresione Enter para continuar...")


# ------------------------- arranque -------------------------
def crear_gestores():
    """Crea los gestores con MySQL; si no hay conexión, usa solo el archivo del DANE.

    Devuelve (gestor_territorios, gestor_delitos, hay_mysql).
    """
    repos = (TerritorioRepositorio(), DelitoRepositorio(), MedicionRepositorio())
    gestor_t, gestor_d = GestorTerritorios(repos[0]), GestorDelitos(repos[1], repos[2])
    try:
        gestor_t.cargar_desde_bd()
        gestor_d.cargar_desde_bd(gestor_t.como_diccionario())
        print(f"Conectado a MySQL: {gestor_t.cantidad()} territorios, "
              f"{gestor_d.cantidad_mediciones()} mediciones.")
        return gestor_t, gestor_d, True
    except ConnectionError as error:
        print(f"! {error}\n! MODO SIN BASE DE DATOS: los datos se leen del archivo del DANE y los "
              "cambios NO se guardan al salir.")
        return GestorTerritorios(), GestorDelitos(), False


def cargar_datos(gestor_t, gestor_d) -> None:
    """Importa los datos de la ECSC 2024 del DANE."""
    print("Cargando datos del DANE...")
    cargador = CargadorDatos(str(RUTA_DATOS))
    try:
        cargador.cargar_catalogo(gestor_t, gestor_d)
        creadas = cargador.cargar_mediciones(gestor_t, gestor_d)
    except FileNotFoundError:
        print(f"! No se encontró el archivo de datos: {RUTA_DATOS}")
        return
    print(f"Listo: {creadas} mediciones nuevas importadas.")


# ------------------------- 1. territorios -------------------------
def registrar_territorio(gestor_t) -> None:
    """Pide los datos y registra una ciudad o una zona."""
    tipo = leer_texto("Tipo (1 = ciudad, 2 = zona): ")
    if tipo not in ("1", "2"):
        raise ValueError("El tipo debe ser 1 o 2")
    codigo, nombre = leer_texto("Código: "), leer_texto("Nombre: ")
    if tipo == "1":
        territorio = Ciudad(codigo, nombre, leer_texto("Departamento: "))
    else:
        territorio = Zona(codigo, nombre, leer_texto(f"Ámbito {Zona.AMBITOS}: "))
    gestor_t.registrar(territorio)
    print("Registrado:", territorio.mostrar_info())


def eliminar_territorio(gestor_t, gestor_d) -> None:
    """Elimina un territorio y sus mediciones."""
    codigo = leer_texto("Código a eliminar: ")
    if gestor_t.eliminar(codigo):
        quitadas = gestor_d.quitar_mediciones_de_territorio(codigo)
        print(f"Eliminado junto con {quitadas} medición(es).")
    else:
        print("No existe ese código.")


def menu_territorios(gestor_t, gestor_d) -> None:
    """Submenú de territorios."""
    print(f"\n{LINEA}\nTERRITORIOS\n1. Listar\n2. Buscar por nombre\n3. Registrar\n"
          "4. Eliminar\n0. Volver")
    opcion = input("Opción: ").strip()
    if opcion == "1":
        for territorio in gestor_t.listar():
            print(" ", territorio.mostrar_info())  # polimorfismo
    elif opcion == "2":
        for territorio in gestor_t.buscar_por_nombre(leer_texto("Texto a buscar: ")):
            print(" ", territorio.mostrar_info())
    elif opcion == "3":
        registrar_territorio(gestor_t)
    elif opcion == "4":
        eliminar_territorio(gestor_t, gestor_d)


# ------------------------- 2. delitos -------------------------
def registrar_delito(gestor_d) -> None:
    """Pide los datos y registra un delito, opcionalmente con institución."""
    delito = Delito(leer_texto("Código: "), leer_texto("Nombre: "),
                    leer_texto("Unidad (personas/hogares): "),
                    int(leer_numero("Cuadro del DANE (1-43): ")))
    gestor_d.registrar_delito(delito)
    for inst in gestor_d.listar_instituciones():
        print(f"  {inst.get_codigo()}: {inst.get_nombre()}")
    codigo = input("Código de la institución que lo atiende (Enter para omitir): ").strip()
    if codigo:
        gestor_d.asignar_institucion(delito.get_codigo(), codigo)
    print("Registrado:", delito.mostrar_info())


def menu_delitos(gestor_d) -> None:
    """Submenú de delitos e instituciones."""
    print(f"\n{LINEA}\nDELITOS\n1. Listar delitos\n2. Listar instituciones\n"
          "3. Registrar delito\n4. Cambiar institución de un delito\n5. Eliminar delito\n0. Volver")
    opcion = input("Opción: ").strip()
    if opcion == "1":
        for delito in gestor_d.listar_delitos():
            print(" ", delito.mostrar_info())
    elif opcion == "2":
        for inst in gestor_d.listar_instituciones():
            print(" ", inst.mostrar_info())
    elif opcion == "3":
        registrar_delito(gestor_d)
    elif opcion == "4":
        gestor_d.asignar_institucion(leer_texto("Código del delito: "),
                                     leer_texto("Código de la institución: "))
        print("Asociación actualizada.")
    elif opcion == "5":
        borrado = gestor_d.eliminar_delito(leer_texto("Código a eliminar: "))
        print("Eliminado." if borrado else "No existe ese código.")


# ------------------------- 3. mediciones -------------------------
def registrar_medicion(gestor_t, gestor_d) -> None:
    """Registra una medición manual con sus resultados."""
    territorio = gestor_t.buscar(leer_texto("Código del territorio: "))
    delito = gestor_d.buscar_delito(leer_texto("Código del delito: "))
    if territorio is None or delito is None:
        print("Territorio o delito no encontrado.")
        return
    medicion = Medicion(territorio, delito, gestor_d.buscar_encuesta(ENCUESTA_ECSC[0]))
    for categoria in ("Total", "Hombres", "Mujeres"):
        if categoria != "Total" and input(f"¿Agregar {categoria}? (s/n): ").lower() != "s":
            continue
        medicion.agregar_resultado(categoria, leer_numero(f"{categoria} - víctimas (miles): "),
                                   leer_numero(f"{categoria} - porcentaje: "),
                                   leer_numero(f"{categoria} - cve: "))
    gestor_d.registrar_medicion(medicion)
    print("Registrada:\n" + medicion.mostrar_info())


def menu_mediciones(gestor_t, gestor_d) -> None:
    """Submenú de mediciones."""
    print(f"\n{LINEA}\nMEDICIONES\n1. Consultar por territorio\n2. Registrar medición\n"
          "3. Eliminar medición\n4. Importar datos del DANE\n0. Volver")
    opcion = input("Opción: ").strip()
    if opcion == "1":
        for med in gestor_d.mediciones_de_territorio(leer_texto("Código del territorio: ")):
            print(med.mostrar_info())
    elif opcion == "2":
        registrar_medicion(gestor_t, gestor_d)
    elif opcion == "3":
        med = gestor_d.buscar_medicion(leer_texto("Código del territorio: "),
                                       leer_texto("Código del delito: "))
        if med is None:
            print("No existe esa medición.")
        else:
            gestor_d.eliminar_medicion(med)
            print("Medición y sus resultados eliminados.")
    elif opcion == "4":
        cargar_datos(gestor_t, gestor_d)


# ------------------------- 4. reportes -------------------------
def reporte_ranking(gestor_d) -> None:
    """Ranking de ciudades por porcentaje de victimización de un delito."""
    codigo = leer_texto("Código del delito (ej. HPE): ")
    for pos, (territorio, res) in enumerate(gestor_d.ranking(codigo), start=1):
        print(f"{pos:>2}. {territorio.get_nombre():<15} {res.get_porcentaje():>6.2f} %")


def reporte_comparar(gestor_d) -> None:
    """Compara un territorio contra el total nacional."""
    codigo = leer_texto("Código del territorio (ej. 66001 = Pereira): ")
    print(f"{'Delito':<35}{'Territorio':>11}{'Nacional':>10}{'Dif.':>8}")
    for delito, propio, nacional, dif in gestor_d.comparar(codigo):
        print(f"{delito.get_nombre():<35}{propio:>10.2f}%{nacional:>9.2f}%{dif:>+8.2f}")


def reporte_brecha(gestor_d) -> None:
    """Diferencia entre hombres y mujeres víctimas en cada ciudad."""
    codigo = leer_texto("Código del delito con datos por sexo (VIC o HPE): ")
    for territorio, _res in gestor_d.ranking(codigo):
        med = gestor_d.buscar_medicion(territorio.get_codigo(), codigo)
        brecha = med.brecha_genero()
        if brecha is not None:
            print(f"  {territorio.get_nombre():<15} H - M = {brecha:+.2f} puntos")


def menu_reportes(gestor_d) -> None:
    """Submenú de reportes."""
    print(f"\n{LINEA}\nREPORTES\n1. Ranking de ciudades por delito\n"
          "2. Comparar territorio vs total nacional\n3. Brecha hombres/mujeres\n"
          "4. Mediciones con precisión baja (cve > 15)\n0. Volver")
    opcion = input("Opción: ").strip()
    if opcion == "1":
        reporte_ranking(gestor_d)
    elif opcion == "2":
        reporte_comparar(gestor_d)
    elif opcion == "3":
        reporte_brecha(gestor_d)
    elif opcion == "4":
        for med in gestor_d.poco_confiables():
            print(f"  {med.get_delito().get_nombre()} en {med.get_territorio().get_nombre()}")


# ------------------------- menú principal -------------------------
def main() -> None:
    """Bucle principal del sistema."""
    print(f"{LINEA}\n  SICSC - Sistema de Indicadores de Convivencia y Seguridad Ciudadana\n"
          f"  Fuente: DANE - ECSC 2024\n{LINEA}")
    gestor_t, gestor_d, hay_mysql = crear_gestores()
    if not hay_mysql:
        cargar_datos(gestor_t, gestor_d)
    elif gestor_d.cantidad_mediciones() == 0 and input(
            "No hay datos. ¿Importar los datos del DANE ahora? (s/n): ").lower() == "s":
        cargar_datos(gestor_t, gestor_d)
    acciones = {
        "1": lambda: menu_territorios(gestor_t, gestor_d),
        "2": lambda: menu_delitos(gestor_d),
        "3": lambda: menu_mediciones(gestor_t, gestor_d),
        "4": lambda: menu_reportes(gestor_d),
    }
    while True:
        print(f"\n{LINEA}\nMENÚ PRINCIPAL\n1. Territorios\n2. Delitos\n3. Mediciones\n"
              "4. Reportes\n5. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "5":
            print("Hasta luego.")
            break
        if opcion not in acciones:
            print("  ! Opción inválida.")
            continue
        try:
            acciones[opcion]()
        except (ValueError, ConnectionError, ErrorMySQL) as error:
            print(f"  ! Error: {error}")
        pausar()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma cerrado por el usuario.")
