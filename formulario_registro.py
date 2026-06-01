# ===== FORMULARIO 1: REGISTRO DE ALUMNOS =====

import tkinter as tk
from tkinter import messagebox, ttk

from sistema_datos import (
    COLOR_ENTRADA,
    COLOR_TEXTO,
    FUENTE_SUBTITULO,
    FUENTE_TEXTO,
    ICONO_REGISTRO,
    analizar_cambio,
    calcular_promedio,
    cerrar_sesion_desde,
    clasificar_rendimiento,
    evaluar_aprobacion,
    fecha_actual,
    maximizar_ventana,
    puntos_faltantes,
    validar_matricula_texto,
    validar_rango,
)


class FormularioRegistro(tk.Toplevel):
    def __init__(self, master, sistema):
        super().__init__(master)
        self.sistema = sistema
        self.title("Formulario 1 - Registro de Alumnos")
        self.icono_registro = None
        maximizar_ventana(self)
        self.crear_controles()

    def crear_controles(self):
        contenedor = ttk.Frame(self, padding=14)
        contenedor.pack(fill="both", expand=True)
        contenedor.columnconfigure(0, weight=1)
        contenedor.columnconfigure(1, weight=1)
        contenedor.rowconfigure(1, weight=1)

        banner = tk.Frame(contenedor, bg="#ffffff", highlightbackground="#2b8ca3", highlightthickness=3, padx=22, pady=14)
        banner.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        banner.columnconfigure(0, weight=1)

        textos = tk.Frame(banner, bg="#ffffff")
        textos.grid(row=0, column=0, sticky="w")
        tk.Label(
            textos,
            text="Formulario 1 - Registro de Alumnos",
            bg="#ffffff",
            fg="#2b8ca3",
            font=("Arial", 30, "bold"),
        ).pack(anchor="w")
        tk.Label(
            textos,
            text="Captura datos, calificaciones, tareas y asistencias",
            bg="#ffffff",
            fg="#17324d",
            font=("Arial", 17),
        ).pack(anchor="w", pady=(4, 0))

        self.icono_registro = tk.PhotoImage(file=ICONO_REGISTRO).subsample(2, 2)
        acciones_banner = tk.Frame(banner, bg="#ffffff")
        acciones_banner.grid(row=0, column=1, sticky="e")
        tk.Label(acciones_banner, image=self.icono_registro, bg="#ffffff").pack()
        ttk.Button(acciones_banner, text="Volver al menu", command=self.destroy).pack(fill="x", pady=(8, 4))
        ttk.Button(acciones_banner, text="Cerrar sesion", command=lambda: cerrar_sesion_desde(self)).pack(fill="x")

        datos = ttk.LabelFrame(contenedor, text="Datos del alumno", padding=12)
        datos.grid(row=1, column=0, sticky="nsew", padx=(0, 8))

        evaluacion = ttk.LabelFrame(contenedor, text="Calificaciones y evaluacion", padding=12)
        evaluacion.grid(row=1, column=1, sticky="nsew", padx=(8, 0))

        for caja in (datos, evaluacion):
            caja.columnconfigure(0, weight=1)
            caja.columnconfigure(1, weight=2)

        self.var_matricula = tk.StringVar()
        self.var_nombre = tk.StringVar()
        self.var_grupo = tk.StringVar()
        self.var_materia = tk.StringVar()
        self.var_turno = tk.StringVar(value="Matutino")
        self.var_beca = tk.BooleanVar(value=False)

        validar_matricula = (self.register(self.validar_mascara_matricula), "%P")

        ttk.Label(datos, text="Matricula (6 digitos)").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(datos, textvariable=self.var_matricula, validate="key", validatecommand=validar_matricula).grid(
            row=0, column=1, sticky="ew", pady=5
        )

        ttk.Label(datos, text="Nombre").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(datos, textvariable=self.var_nombre).grid(row=1, column=1, sticky="ew", pady=5)

        ttk.Label(datos, text="Grupo").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Combobox(
            datos,
            textvariable=self.var_grupo,
            values=["1A", "1B", "2A", "2B", "3A", "3B"],
            state="readonly",
        ).grid(row=2, column=1, sticky="ew", pady=5)

        ttk.Label(datos, text="Materia").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Combobox(
            datos,
            textvariable=self.var_materia,
            values=["Programacion", "Matematicas", "Ingles", "Fisica", "Quimica"],
            state="readonly",
        ).grid(row=3, column=1, sticky="ew", pady=5)

        turno = ttk.LabelFrame(datos, text="Turno", padding=8)
        turno.grid(row=4, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Radiobutton(turno, text="Matutino", value="Matutino", variable=self.var_turno).pack(side="left", padx=8)
        ttk.Radiobutton(turno, text="Vespertino", value="Vespertino", variable=self.var_turno).pack(side="left", padx=8)

        ttk.Checkbutton(datos, text="Alumno con beca", variable=self.var_beca).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=6
        )

        ttk.Label(datos, text="Observaciones").grid(row=6, column=0, sticky="nw", pady=5)
        self.txt_observaciones = tk.Text(
            datos,
            height=10,
            wrap="word",
            font=FUENTE_TEXTO,
            bg=COLOR_ENTRADA,
            fg=COLOR_TEXTO,
            insertbackground=COLOR_TEXTO,
        )
        self.txt_observaciones.grid(row=6, column=1, sticky="nsew", pady=5)
        datos.rowconfigure(6, weight=1)

        self.var_p1 = tk.StringVar(value="0")
        self.var_p2 = tk.StringVar(value="0")
        self.var_p3 = tk.StringVar(value="0")
        self.var_tareas = tk.StringVar(value="0")
        self.var_asistencias = tk.StringVar(value="0")

        ttk.Label(evaluacion, text="Parcial 1").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Spinbox(evaluacion, from_=0, to=10, increment=0.1, textvariable=self.var_p1).grid(row=0, column=1, sticky="ew")

        ttk.Label(evaluacion, text="Parcial 2").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Spinbox(evaluacion, from_=0, to=10, increment=0.1, textvariable=self.var_p2).grid(row=1, column=1, sticky="ew")

        ttk.Label(evaluacion, text="Parcial 3").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Spinbox(evaluacion, from_=0, to=10, increment=0.1, textvariable=self.var_p3).grid(row=2, column=1, sticky="ew")

        ttk.Label(evaluacion, text="Tareas entregadas (0-20)").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Spinbox(evaluacion, from_=0, to=20, textvariable=self.var_tareas).grid(row=3, column=1, sticky="ew")

        ttk.Label(evaluacion, text="Asistencias (0-10)").grid(row=4, column=0, sticky="w", pady=5)
        ttk.Spinbox(evaluacion, from_=0, to=10, textvariable=self.var_asistencias).grid(row=4, column=1, sticky="ew")

        botones = ttk.Frame(evaluacion)
        botones.grid(row=5, column=0, columnspan=2, sticky="ew", pady=12)
        botones.columnconfigure((0, 1, 2), weight=1)
        ttk.Button(botones, text="Calcular", command=self.mostrar_calculo).grid(row=0, column=0, sticky="ew", padx=4)
        ttk.Button(botones, text="Guardar", command=self.guardar).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(botones, text="Limpiar", command=self.limpiar).grid(row=0, column=2, sticky="ew", padx=4)

        resultado = ttk.LabelFrame(evaluacion, text="Resultado", padding=8)
        resultado.grid(row=6, column=0, columnspan=2, sticky="nsew")
        resultado.columnconfigure(0, weight=1)
        evaluacion.rowconfigure(6, weight=1)

        self.lbl_resultado = ttk.Label(
            resultado,
            text="Sin calculo registrado.",
            font=FUENTE_SUBTITULO,
            justify="left",
        )
        self.lbl_resultado.grid(row=0, column=0, sticky="nw")

    def validar_mascara_matricula(self, texto):
        return texto == "" or (texto.isdigit() and len(texto) <= 6)

    def obtener_datos(self):
        matricula = self.var_matricula.get().strip()
        nombre = self.var_nombre.get().strip()
        grupo = self.var_grupo.get().strip()
        materia = self.var_materia.get().strip()
        observaciones = self.txt_observaciones.get("1.0", "end").strip()

        if not validar_matricula_texto(matricula):
            raise ValueError("La matricula debe tener exactamente 6 digitos.")
        if not nombre:
            raise ValueError("El nombre no puede quedar vacio.")
        if not grupo:
            raise ValueError("Debe seleccionar un grupo.")
        if not materia:
            raise ValueError("Debe seleccionar una materia.")

        p1 = validar_rango(self.var_p1.get(), 0, 10, "Parcial 1")
        p2 = validar_rango(self.var_p2.get(), 0, 10, "Parcial 2")
        p3 = validar_rango(self.var_p3.get(), 0, 10, "Parcial 3")
        tareas = int(validar_rango(self.var_tareas.get(), 0, 20, "Tareas"))
        asistencias = int(validar_rango(self.var_asistencias.get(), 0, 10, "Asistencias"))

        calificaciones = [p1, p2, p3]
        promedio = calcular_promedio(calificaciones, tareas, asistencias)

        return {
            "matricula": matricula,
            "nombre": nombre,
            "grupo": grupo,
            "materia": materia,
            "turno": self.var_turno.get(),
            "calificaciones": calificaciones,
            "tareas": tareas,
            "asistencias": asistencias,
            "promedio": promedio,
            "estado": evaluar_aprobacion(promedio),
            "rendimiento": clasificar_rendimiento(promedio),
            "beca": "Si" if self.var_beca.get() else "No",
            "observaciones": observaciones,
            "fecha": fecha_actual(),
        }

    def mostrar_calculo(self):
        try:
            alumno = self.obtener_datos()
            c = alumno["calificaciones"]
            texto = (
                f"Promedio final: {alumno['promedio']}\n"
                f"Estado: {alumno['estado']}\n"
                f"Rendimiento: {alumno['rendimiento']}\n"
                f"Cambio parcial 1 a 2: {analizar_cambio(c[0], c[1])}\n"
                f"Cambio parcial 2 a 3: {analizar_cambio(c[1], c[2])}\n"
                f"Puntos faltantes para aprobar: {puntos_faltantes(alumno['promedio'])}"
            )
            self.lbl_resultado.config(text=texto)
        except ValueError as error:
            messagebox.showwarning("Validacion", str(error), parent=self)
        except Exception as error:
            messagebox.showerror("Error", f"Ocurrio un error: {error}", parent=self)

    def guardar(self):
        try:
            alumno = self.obtener_datos()
            self.sistema.guardar_alumno(alumno)
            self.sistema.generar_archivos()
            self.limpiar()
            messagebox.showinfo("Registro correcto", "El alumno fue guardado correctamente.", parent=self)
        except ValueError as error:
            messagebox.showwarning("Validacion", str(error), parent=self)
        except Exception as error:
            messagebox.showerror("Error", f"No se pudo guardar: {error}", parent=self)

    def limpiar(self):
        self.var_matricula.set("")
        self.var_nombre.set("")
        self.var_grupo.set("")
        self.var_materia.set("")
        self.var_turno.set("Matutino")
        self.var_beca.set(False)
        self.var_p1.set("0")
        self.var_p2.set("0")
        self.var_p3.set("0")
        self.var_tareas.set("0")
        self.var_asistencias.set("0")
        self.txt_observaciones.delete("1.0", "end")
        self.lbl_resultado.config(text="Sin calculo registrado.")
