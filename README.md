# SICSC: Sistema de Indicadores de Convivencia y Seguridad Ciudadana

Proyecto Final Integrador de **Programación I**, Ingeniería de Sistemas, Universidad Libre Seccional Pereira.
Docente: Diana Carolina Romero Cárdenas · Periodo académico 1-2026

<p align="center">
  <img src="img/vscode.png" alt="SICSC ejecutándose en Visual Studio Code" width="850">
</p>

## Grupo 10: Sword

| Integrante |
|---|
| Cristian David Triviño Lopez |
| Juan Camilo Pareja Quintero |
| Johns Betancur Vargas |

---

## Descripción

El **SICSC** es un programa de consola en Python con persistencia en **MySQL**. Trabaja con la base de datos que le asignaron al grupo: **Convivencia y seguridad ciudadana**, que viene de la *Encuesta de Convivencia y Seguridad Ciudadana (ECSC) 2024* del DANE.

El DANE publica sus resultados en un Excel de 43 cuadros, hecho para leer y no para procesar. El sistema convierte esos cuadros en objetos y en tablas relacionales. Así se pueden consultar, registrar y comparar los datos de victimización por delito y por territorio.

**Con el sistema se puede:**
- Importar a MySQL 8 cuadros del anexo del DANE.
- Gestionar **territorios**: 13 ciudades y 5 zonas agregadas.
- Gestionar **delitos** y las **instituciones** que los atienden.
- Registrar y consultar **mediciones**: cuántas víctimas tuvo un delito en un territorio, con resultados Total / Hombres / Mujeres.
- Generar **reportes**: ranking de ciudades, comparación de un territorio contra el total nacional, brecha entre hombres y mujeres, y mediciones con precisión estadística baja.

> En la ECSC 2024, la victimización se refiere a hechos ocurridos en **2023**.

---

## Datos utilizados

| Código | Delito | Cuadro DANE | Unidad |
|---|---|---|---|
| `VIC` | Victimización general | 5 | personas |
| `HRE` | Hurto a residencias | 9 | hogares |
| `HPE` | Hurto a personas | 12 | personas |
| `HVE` | Hurto a vehículos | 17 | personas |
| `HBI` | Hurto a bicicletas | 20 | personas |
| `RIN` | Riñas y peleas | 22 | personas |
| `EXT` | Extorsión o intento de extorsión | 25 | personas |
| `DIG` | Incidentes de seguridad digital | 30 | personas |

**Territorios:**
- Zonas: `NAC` Total nacional, `CAB` Cabeceras, `RUR` Centro poblado y rural disperso, `T28` Total 28 ciudades, `T13` Total 13 ciudades.
- Ciudades, por código DIVIPOLA: Barranquilla `08001`, Bogotá `11001`, Bucaramanga `68001`, Cali `76001`, Cartagena `13001`, Cúcuta `54001`, Ibagué `73001`, Manizales `17001`, Medellín `05001`, Montería `23001`, Pasto `52001`, **Pereira `66001`**, Villavicencio `50001`.

**Cada resultado guarda:**
- Total de víctimas, en miles.
- Porcentaje de víctimas.
- Coeficiente de variación (`cve`). Si es mayor a 15 %, el dato tiene precisión baja.

**Notas sobre los datos:**
- Las instituciones asociadas a cada delito (Policía Nacional, Fiscalía, GAULA, Centro Cibernético Policial) **no vienen en el Excel**. Son una decisión de diseño del grupo para modelar la asociación.
- En el Cuadro 20 (bicicletas), Bucaramanga y Manizales aparecen con "-", que significa sin dato. No están en el CSV.
- El archivo `datos/ecsc_2024_mediciones.csv` tiene los valores de los 8 cuadros copiados del Excel original sin cambiar nada. Así el programa los lee con el módulo `csv` de Python y no necesita librerías externas.

---

## Diseño orientado a objetos

![Diagrama de clases](diagramas/diagrama_clases.png)

Este diagrama muestra lo esencial de cada clase: sus atributos, los métodos que explican el diseño y todas las relaciones con su cardinalidad. Los `get_`/`set_` se omiten para que se lea mejor. La versión con todos los métodos está en `diagramas/diagrama_clases_completo.png`. Los dos se pueden editar en draw.io (`.drawio`).

### Pilares de POO

| Pilar | Dónde se aplica |
|---|---|
| **Abstracción** | `Territorio` es una clase abstracta (`ABC`) con los métodos abstractos `mostrar_info()` y `get_tipo()` |
| **Encapsulamiento** | Todos los atributos son privados (`self.__nombre`). Los setters validan: `ValueError` si el nombre está vacío, si el porcentaje no está entre 0 y 100, si el total es negativo, etc. |
| **Herencia** | `Ciudad` y `Zona` heredan de `Territorio` y llaman a `super().__init__()` |
| **Polimorfismo** | `mostrar_info()` devuelve un texto distinto en `Ciudad` y en `Zona`. El menú lista los territorios sin preguntar de qué tipo son |

### Relaciones

| Relación | Clases | Cardinalidad |
|---|---|---|
| Asociación | `Institucion` — `Delito` | 1 institución → * delitos |
| Agregación | `GestorTerritorios` ◇ `Territorio`, `GestorDelitos` ◇ `Delito` | 1 gestor → * objetos |
| Composición | `Medicion` ◆ `Resultado` | 1 medición → 1..* resultados (se borran juntos, también en MySQL con `ON DELETE CASCADE`) |
| Muchos a muchos | `Territorio` ↔ `Delito`, a través de `Medicion` | * ↔ * |

### Equivalencia con el enunciado (SGA)

| SGA | SICSC |
|---|---|
| Persona (abstracta) | Territorio (abstracta) |
| Estudiante / Docente | Ciudad / Zona |
| Curso — Docente | Delito — Institucion |
| Matricula | Medicion |
| Calificacion (0.0 – 5.0) | Resultado (0 – 100 %) |
| GestorEstudiantes / GestorCursos | GestorTerritorios / GestorDelitos |
| EstudianteRepositorio, CursoRepositorio, MatriculaRepositorio | TerritorioRepositorio, DelitoRepositorio, MedicionRepositorio |
| sga_universidad.sql | convivencia_seguridad.sql |

---

## Estructura del proyecto

```
convivencia-seguridad-ciudadana/
├── modelos/
│   ├── territorio.py        # clase abstracta
│   ├── ciudad.py
│   ├── zona.py
│   ├── institucion.py
│   ├── delito.py
│   ├── encuesta.py
│   ├── medicion.py
│   └── resultado.py
├── servicios/
│   ├── gestor_territorios.py
│   ├── gestor_delitos.py
│   ├── territorio_repositorio.py
│   ├── delito_repositorio.py
│   ├── medicion_repositorio.py
│   └── cargador_datos.py    # lee los datos del DANE (CSV)
├── database/
│   ├── convivencia_seguridad.sql
│   ├── conexion.py
│   └── config_ejemplo.py
├── datos/
│   ├── ECSC_2024_anexo.xlsx      # anexo original del DANE (fuente oficial)
│   └── ecsc_2024_mediciones.csv  # los 8 cuadros usados, que es lo que lee el programa
├── pruebas/
│   └── test_sistema.py
├── diagramas/
│   ├── diagrama_clases.png / .drawio            # versión simplificada
│   └── diagrama_clases_completo.png / .drawio   # todos los métodos
├── main.py
├── requirements.txt
└── README.md
```

Las clases de dominio (`modelos/`) no conocen SQL. Esa responsabilidad está en los repositorios de `servicios/` (**patrón repositorio**).

---

## Instalación

**Requisitos:** Python 3.10 o superior. Para guardar en base de datos: MySQL Server y MySQL Workbench.

1. Clonar el repositorio:
   ```
   git clone https://github.com/USUARIO/convivencia-seguridad-ciudadana.git
   cd convivencia-seguridad-ciudadana
   ```
2. Instalar las librerías que pide el PDF (MySQL, pruebas y calidad). **Para que el programa corra no hace falta instalar nada.**
   ```
   python -m pip install -r requirements.txt
   ```
3. Abrir MySQL Workbench y ejecutar `database/convivencia_seguridad.sql`.
4. Copiar `database/config_ejemplo.py` como `database/config.py` y escribir ahí el usuario y la contraseña de MySQL. Este archivo está en `.gitignore`, así que las credenciales no se suben.
5. Ejecutar el sistema:
   ```
   python main.py
   ```
   La primera vez, el sistema ofrece importar los datos del DANE. Respondan `s`.

> **Modo sin base de datos:** si MySQL no está instalado o no conecta, el sistema igual arranca. Lee los datos del DANE desde el CSV y todos los menús y reportes funcionan, pero lo que registren no se guarda al salir. También se puede ejecutar desde IDLE (abrir `main.py` y presionar F5).

---

## Uso

```
MENÚ PRINCIPAL
1. Territorios    → listar, buscar, registrar, eliminar
2. Delitos        → listar delitos e instituciones, registrar, asignar institución, eliminar
3. Mediciones     → consultar por territorio, registrar, eliminar, importar datos del DANE
4. Reportes       → ranking, comparación vs nacional, brecha H/M, precisión baja
5. Salir
```

Ejemplo: **Reportes → 2 → `66001`** compara Pereira contra el total nacional:

```
Delito                              Territorio  Nacional    Dif.
Victimización general                     6.38%     8.38%   -2.00
Hurto a residencias                       0.60%     1.26%   -0.65
Hurto a personas                          1.62%     2.93%   -1.32
Hurto a vehículos                         2.80%     3.06%   -0.26
Hurto a bicicletas                        0.65%     4.28%   -3.63
Riñas y peleas                            0.21%     0.49%   -0.28
Extorsión o intento de extorsión          1.20%     1.23%   -0.04
Incidentes de seguridad digital           3.68%     2.49%   +1.19
```

El menú no se cae con entradas inválidas: los errores de validación y de MySQL se capturan con `try/except`.

---

## Pruebas y calidad de código

```
pytest pruebas/ -v                               # 12 pruebas
pylint modelos/ servicios/ database/ main.py     # puntuación 10.00/10
```

Las pruebas cubren:
- Validaciones con `pytest.raises`: nombre vacío, porcentaje fuera de rango y total negativo.
- Que la clase abstracta no se pueda instanciar.
- El polimorfismo de `mostrar_info()`.
- La asociación, la agregación y la composición.
- Que no se acepten duplicados.
- El orden del ranking.
- La limpieza de mediciones al eliminar un territorio.

Las pruebas no necesitan MySQL.

---

## Tecnologías

Python 3 (módulo csv) · MySQL · mysql-connector-python · pytest · Pylint · Git y GitHub · Visual Studio Code · Mermaid / draw.io

---

## Referencias

- Departamento Administrativo Nacional de Estadística [DANE]. (2024). *Encuesta de Convivencia y Seguridad Ciudadana (ECSC) 2024: anexos estadísticos*. DANE.
- Python Software Foundation. (2026). *Python Documentation: Classes*. https://docs.python.org/3/tutorial/classes.html
- pytest. (2026). *pytest Documentation*. https://docs.pytest.org/en/stable/
- Pylint. (2026). *Pylint Documentation*. https://pylint.readthedocs.io/en/stable/
