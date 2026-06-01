# ===== DATOS Y FUNCIONES DEL SISTEMA =====

import csv
import os
import sqlite3
import statistics
from datetime import datetime
from tkinter import ttk


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_ALUMNOS = os.path.join(BASE_DIR, "alumnos_calificaciones.csv")
CSV_RESUMEN = os.path.join(BASE_DIR, "resumen_grupo.csv")

DB_ALUMNOS = os.path.join(BASE_DIR, "alumnos.db")
DB_HISTORIAL = os.path.join(BASE_DIR, "historial.db")
DB_ESTADISTICAS = os.path.join(BASE_DIR, "estadisticas.db")

ICONO_MENU = os.path.join(BASE_DIR, "icono_menu.png")
ICONO_REGISTRO = os.path.join(BASE_DIR, "icono_registro.png")
ICONO_CONSULTA = os.path.join(BASE_DIR, "icono_consulta.png")
ICONO_REPORTES = os.path.join(BASE_DIR, "icono_reportes.png")

COLOR_FONDO = "#eaf6f8"
COLOR_PANEL = "#ffffff"
COLOR_TEXTO = "#17324d"
COLOR_ACENTO = "#2b8ca3"
COLOR_BOTON = "#d7eef4"
COLOR_BOTON_ACTIVO = "#bfe3ec"
COLOR_ENTRADA = "#f9fdff"

FUENTE_NORMAL = ("Arial", 15)
FUENTE_TITULO = ("Arial", 30, "bold")
FUENTE_SUBTITULO = ("Arial", 17)
FUENTE_GRUPO = ("Arial", 17, "bold")
FUENTE_BOTON = ("Arial", 16, "bold")
FUENTE_TEXTO = ("Consolas", 14)


def fecha_actual():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def validar_rango(valor, minimo, maximo, nombre):
    try:
        numero = float(valor)
    except ValueError:
        raise ValueError(f"{nombre} debe ser un numero.")

    if numero < minimo or numero > maximo:
        raise ValueError(f"{nombre} debe estar entre {minimo} y {maximo}.")

    return numero


def validar_matricula_texto(texto):
    return texto.isdigit() and len(texto) == 6


def calcular_promedio(calificaciones, tareas, asistencias):
    promedio_parciales = sum(calificaciones) / len(calificaciones)
    tareas_norm = (tareas / 20) * 10
    asistencias_norm = (asistencias / 10) * 10
    promedio_final = (promedio_parciales * 0.70) + (tareas_norm * 0.20) + (asistencias_norm * 0.10)
    return round(promedio_final, 2)


def evaluar_aprobacion(promedio):
    if promedio >= 6:
        return "APROBADO"
    return "REPROBADO"


def clasificar_rendimiento(promedio):
    if promedio >= 9:
        return "Excelente"
    if promedio >= 7:
        return "Bueno"
    if promedio >= 6:
        return "Suficiente"
    return "Insuficiente"


def analizar_cambio(a, b):
    if b > a:
        return "Subio"
    if b < a:
        return "Bajo"
    return "Sin cambio"


def puntos_faltantes(promedio):
    if promedio < 6:
        return round(6 - promedio, 2)
    return 0


class SistemaDatos:
    def __init__(self):
        self.crear_bases_datos()

    def crear_bases_datos(self):
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS alumnos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricula TEXT UNIQUE,
                    nombre TEXT,
                    grupo TEXT,
                    materia TEXT,
                    turno TEXT,
                    parcial1 REAL,
                    parcial2 REAL,
                    parcial3 REAL,
                    tareas INTEGER,
                    asistencias INTEGER,
                    promedio REAL,
                    estado TEXT,
                    rendimiento TEXT,
                    beca TEXT,
                    observaciones TEXT,
                    fecha TEXT
                )
                """
            )

        with sqlite3.connect(DB_HISTORIAL) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS historial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    matricula TEXT,
                    nombre TEXT,
                    accion TEXT,
                    promedio REAL,
                    fecha TEXT
                )
                """
            )

        with sqlite3.connect(DB_ESTADISTICAS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS estadisticas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT,
                    total_alumnos INTEGER,
                    aprobados INTEGER,
                    reprobados INTEGER,
                    promedio_general REAL,
                    promedio_mayor REAL,
                    promedio_menor REAL
                )
                """
            )

    def cargar_alumnos(self):
        alumnos = []
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                SELECT matricula, nombre, grupo, materia, turno, parcial1, parcial2, parcial3,
                       tareas, asistencias, promedio, estado, rendimiento, beca, observaciones, fecha
                FROM alumnos
                ORDER BY nombre
                """
            )
            for fila in cursor.fetchall():
                alumnos.append({
                    "matricula": fila[0],
                    "nombre": fila[1],
                    "grupo": fila[2],
                    "materia": fila[3],
                    "turno": fila[4],
                    "calificaciones": [fila[5], fila[6], fila[7]],
                    "tareas": fila[8],
                    "asistencias": fila[9],
                    "promedio": fila[10],
                    "estado": fila[11],
                    "rendimiento": fila[12],
                    "beca": fila[13],
                    "observaciones": fila[14],
                    "fecha": fila[15],
                })
        return alumnos

    def guardar_alumno(self, alumno):
        with sqlite3.connect(DB_ALUMNOS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT OR REPLACE INTO alumnos (
                    matricula, nombre, grupo, materia, turno, parcial1, parcial2, parcial3,
                    tareas, asistencias, promedio, estado, rendimiento, beca, observaciones, fecha
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    alumno["matricula"],
                    alumno["nombre"],
                    alumno["grupo"],
                    alumno["materia"],
                    alumno["turno"],
                    alumno["calificaciones"][0],
                    alumno["calificaciones"][1],
                    alumno["calificaciones"][2],
                    alumno["tareas"],
                    alumno["asistencias"],
                    alumno["promedio"],
                    alumno["estado"],
                    alumno["rendimiento"],
                    alumno["beca"],
                    alumno["observaciones"],
                    alumno["fecha"],
                ),
            )

        self.guardar_historial(alumno, "Registro o actualizacion de alumno")
        self.guardar_estadisticas()

    def guardar_historial(self, alumno, accion):
        with sqlite3.connect(DB_HISTORIAL) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT INTO historial (matricula, nombre, accion, promedio, fecha)
                VALUES (?, ?, ?, ?, ?)
                """,
                (alumno["matricula"], alumno["nombre"], accion, alumno["promedio"], fecha_actual()),
            )

    def obtener_resumen(self):
        alumnos = self.cargar_alumnos()
        if not alumnos:
            return {
                "total": 0,
                "aprobados": 0,
                "reprobados": 0,
                "promedio_general": 0,
                "promedio_mayor": 0,
                "promedio_menor": 0,
            }

        promedios = [alumno["promedio"] for alumno in alumnos]
        aprobados = sum(1 for alumno in alumnos if alumno["estado"] == "APROBADO")
        reprobados = len(alumnos) - aprobados

        return {
            "total": len(alumnos),
            "aprobados": aprobados,
            "reprobados": reprobados,
            "promedio_general": round(statistics.mean(promedios), 2),
            "promedio_mayor": max(promedios),
            "promedio_menor": min(promedios),
        }

    def guardar_estadisticas(self):
        resumen = self.obtener_resumen()
        with sqlite3.connect(DB_ESTADISTICAS) as conexion:
            cursor = conexion.cursor()
            cursor.execute(
                """
                INSERT INTO estadisticas (
                    fecha, total_alumnos, aprobados, reprobados,
                    promedio_general, promedio_mayor, promedio_menor
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fecha_actual(),
                    resumen["total"],
                    resumen["aprobados"],
                    resumen["reprobados"],
                    resumen["promedio_general"],
                    resumen["promedio_mayor"],
                    resumen["promedio_menor"],
                ),
            )

    def generar_csv_alumnos(self):
        alumnos = self.cargar_alumnos()
        with open(CSV_ALUMNOS, "w", newline="", encoding="utf-8") as archivo:
            campos = [
                "matricula", "nombre", "grupo", "materia", "turno",
                "parcial1", "parcial2", "parcial3", "tareas", "asistencias",
                "promedio", "estado", "rendimiento", "beca", "observaciones", "fecha"
            ]
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()

            for alumno in alumnos:
                escritor.writerow({
                    "matricula": alumno["matricula"],
                    "nombre": alumno["nombre"],
                    "grupo": alumno["grupo"],
                    "materia": alumno["materia"],
                    "turno": alumno["turno"],
                    "parcial1": alumno["calificaciones"][0],
                    "parcial2": alumno["calificaciones"][1],
                    "parcial3": alumno["calificaciones"][2],
                    "tareas": alumno["tareas"],
                    "asistencias": alumno["asistencias"],
                    "promedio": alumno["promedio"],
                    "estado": alumno["estado"],
                    "rendimiento": alumno["rendimiento"],
                    "beca": alumno["beca"],
                    "observaciones": alumno["observaciones"],
                    "fecha": alumno["fecha"],
                })

    def generar_csv_resumen(self):
        resumen = self.obtener_resumen()
        with open(CSV_RESUMEN, "w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["dato", "valor"])
            escritor.writerow(["total_alumnos", resumen["total"]])
            escritor.writerow(["aprobados", resumen["aprobados"]])
            escritor.writerow(["reprobados", resumen["reprobados"]])
            escritor.writerow(["promedio_general", resumen["promedio_general"]])
            escritor.writerow(["promedio_mayor", resumen["promedio_mayor"]])
            escritor.writerow(["promedio_menor", resumen["promedio_menor"]])
            escritor.writerow(["fecha_reporte", fecha_actual()])

    def generar_archivos(self):
        self.generar_csv_alumnos()
        self.generar_csv_resumen()
        self.guardar_estadisticas()

    def cargar_datos_ejemplo(self):
        ejemplos = [
            {
                "matricula": "100001",
                "nombre": "Ana Lopez",
                "grupo": "1A",
                "materia": "Programacion",
                "turno": "Matutino",
                "calificaciones": [9.2, 8.8, 9.5],
                "tareas": 19,
                "asistencias": 10,
                "beca": "Si",
                "observaciones": "Buen desempeno general.",
            },
            {
                "matricula": "100002",
                "nombre": "Carlos Perez",
                "grupo": "1A",
                "materia": "Programacion",
                "turno": "Matutino",
                "calificaciones": [5.5, 6.0, 6.4],
                "tareas": 14,
                "asistencias": 8,
                "beca": "No",
                "observaciones": "Debe reforzar ejercicios practicos.",
            },
            {
                "matricula": "100003",
                "nombre": "Mariana Ruiz",
                "grupo": "2B",
                "materia": "Matematicas",
                "turno": "Vespertino",
                "calificaciones": [7.8, 8.1, 8.5],
                "tareas": 17,
                "asistencias": 9,
                "beca": "No",
                "observaciones": "Participacion constante.",
            },
        ]

        for alumno in ejemplos:
            promedio = calcular_promedio(alumno["calificaciones"], alumno["tareas"], alumno["asistencias"])
            alumno["promedio"] = promedio
            alumno["estado"] = evaluar_aprobacion(promedio)
            alumno["rendimiento"] = clasificar_rendimiento(promedio)
            alumno["fecha"] = fecha_actual()
            self.guardar_alumno(alumno)

        self.generar_archivos()


def maximizar_ventana(ventana):
    ventana.minsize(1000, 680)
    configurar_estilos(ventana)
    try:
        ventana.state("zoomed")
    except Exception:
        ventana.attributes("-fullscreen", True)


def configurar_estilos(ventana):
    ventana.configure(bg=COLOR_FONDO)
    ventana.option_add("*Font", FUENTE_NORMAL)
    ventana.option_add("*Menu.Font", FUENTE_NORMAL)

    estilo = ttk.Style(ventana)
    try:
        estilo.theme_use("clam")
    except Exception:
        pass

    estilo.configure("TFrame", background=COLOR_FONDO)
    estilo.configure("TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("Titulo.TLabel", background=COLOR_FONDO, foreground=COLOR_ACENTO, font=FUENTE_TITULO)
    estilo.configure("Subtitulo.TLabel", background=COLOR_FONDO, foreground=COLOR_TEXTO, font=FUENTE_SUBTITULO)

    estilo.configure(
        "TLabelframe",
        background=COLOR_PANEL,
        bordercolor=COLOR_ACENTO,
        borderwidth=2,
        relief="solid",
    )
    estilo.configure(
        "TLabelframe.Label",
        background=COLOR_PANEL,
        foreground=COLOR_ACENTO,
        font=FUENTE_GRUPO,
    )

    estilo.configure(
        "TButton",
        background=COLOR_BOTON,
        foreground=COLOR_TEXTO,
        font=FUENTE_BOTON,
        padding=(16, 12),
        borderwidth=1,
    )
    estilo.map(
        "TButton",
        background=[("active", COLOR_BOTON_ACTIVO), ("pressed", "#a9d6e1")],
        foreground=[("active", COLOR_TEXTO)],
    )

    estilo.configure("TEntry", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TCombobox", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TSpinbox", fieldbackground=COLOR_ENTRADA, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TRadiobutton", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)
    estilo.configure("TCheckbutton", background=COLOR_PANEL, foreground=COLOR_TEXTO, font=FUENTE_NORMAL)


def cerrar_sesion_desde(ventana):
    raiz = ventana.winfo_toplevel()
    while getattr(raiz, "master", None) is not None:
        raiz = raiz.master

    raiz.destroy()

    from login import LoginPyGrade

    app = LoginPyGrade()
    app.mainloop()
