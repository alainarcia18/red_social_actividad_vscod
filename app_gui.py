"""Interfaz gráfica interactiva (tkinter) para el módulo de análisis de actividad.

Consume directamente AnalizadorActividad desde analizador_actividad.py
sin modificar las estructuras de datos requeridas (list, LinkedList, Stack,
Queue y set).
"""

from __future__ import annotations

from datetime import datetime, timedelta
import os
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List

from analizador_actividad import (
    TIPOS_CON_CONTENIDO,
    Accion,
    AnalizadorActividad,
)


TIPOS_ORDENADOS: List[str] = ["publicar", "comentar", "reaccionar", "compartir"]


def leer_umbral_inicial() -> int:
    valor = os.getenv("UMBRAL_SOSPECHOSO", "3")
    try:
        umbral = int(valor)
        return umbral if umbral >= 1 else 3
    except ValueError:
        return 3


class AplicacionAnalizador(tk.Tk):
    """Ventana principal de escritorio para gestionar y visualizar la actividad."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Análisis de Actividad — Red Social")
        self.geometry("1040x680")
        self.minsize(900, 580)
        self.configure(bg="#F4F6F9")

        self.umbral_var = tk.StringVar(value=str(leer_umbral_inicial()))
        self.analizador = AnalizadorActividad(
            umbral_sospechoso=int(self.umbral_var.get())
        )

        # Variables de formulario
        self.usuario_var = tk.StringVar()
        self.tipo_var = tk.StringVar(value="publicar")
        self.contenido_var = tk.StringVar()
        self.ultimas_n_var = tk.StringVar(value="10")
        self.historial_usuario_var = tk.StringVar()

        # Variables de KPIs
        self.kpi_total_var = tk.StringVar(value="0")
        self.kpi_unicos_var = tk.StringVar(value="0")
        self.kpi_cola_var = tk.StringVar(value="0")
        self.kpi_sospechosos_var = tk.StringVar(value="0")
        self.estado_var = tk.StringVar(
            value="Listo. Registra una acción o carga los datos de demostración."
        )
        self.ultima_revision_var = tk.StringVar(
            value="Aún no se ha revisado ninguna acción de la cola."
        )

        self._configurar_estilos()
        self._construir_interfaz()
        self._actualizar_estado_contenido()
        self._refrescar_todo()

    def _configurar_estilos(self) -> None:
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("TFrame", background="#F4F6F9")
        style.configure("Card.TFrame", background="#FFFFFF", relief="solid", borderwidth=1)
        style.configure("Header.TFrame", background="#1E293B")
        style.configure(
            "Header.TLabel",
            background="#1E293B",
            foreground="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
        )
        style.configure(
            "HeaderSub.TLabel",
            background="#1E293B",
            foreground="#CBD5E1",
            font=("Segoe UI", 9),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#FFFFFF",
            foreground="#0F172A",
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "CardLabel.TLabel",
            background="#FFFFFF",
            foreground="#334155",
            font=("Segoe UI", 9),
        )
        style.configure(
            "KPIValue.TLabel",
            background="#FFFFFF",
            foreground="#0F172A",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "KPILabel.TLabel",
            background="#FFFFFF",
            foreground="#64748B",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
        )
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _construir_interfaz(self) -> None:
        # 1. Encabezado superior
        header = ttk.Frame(self, style="Header.TFrame", padding=(16, 12))
        header.pack(fill="x")

        izq_header = ttk.Frame(header, style="Header.TFrame")
        izq_header.pack(side="left", fill="y")
        ttk.Label(
            izq_header,
            text="Módulo de Análisis de Actividad — Red Social",
            style="Header.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            izq_header,
            text="Estructuras activas: list · LinkedList · Stack · Queue (FIFO) · set",
            style="HeaderSub.TLabel",
        ).pack(anchor="w")

        der_header = ttk.Frame(header, style="Header.TFrame")
        der_header.pack(side="right")
        ttk.Label(
            der_header, text="Umbral sospechoso (X):", style="HeaderSub.TLabel"
        ).pack(side="left", padx=(0, 6))
        ttk.Spinbox(
            der_header, from_=1, to=20, width=4, textvariable=self.umbral_var
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            der_header, text="Reiniciar sesión", command=self._reiniciar_sesion
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            der_header,
            text="Cargar demo",
            style="Primary.TButton",
            command=self._cargar_demo,
        ).pack(side="left")

        # 2. Barra de KPIs (Estadísticas Globales)
        kpi_bar = ttk.Frame(self, padding=(16, 12, 16, 6))
        kpi_bar.pack(fill="x")
        kpi_bar.columnconfigure((0, 1, 2, 3), weight=1, uniform="kpi")

        self._crear_kpi(kpi_bar, 0, "Total de acciones (list)", self.kpi_total_var)
        self._crear_kpi(kpi_bar, 1, "Usuarios únicos (set)", self.kpi_unicos_var)
        self._crear_kpi(kpi_bar, 2, "Cola de moderación (Queue)", self.kpi_cola_var)
        self._crear_kpi(
            kpi_bar, 3, "Usuarios sospechosos (Stack)", self.kpi_sospechosos_var
        )

        # 3. Cuerpo principal (Izquierda: Registro | Derecha: Pestañas)
        body = ttk.Frame(self, padding=(16, 6, 16, 12))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # Panel izquierdo: Registrar acción
        form_card = ttk.Frame(body, style="Card.TFrame", padding=16)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        ttk.Label(form_card, text="Registrar acción", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 12)
        )

        ttk.Label(form_card, text="ID de usuario:", style="CardLabel.TLabel").pack(
            anchor="w"
        )
        self.entry_usuario = ttk.Entry(form_card, textvariable=self.usuario_var, width=28)
        self.entry_usuario.pack(fill="x", pady=(2, 10))

        ttk.Label(form_card, text="Tipo de acción:", style="CardLabel.TLabel").pack(
            anchor="w"
        )
        self.combo_tipo = ttk.Combobox(
            form_card,
            textvariable=self.tipo_var,
            values=TIPOS_ORDENADOS,
            state="readonly",
            width=26,
        )
        self.combo_tipo.pack(fill="x", pady=(2, 10))
        self.combo_tipo.bind("<<ComboboxSelected>>", lambda _e: self._actualizar_estado_contenido())

        ttk.Label(
            form_card,
            text="Contenido (solo publicar / comentar):",
            style="CardLabel.TLabel",
        ).pack(anchor="w")
        self.entry_contenido = ttk.Entry(
            form_card, textvariable=self.contenido_var, width=28
        )
        self.entry_contenido.pack(fill="x", pady=(2, 12))
        self.entry_contenido.bind("<Return>", lambda _e: self._registrar_accion())
        self.entry_usuario.bind("<Return>", lambda _e: self._registrar_accion())

        ttk.Button(
            form_card,
            text="Registrar acción",
            style="Primary.TButton",
            command=self._registrar_accion,
        ).pack(fill="x", pady=(0, 12))

        self.lbl_estado = tk.Label(
            form_card,
            textvariable=self.estado_var,
            bg="#EFF6FF",
            fg="#1E3A8A",
            wraplength=220,
            justify="left",
            padx=10,
            pady=8,
            font=("Segoe UI", 9),
        )
        self.lbl_estado.pack(fill="x", pady=(4, 0))

        # Panel derecho: Pestañas
        self.notebook = ttk.Notebook(body)
        self.notebook.grid(row=0, column=1, sticky="nsew")

        self._construir_tab_ultimas()
        self._construir_tab_historial()
        self._construir_tab_moderacion()
        self._construir_tab_estadisticas()

    def _crear_kpi(
        self, parent: ttk.Frame, col: int, titulo: str, variable: tk.StringVar
    ) -> None:
        card = ttk.Frame(parent, style="Card.TFrame", padding=(12, 10))
        card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0))
        ttk.Label(card, textvariable=variable, style="KPIValue.TLabel").pack(anchor="w")
        ttk.Label(card, text=titulo, style="KPILabel.TLabel").pack(anchor="w")

    def _crear_tabla_acciones(self, parent: ttk.Frame) -> ttk.Treeview:
        contenedor = ttk.Frame(parent)
        contenedor.pack(fill="both", expand=True)

        columnas = ("timestamp", "usuario", "tipo", "contenido")
        tree = ttk.Treeview(contenedor, columns=columnas, show="headings")
        tree.heading("timestamp", text="Timestamp")
        tree.heading("usuario", text="Usuario")
        tree.heading("tipo", text="Tipo de acción")
        tree.heading("contenido", text="Contenido")

        tree.column("timestamp", width=145, anchor="center")
        tree.column("usuario", width=115, anchor="w")
        tree.column("tipo", width=105, anchor="center")
        tree.column("contenido", width=250, anchor="w")

        scroll = ttk.Scrollbar(contenedor, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return tree

    def _construir_tab_ultimas(self) -> None:
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Últimas N acciones (list)")

        barra = ttk.Frame(tab)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(barra, text="Mostrar últimos N eventos:").pack(side="left", padx=(0, 6))
        ttk.Spinbox(
            barra, from_=1, to=200, width=6, textvariable=self.ultimas_n_var
        ).pack(side="left", padx=(0, 8))
        ttk.Button(barra, text="Actualizar", command=self._refrescar_ultimas).pack(
            side="left"
        )

        self.tree_ultimas = self._crear_tabla_acciones(tab)

    def _construir_tab_historial(self) -> None:
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Historial por usuario (LinkedList)")

        barra = ttk.Frame(tab)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Label(barra, text="Usuario:").pack(side="left", padx=(0, 6))
        self.combo_historial = ttk.Combobox(
            barra, textvariable=self.historial_usuario_var, width=22
        )
        self.combo_historial.pack(side="left", padx=(0, 8))
        self.combo_historial.bind(
            "<<ComboboxSelected>>", lambda _e: self._refrescar_historial()
        )
        ttk.Button(barra, text="Consultar", command=self._refrescar_historial).pack(
            side="left"
        )

        self.tree_historial = self._crear_tabla_acciones(tab)

    def _construir_tab_moderacion(self) -> None:
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Cola de moderación (Queue FIFO)")

        barra = ttk.Frame(tab)
        barra.pack(fill="x", pady=(0, 8))
        ttk.Button(
            barra,
            text="Revisar siguiente acción (FIFO)",
            style="Primary.TButton",
            command=self._revisar_siguiente,
        ).pack(side="left")

        ttk.Label(
            tab, textvariable=self.ultima_revision_var, foreground="#334155"
        ).pack(anchor="w", pady=(0, 8))

        self.tree_cola = self._crear_tabla_acciones(tab)

    def _construir_tab_estadisticas(self) -> None:
        tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(tab, text="Estadísticas globales (set)")
        tab.columnconfigure((0, 1), weight=1)
        tab.rowconfigure(1, weight=1)

        ttk.Label(
            tab,
            text="Usuarios únicos activos (set):",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Label(
            tab,
            text="Usuarios con actividad sospechosa:",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=1, sticky="w", padx=(12, 0), pady=(0, 6))

        self.list_activos = tk.Listbox(tab, font=("Segoe UI", 10))
        self.list_activos.grid(row=1, column=0, sticky="nsew")

        self.list_sospechosos = tk.Listbox(tab, font=("Segoe UI", 10), fg="#B91C1C")
        self.list_sospechosos.grid(row=1, column=1, sticky="nsew", padx=(12, 0))

    def _actualizar_estado_contenido(self) -> None:
        if self.tipo_var.get() in TIPOS_CON_CONTENIDO:
            self.entry_contenido.configure(state="normal")
        else:
            self.contenido_var.set("")
            self.entry_contenido.configure(state="disabled")

    def _mostrar_estado(self, texto: str, alerta: bool = False) -> None:
        self.estado_var.set(texto)
        if alerta:
            self.lbl_estado.configure(bg="#FEF2F2", fg="#991B1B")
        else:
            self.lbl_estado.configure(bg="#ECFDF5", fg="#065F46")

    def _registrar_accion(self) -> None:
        id_usuario = self.usuario_var.get().strip()
        tipo = self.tipo_var.get().strip().lower()
        contenido = self.contenido_var.get().strip() if tipo in TIPOS_CON_CONTENIDO else None

        try:
            accion, es_sospechosa = self.analizador.registrar_accion(
                id_usuario=id_usuario,
                tipo_accion=tipo,
                contenido=contenido,
            )
        except ValueError as err:
            messagebox.showwarning("Validación", str(err))
            return

        if es_sospechosa:
            self._mostrar_estado(
                f"ALERTA: '{accion.id_usuario}' superó {self.analizador.moderador.umbral_repeticiones} "
                f"acciones idénticas consecutivas. Enviada a la cola FIFO.",
                alerta=True,
            )
        else:
            self._mostrar_estado(
                f"Acción registrada: {accion.id_usuario} → {accion.tipo_accion}."
            )

        self.historial_usuario_var.set(accion.id_usuario)
        self._refrescar_todo()

    def _revisar_siguiente(self) -> None:
        siguiente = self.analizador.revisar_siguiente_sospechosa()
        if siguiente is None:
            self.ultima_revision_var.set("La cola de moderación está vacía.")
            messagebox.showinfo("Cola FIFO", "No hay acciones pendientes de revisión.")
        else:
            ts = siguiente.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            detalle = f" | '{siguiente.contenido}'" if siguiente.contenido else ""
            self.ultima_revision_var.set(
                f"Revisada (FIFO): [{ts}] {siguiente.id_usuario} - {siguiente.tipo_accion}{detalle}"
            )
        self._refrescar_todo()

    def _reiniciar_sesion(self) -> None:
        try:
            umbral = int(self.umbral_var.get())
            if umbral < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Umbral inválido", "El umbral X debe ser un entero mayor o igual a 1.")
            return

        self.analizador = AnalizadorActividad(umbral_sospechoso=umbral)
        self.ultima_revision_var.set("Sesión reiniciada. Cola de moderación vacía.")
        self._mostrar_estado(f"Sesión reiniciada con umbral X = {umbral}.")
        self._refrescar_todo()

    def _cargar_demo(self) -> None:
        self._reiniciar_sesion()
        base = datetime.now() - timedelta(minutes=2)

        self.analizador.registrar_accion("u_ana", "publicar", "Hola red social", base)
        self.analizador.registrar_accion("u_luis", "comentar", "Bienvenida Ana", base + timedelta(seconds=10))
        self.analizador.registrar_accion("u_ana", "reaccionar", None, base + timedelta(seconds=20))
        self.analizador.registrar_accion("u_maria", "compartir", None, base + timedelta(seconds=30))

        for i in range(self.analizador.moderador.umbral_repeticiones + 2):
            self.analizador.registrar_accion(
                "u_bot", "comentar", "Compra aquí barato", base + timedelta(seconds=40 + i)
            )

        for i in range(self.analizador.moderador.umbral_repeticiones + 1):
            self.analizador.registrar_accion(
                "u_luis", "reaccionar", None, base + timedelta(seconds=60 + i)
            )

        self.historial_usuario_var.set("u_ana")
        self._mostrar_estado("Datos de demostración cargados con actividad sospechosa.", alerta=True)
        self._refrescar_todo()

    def _poblar_tabla(self, tree: ttk.Treeview, acciones: List[Accion]) -> None:
        for item in tree.get_children():
            tree.delete(item)
        for acc in acciones:
            tree.insert(
                "",
                "end",
                values=(
                    acc.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    acc.id_usuario,
                    acc.tipo_accion,
                    acc.contenido if acc.contenido is not None else "—",
                ),
            )

    def _refrescar_ultimas(self) -> None:
        try:
            n = int(self.ultimas_n_var.get())
        except ValueError:
            n = 10
            self.ultimas_n_var.set("10")
        self._poblar_tabla(self.tree_ultimas, self.analizador.obtener_ultimas_acciones(n))

    def _refrescar_historial(self) -> None:
        id_usuario = self.historial_usuario_var.get().strip()
        acciones = self.analizador.obtener_historial_usuario(id_usuario) if id_usuario else []
        self._poblar_tabla(self.tree_historial, acciones)

    def _refrescar_todo(self) -> None:
        stats = self.analizador.obtener_estadisticas()
        self.kpi_total_var.set(str(stats["total_acciones"]))
        self.kpi_unicos_var.set(str(stats["cantidad_usuarios_unicos"]))
        self.kpi_cola_var.set(str(stats["pendientes_en_cola_revision"]))
        sospechosos = stats["usuarios_sospechosos"]
        self.kpi_sospechosos_var.set(str(len(sospechosos)))

        usuarios_ordenados = sorted(self.analizador.usuarios_activos)
        self.combo_historial["values"] = usuarios_ordenados

        self._refrescar_ultimas()
        self._refrescar_historial()
        self._poblar_tabla(self.tree_cola, self.analizador.moderador.pendientes_revision())

        self.list_activos.delete(0, tk.END)
        for u in usuarios_ordenados:
            self.list_activos.insert(tk.END, u)

        self.list_sospechosos.delete(0, tk.END)
        for u in sospechosos:
            self.list_sospechosos.insert(tk.END, u)


if __name__ == "__main__":
    app = AplicacionAnalizador()
    app.mainloop()
