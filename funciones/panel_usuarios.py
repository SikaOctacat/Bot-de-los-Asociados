import json
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from bson import ObjectId
from __init__ import usuarios_info

class PanelUsuariosTkinter(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Gestor de Usuarios - MongoDB")
        self.geometry("1150x750")
        self.minsize(900, 600)

        # Configuración de Paleta de Colores Dark Mode
        self.COLOR_BG = "#1e1e2e"         # Fondo principal
        self.COLOR_PANEL = "#2b2b3b"       # Fondo de paneles/tarjetas
        self.COLOR_ACCENT = "#5865f2"      # Color de acento (Azul Discord / Primario)
        self.COLOR_TEXT = "#ffffff"        # Texto blanco
        self.COLOR_MUTED = "#a0a0b0"       # Texto secundario
        self.COLOR_ENTRY = "#181825"       # Fondo de los campos de texto
        self.COLOR_BTN_SAVE = "#2af598"    # Verde para guardar
        self.COLOR_DANGER = "#ff5555"      # Rojo para eliminar

        self.configure(bg=self.COLOR_BG)

        self.usuario_actual_id = None
        self.modo_creacion = False         # Controla si estamos creando un usuario nuevo
        self.entries_cache = {}
        self.redes_frame = None
        self.redes_entries = {}

        # Configurar estilos ttk
        self.setup_styles()

        # Grid principal (Izquierda: Lista | Derecha: Formulario)
        self.grid_columnconfigure(0, weight=1, minsize=320)
        self.grid_columnconfigure(1, weight=2, minsize=500)
        self.grid_rowconfigure(0, weight=1)

        # ==========================================
        # PANEL IZQUIERDO: Lista de Usuarios + Buscador
        # ==========================================
        left_panel = tk.Frame(self, bg=self.COLOR_PANEL, padx=15, pady=15)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)

        lbl_title_left = tk.Label(
            left_panel, text="Usuarios", font=("Segoe UI", 16, "bold"),
            bg=self.COLOR_PANEL, fg=self.COLOR_TEXT
        )
        lbl_title_left.pack(anchor="w", pady=(0, 5))

        # --- BOTÓN NUEVO USUARIO ---
        btn_nuevo = tk.Button(
            left_panel, text="➕ Nuevo Usuario", font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_ACCENT, fg=self.COLOR_TEXT, activebackground="#4752c4",
            activeforeground=self.COLOR_TEXT, bd=0, pady=6, cursor="hand2",
            command=self.preparar_nuevo_usuario
        )
        btn_nuevo.pack(fill="x", pady=(0, 5))

        # --- BOTÓN GRÁFICA DE NIVELES ---
        btn_grafica = tk.Button(
            left_panel, text="📊 Ver Gráfica de Niveles", font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, activebackground=self.COLOR_ENTRY,
            activeforeground=self.COLOR_TEXT, bd=1, relief="solid", pady=6, cursor="hand2",
            command=self.mostrar_grafica_niveles
        )
        btn_grafica.pack(fill="x", pady=(0, 5))

        # --- BOTÓN EXPORTAR VERIFICADOS ---
        btn_exportar = tk.Button(
            left_panel, text="📤 Exportar Verificados (JSON/TXT)", font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_PANEL, fg=self.COLOR_BTN_SAVE, activebackground=self.COLOR_ENTRY,
            activeforeground=self.COLOR_BTN_SAVE, bd=1, relief="solid", pady=6, cursor="hand2",
            command=self.exportar_usuarios_verificados
        )
        btn_exportar.pack(fill="x", pady=(0, 10))

        # --- BUSCADOR ---
        search_frame = tk.Frame(left_panel, bg=self.COLOR_PANEL)
        search_frame.pack(fill="x", pady=(0, 10))

        lbl_search_icon = tk.Label(
            search_frame, text="🔍", font=("Segoe UI", 11),
            bg=self.COLOR_PANEL, fg=self.COLOR_MUTED
        )
        lbl_search_icon.pack(side="left", padx=(0, 5))

        self.var_busqueda = tk.StringVar()
        self.var_busqueda.trace_add("write", lambda *args: self.cargar_lista_usuarios())

        self.ent_busqueda = tk.Entry(
            search_frame, textvariable=self.var_busqueda, font=("Segoe UI", 10),
            bg=self.COLOR_ENTRY, fg=self.COLOR_TEXT, insertbackground="white",
            bd=1, relief="solid"
        )
        self.ent_busqueda.pack(side="left", fill="x", expand=True, ipady=4)

        # Pestañas (Registrados vs No Registrados)
        self.notebook = ttk.Notebook(left_panel)
        self.notebook.pack(fill="both", expand=True)

        self.tab_registrados = tk.Frame(self.notebook, bg=self.COLOR_PANEL)
        self.tab_no_registrados = tk.Frame(self.notebook, bg=self.COLOR_PANEL)

        self.notebook.add(self.tab_registrados, text=" Registrados ")
        self.notebook.add(self.tab_no_registrados, text=" No Registrados ")

        # Scrollbars para listas
        self.scroll_registrados = self.crear_scrollable_frame(self.tab_registrados)
        self.scroll_no_registrados = self.crear_scrollable_frame(self.tab_no_registrados)

        # ==========================================
        # PANEL DERECHO: Editor de Usuario
        # ==========================================
        right_panel = tk.Frame(self, bg=self.COLOR_PANEL, padx=20, pady=15)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(0, 15), pady=15)

        self.lbl_editor_title = tk.Label(
            right_panel, text="Selecciona un usuario de la lista",
            font=("Segoe UI", 15, "bold"), bg=self.COLOR_PANEL, fg=self.COLOR_MUTED
        )
        self.lbl_editor_title.pack(anchor="w", pady=(0, 10))

        # ÁREA CON SCROLL PARA EL FORMULARIO
        self.scroll_editor = self.crear_scrollable_frame(right_panel)

        # Botón Guardar Cambios
        self.btn_guardar = tk.Button(
            right_panel, text="💾 Guardar Cambios", font=("Segoe UI", 11, "bold"),
            bg=self.COLOR_BTN_SAVE, fg="#11111b", activebackground="#20c978",
            bd=0, padx=20, pady=10, cursor="hand2", command=self.guardar_cambios, state="disabled"
        )
        self.btn_guardar.pack(fill="x", pady=(10, 0))

        # Cargar usuarios desde la base de datos
        self.cargar_lista_usuarios()

    def setup_styles(self):
        """Aplica estilos modernos a los componentes ttk nativos."""
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TNotebook", background=self.COLOR_PANEL, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.COLOR_BG, foreground=self.COLOR_MUTED,
                        padding=[12, 6], font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", self.COLOR_ACCENT)],
                  foreground=[("selected", self.COLOR_TEXT)])

    def crear_scrollable_frame(self, parent):
        """Crea un contenedor con barra de desplazamiento vertical integrada."""
        canvas = tk.Canvas(parent, bg=self.COLOR_PANEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.COLOR_PANEL)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def _on_canvas_configure(event):
            canvas.itemconfig(canvas_window, width=event.width)

        canvas.bind('<Configure>', _on_canvas_configure)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return scroll_frame

    def cargar_lista_usuarios(self):
        """Obtiene y filtra los usuarios desde MongoDB según orden de 'num' y alfabético."""
        for child in self.scroll_registrados.winfo_children():
            child.destroy()
        for child in self.scroll_no_registrados.winfo_children():
            child.destroy()

        filtro = self.var_busqueda.get().strip().lower()
        usuarios = list(usuarios_info.find({}))

        validados = []
        no_validados = []

        for user in usuarios:
            nombre = str(user.get("nombre", "")).lower()
            discriminador = str(user.get("discriminador_discord", "")).lower()
            aliases = [str(a).lower() for a in user.get("aliases", [])]

            if filtro:
                coincide = (
                    filtro in nombre or 
                    filtro in discriminador or 
                    any(filtro in a for a in aliases)
                )
                if not coincide:
                    continue

            if user.get("validado", False):
                validados.append(user)
            else:
                no_validados.append(user)

        # Ordenar usuarios validados:
        # 1. Los que tienen 'num' (numéricos) ordenados de menor a mayor.
        # 2. Los que no tienen 'num' ordenados alfabéticamente por nombre o discriminador.
        def clave_orden_validados(u):
            num = u.get("num")
            nombre_sort = (u.get("nombre") or u.get("discriminador_discord") or "").lower()
            if num is not None and isinstance(num, (int, float)):
                return (0, num, nombre_sort)
            else:
                return (1, 0, nombre_sort)

        validados.sort(key=clave_orden_validados)

        # Ordenar no validados también alfabéticamente
        no_validados.sort(key=lambda u: (u.get("nombre") or u.get("discriminador_discord") or "").lower())

        # Renderizar Validados
        for user in validados:
            nombre_mostrado = user.get("nombre") or user.get("discriminador_discord") or "Sin Nombre"
            doc_id = str(user["_id"])
            num_val = user.get("num")

            prefix = f"#{num_val} " if num_val is not None else ""
            texto_boton = f" {prefix}👤 {nombre_mostrado}"

            btn = tk.Button(
                self.scroll_registrados, text=texto_boton, anchor="w",
                font=("Segoe UI", 10), bg=self.COLOR_BG, fg=self.COLOR_TEXT,
                activebackground=self.COLOR_ACCENT, activeforeground=self.COLOR_TEXT,
                bd=0, pady=8, padx=10, cursor="hand2",
                command=lambda uid=doc_id: self.cargar_formulario_usuario(uid)
            )
            btn.pack(fill="x", pady=3)

        # Renderizar No Validados
        for user in no_validados:
            nombre_mostrado = user.get("nombre") or user.get("discriminador_discord") or "Sin Nombre"
            doc_id = str(user["_id"])

            btn = tk.Button(
                self.scroll_no_registrados, text=f"  👤 {nombre_mostrado}", anchor="w",
                font=("Segoe UI", 10), bg=self.COLOR_BG, fg=self.COLOR_TEXT,
                activebackground=self.COLOR_ACCENT, activeforeground=self.COLOR_TEXT,
                bd=0, pady=8, padx=10, cursor="hand2",
                command=lambda uid=doc_id: self.cargar_formulario_usuario(uid)
            )
            btn.pack(fill="x", pady=3)

    def preparar_nuevo_usuario(self):
        """Prepara el panel derecho con la estructura limpia para un usuario nuevo."""
        self.usuario_actual_id = None
        self.modo_creacion = True
        self.entries_cache.clear()
        self.redes_entries.clear()

        for widget in self.scroll_editor.winfo_children():
            widget.destroy()

        self.lbl_editor_title.config(
            text="Creando Nuevo Usuario",
            fg=self.COLOR_ACCENT
        )
        self.btn_guardar.config(state="normal")

        # Estructura base requerida
        plantilla_usuario = {
            "nombre": "",
            "primera_aparicion": "",
            "aliases": [],
            "frase": "",
            "descripcion": "",
            "titulos": [],
            "redes": {},
            "discriminador_discord": "",
            "validado": False,
            "estadisticas": {
                "estrellas": 0,
                "mensajes": 0,
                "xp": 0,
                "nivel": 0,
                "porcentaje": 0,
                "corazones": 0,
                "descontextualizaciones": 0
            },
            "num": None
        }

        # Renderizar formulario usando la misma lógica de campos
        for clave, valor in plantilla_usuario.items():
            if clave == "redes":
                self.crear_seccion_redes(valor)
                continue

            frame_campo = tk.Frame(self.scroll_editor, bg=self.COLOR_PANEL, pady=6)
            frame_campo.pack(fill="x", expand=True)

            lbl = tk.Label(
                frame_campo, text=clave.capitalize().replace("_", " "),
                font=("Segoe UI", 10, "bold"), bg=self.COLOR_PANEL, fg=self.COLOR_MUTED
            )
            lbl.pack(anchor="w", pady=(0, 2))

            if isinstance(valor, bool):
                var = tk.BooleanVar(value=valor)
                chk = tk.Checkbutton(
                    frame_campo, text="Validado / Confirmado", variable=var,
                    bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, activebackground=self.COLOR_PANEL,
                    activeforeground=self.COLOR_TEXT, selectcolor=self.COLOR_ENTRY, font=("Segoe UI", 10)
                )
                chk.pack(anchor="w")
                self.entries_cache[clave] = var

            elif isinstance(valor, str):
                if len(valor) > 60 or clave == "descripcion":
                    txt = tk.Text(
                        frame_campo, height=3, font=("Segoe UI", 10),
                        bg=self.COLOR_ENTRY, fg=self.COLOR_TEXT, insertbackground="white",
                        bd=1, relief="solid", wrap="word"
                    )
                    txt.insert("1.0", valor)
                    txt.pack(fill="x", expand=True)
                    self.entries_cache[clave] = (txt, "text")
                else:
                    ent = tk.Entry(
                        frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                        fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                    )
                    ent.insert(0, valor)
                    ent.pack(fill="x", expand=True, ipady=4)
                    self.entries_cache[clave] = ent

            elif isinstance(valor, (int, float)):
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                ent.insert(0, str(valor))
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = ent

            elif isinstance(valor, list):
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                ent.insert(0, ", ".join([str(x) for x in valor]))
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = (ent, "list")

            elif isinstance(valor, dict):
                sub_group = tk.LabelFrame(
                    frame_campo, text=f" {clave.capitalize()} ", font=("Segoe UI", 9, "bold"),
                    bg=self.COLOR_PANEL, fg=self.COLOR_ACCENT, bd=1, relief="solid", padx=10, pady=8
                )
                sub_group.pack(fill="x", expand=True, pady=4)

                self.entries_cache[clave] = {}
                for sub_k, sub_v in valor.items():
                    sub_f = tk.Frame(sub_group, bg=self.COLOR_PANEL)
                    sub_f.pack(fill="x", expand=True, pady=2)

                    sub_lbl = tk.Label(
                        sub_f, text=f"{sub_k}:", font=("Segoe UI", 9),
                        bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, width=22, anchor="w"
                    )
                    sub_lbl.pack(side="left")

                    sub_ent = tk.Entry(
                        sub_f, font=("Segoe UI", 9), bg=self.COLOR_ENTRY,
                        fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                    )
                    sub_ent.insert(0, str(sub_v) if sub_v is not None else "")
                    sub_ent.pack(side="right", fill="x", expand=True, ipady=2)

                    self.entries_cache[clave][sub_k] = sub_ent

            elif valor is None:
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                texto_inicial = ""
                if clave == "num":
                    try:
                        pipeline = [
                            {"$match": {"num": {"$type": "number"}}},
                            {"$group": {"_id": None, "maxNum": {"$max": "$num"}}}
                        ]
                        resultado = list(usuarios_info.aggregate(pipeline))
                        if resultado and "maxNum" in resultado[0]:
                            texto_inicial = str(resultado[0]["maxNum"] + 1)
                        else:
                            texto_inicial = "0"
                    except Exception:
                        texto_inicial = ""

                ent.insert(0, texto_inicial)
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = ent

    def cargar_formulario_usuario(self, user_id):
        """Construye el formulario editable para el usuario seleccionado."""
        self.usuario_actual_id = user_id
        self.modo_creacion = False
        self.entries_cache.clear()
        self.redes_entries.clear()

        for widget in self.scroll_editor.winfo_children():
            widget.destroy()

        usuario = usuarios_info.find_one({"_id": ObjectId(user_id)})
        if not usuario:
            messagebox.showerror("Error", "El usuario no existe.")
            return

        nombre_titular = usuario.get('nombre') or usuario.get('discriminador_discord') or 'Usuario'
        self.lbl_editor_title.config(
            text=f"Editando a: {nombre_titular}",
            fg=self.COLOR_TEXT
        )
        self.btn_guardar.config(state="normal")

        # Iterar sobre las propiedades del usuario
        for clave, valor in usuario.items():
            if clave in ["_id", "mensajes_md"]:
                continue

            if clave == "redes":
                self.crear_seccion_redes(valor)
                continue

            frame_campo = tk.Frame(self.scroll_editor, bg=self.COLOR_PANEL, pady=6)
            frame_campo.pack(fill="x", expand=True)

            lbl = tk.Label(
                frame_campo, text=clave.capitalize().replace("_", " "),
                font=("Segoe UI", 10, "bold"), bg=self.COLOR_PANEL, fg=self.COLOR_MUTED
            )
            lbl.pack(anchor="w", pady=(0, 2))

            if isinstance(valor, bool):
                var = tk.BooleanVar(value=valor)
                chk = tk.Checkbutton(
                    frame_campo, text="Validado / Confirmado", variable=var,
                    bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, activebackground=self.COLOR_PANEL,
                    activeforeground=self.COLOR_TEXT, selectcolor=self.COLOR_ENTRY, font=("Segoe UI", 10)
                )
                chk.pack(anchor="w")
                self.entries_cache[clave] = var

            elif isinstance(valor, str):
                if len(valor) > 60 or clave == "descripcion":
                    txt = tk.Text(
                        frame_campo, height=3, font=("Segoe UI", 10),
                        bg=self.COLOR_ENTRY, fg=self.COLOR_TEXT, insertbackground="white",
                        bd=1, relief="solid", wrap="word"
                    )
                    txt.insert("1.0", valor)
                    txt.pack(fill="x", expand=True)
                    self.entries_cache[clave] = (txt, "text")
                else:
                    ent = tk.Entry(
                        frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                        fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                    )
                    ent.insert(0, valor)
                    ent.pack(fill="x", expand=True, ipady=4)
                    self.entries_cache[clave] = ent

            elif isinstance(valor, (int, float)):
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                ent.insert(0, str(valor))
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = ent

            elif isinstance(valor, list):
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                ent.insert(0, ", ".join([str(x) for x in valor]))
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = (ent, "list")

            elif isinstance(valor, dict):
                sub_group = tk.LabelFrame(
                    frame_campo, text=f" {clave.capitalize()} ", font=("Segoe UI", 9, "bold"),
                    bg=self.COLOR_PANEL, fg=self.COLOR_ACCENT, bd=1, relief="solid", padx=10, pady=8
                )
                sub_group.pack(fill="x", expand=True, pady=4)

                self.entries_cache[clave] = {}
                for sub_k, sub_v in valor.items():
                    sub_f = tk.Frame(sub_group, bg=self.COLOR_PANEL)
                    sub_f.pack(fill="x", expand=True, pady=2)

                    sub_lbl = tk.Label(
                        sub_f, text=f"{sub_k}:", font=("Segoe UI", 9),
                        bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, width=22, anchor="w"
                    )
                    sub_lbl.pack(side="left")

                    sub_ent = tk.Entry(
                        sub_f, font=("Segoe UI", 9), bg=self.COLOR_ENTRY,
                        fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                    )
                    sub_ent.insert(0, str(sub_v) if sub_v is not None else "")
                    sub_ent.pack(side="right", fill="x", expand=True, ipady=2)

                    self.entries_cache[clave][sub_k] = sub_ent

            elif valor is None:
                ent = tk.Entry(
                    frame_campo, font=("Segoe UI", 10), bg=self.COLOR_ENTRY,
                    fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
                )
                texto_inicial = ""
                if clave == "num":
                    try:
                        pipeline = [
                            {"$match": {"num": {"$type": "number"}}},
                            {"$group": {"_id": None, "maxNum": {"$max": "$num"}}}
                        ]
                        resultado = list(usuarios_info.aggregate(pipeline))
                        if resultado and "maxNum" in resultado[0]:
                            texto_inicial = str(resultado[0]["maxNum"] + 1)
                        else:
                            texto_inicial = "0"
                    except Exception:
                        texto_inicial = ""

                ent.insert(0, texto_inicial)
                ent.pack(fill="x", expand=True, ipady=4)
                self.entries_cache[clave] = ent

    def crear_seccion_redes(self, dict_redes):
        """Sección interactiva para redes sociales."""
        group = tk.LabelFrame(
            self.scroll_editor, text=" Redes Sociales ", font=("Segoe UI", 10, "bold"),
            bg=self.COLOR_PANEL, fg=self.COLOR_ACCENT, bd=1, relief="solid", padx=10, pady=10
        )
        group.pack(fill="x", expand=True, pady=8)

        self.redes_frame = tk.Frame(group, bg=self.COLOR_PANEL)
        self.redes_frame.pack(fill="x", expand=True)

        if isinstance(dict_redes, dict):
            for red, usuario_red in dict_redes.items():
                self.agregar_fila_red(red, usuario_red)

        btn_add = tk.Button(
            group, text="➕ Agregar otra red social", font=("Segoe UI", 9, "bold"),
            bg=self.COLOR_ACCENT, fg=self.COLOR_TEXT, bd=0, pady=5, cursor="hand2",
            command=lambda: self.agregar_fila_red("", "")
        )
        btn_add.pack(anchor="w", pady=(8, 0))

    def agregar_fila_red(self, red="", usuario_red=""):
        """Añade una fila de red social."""
        row_frame = tk.Frame(self.redes_frame, bg=self.COLOR_PANEL)
        row_frame.pack(fill="x", expand=True, pady=3)

        ent_plat = tk.Entry(
            row_frame, font=("Segoe UI", 9), bg=self.COLOR_ENTRY,
            fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid", width=15
        )
        ent_plat.insert(0, red)
        ent_plat.pack(side="left", padx=(0, 5), ipady=3)

        ent_val = tk.Entry(
            row_frame, font=("Segoe UI", 9), bg=self.COLOR_ENTRY,
            fg=self.COLOR_TEXT, insertbackground="white", bd=1, relief="solid"
        )
        ent_val.insert(0, usuario_red)
        ent_val.pack(side="left", fill="x", expand=True, padx=(0, 5), ipady=3)

        btn_del = tk.Button(
            row_frame, text="✖", font=("Segoe UI", 8, "bold"),
            bg=self.COLOR_DANGER, fg="white", bd=0, padx=8, cursor="hand2",
            command=lambda: self.eliminar_fila_red(row_frame)
        )
        btn_del.pack(side="right")

        self.redes_entries[row_frame] = (ent_plat, ent_val)

    def eliminar_fila_red(self, row_frame):
        """Elimina la fila de red social."""
        if row_frame in self.redes_entries:
            del self.redes_entries[row_frame]
        row_frame.destroy()

    def mostrar_grafica_niveles(self):
        """Muestra una ventana emergente con un gráfico de barras nativo (Eje X: Nivel, Eje Y: Cantidad de personas)."""
        # 1. Obtener datos de MongoDB (agrupando por nivel)
        pipeline = [
            {"$group": {"_id": {"$ifNull": ["$estadisticas.nivel", 0]}, "cantidad": {"$sum": 1}}},
            {"$sort": {"_id": 1}}
        ]
        datos = list(usuarios_info.aggregate(pipeline))

        # Crear ventana emergente (Toplevel)
        v_grafica = tk.Toplevel(self)
        v_grafica.title("Distribución de Niveles")
        v_grafica.geometry("700x450")
        v_grafica.configure(bg=self.COLOR_BG)
        v_grafica.transient(self)
        v_grafica.grab_set()

        # Título superior
        lbl_titulo = tk.Label(
            v_grafica, text="Distribución de Personas por Nivel",
            font=("Segoe UI", 14, "bold"), bg=self.COLOR_BG, fg=self.COLOR_TEXT
        )
        lbl_titulo.pack(pady=15)

        if not datos:
            lbl_vacio = tk.Label(
                v_grafica, text="No hay datos de niveles disponibles.",
                font=("Segoe UI", 11), bg=self.COLOR_BG, fg=self.COLOR_MUTED
            )
            lbl_vacio.pack(pady=50)
            return

        # 2. Crear Canvas para dibujar las barras
        canvas_w, canvas_h = 640, 320
        canvas = tk.Canvas(v_grafica, width=canvas_w, height=canvas_h, bg=self.COLOR_PANEL, highlightthickness=0)
        canvas.pack(padx=20, pady=10)

        niveles = [item["_id"] for item in datos]
        cantidades = [item["cantidad"] for item in datos]

        max_cant = max(cantidades) if cantidades else 1
        max_nivel = max(niveles) if niveles else 1
        min_nivel = min(niveles) if niveles else 0

        # Márgenes internos del canvas
        margin_x = 50
        margin_y = 40
        plot_w = canvas_w - (margin_x * 2)
        plot_h = canvas_h - (margin_y * 2)

        # Dibujar Ejes X e Y
        canvas.create_line(margin_x, canvas_h - margin_y, canvas_w - margin_x, canvas_h - margin_y, fill=self.COLOR_MUTED, width=2) # Eje X
        canvas.create_line(margin_x, margin_y, margin_x, canvas_h - margin_y, fill=self.COLOR_MUTED, width=2) # Eje Y

        # Dibujar líneas guía horizontales y etiquetas del Eje Y
        num_lineas = 4
        for i in range(num_lineas + 1):
            val_y = int((max_cant / num_lineas) * i)
            pos_y = (canvas_h - margin_y) - (plot_h / num_lineas) * i
            
            # Línea de guía tenue
            if i > 0:
                canvas.create_line(margin_x, pos_y, canvas_w - margin_x, pos_y, fill="#38384f", dash=(2, 2))
            
            # Texto Eje Y
            canvas.create_text(margin_x - 10, pos_y, text=str(val_y), fill=self.COLOR_MUTED, font=("Segoe UI", 8), anchor="e")

        # 3. Dibujar barras distribuidas por nivel en el Eje X
        rango_niveles = max_nivel - min_nivel + 1
        ancho_disponible = plot_w / max(rango_niveles, 1)
        ancho_barra = max(min(ancho_disponible * 0.6, 40), 10) # Ancho dinámico de barra

        # Mapear cantidades existentes por nivel para acceso rápido
        dict_datos = {item["_id"]: item["cantidad"] for item in datos}

        for nivel in range(min_nivel, max_nivel + 1):
            cantidad = dict_datos.get(nivel, 0)
            
            # Coordenadas X centradas para este nivel
            idx = nivel - min_nivel
            x_centro = margin_x + (idx * ancho_disponible) + (ancho_disponible / 2)
            x0 = x_centro - (ancho_barra / 2)
            x1 = x_centro + (ancho_barra / 2)

            # Altura de la barra proporcional
            altura_barra = (cantidad / max_cant) * plot_h if max_cant > 0 else 0
            y0 = (canvas_h - margin_y) - altura_barra
            y1 = canvas_h - margin_y

            # Dibujar barra (si hay cantidad > 0)
            if cantidad > 0:
                canvas.create_rectangle(x0, y0, x1, y1, fill=self.COLOR_ACCENT, outline="")
                # Etiqueta de cantidad encima de la barra
                canvas.create_text(x_centro, y0 - 10, text=str(cantidad), fill=self.COLOR_TEXT, font=("Segoe UI", 9, "bold"))

            # Etiqueta del Eje X (Nivel)
            canvas.create_text(x_centro, (canvas_h - margin_y) + 15, text=f"{nivel}", fill=self.COLOR_MUTED, font=("Segoe UI", 9))

    def exportar_usuarios_verificados(self):
        """Consulta los usuarios con validado=True, los ordena y exporta a .json y .txt."""
        validados = list(usuarios_info.find({"validado": True}))

        if not validados:
            messagebox.showwarning("Sin datos", "No hay usuarios verificados para exportar.")
            return

        # Aplicar el mismo ordenamiento de la interfaz (por 'num' y luego alfabético)
        def clave_orden_validados(u):
            num = u.get("num")
            nombre_sort = (u.get("nombre") or u.get("discriminador_discord") or "").lower()
            if num is not None and isinstance(num, (int, float)):
                return (0, num, nombre_sort)
            return (1, 0, nombre_sort)

        validados.sort(key=clave_orden_validados)

        # Seleccionar carpeta destino
        carpeta = filedialog.askdirectory(title="Selecciona la carpeta donde guardar los archivos")
        if not carpeta:
            return  # El usuario canceló la selección

        fecha_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
        ruta_json = f"{carpeta}/usuarios_verificados_{fecha_str}.json"
        ruta_txt = f"{carpeta}/usuarios_verificados_{fecha_str}.txt"

        try:
            # --- 1. EXPORTAR A JSON ---
            datos_json = []
            for u in validados:
                copia = dict(u)
                # Convertir ObjectId a string para evitar TypeError en json.dump
                if "_id" in copia:
                    copia["_id"] = str(copia["_id"])
                # Opcional: excluir mensajes_md si es muy pesado y no lo necesitas
                copia.pop("mensajes_md", None)
                datos_json.append(copia)

            with open(ruta_json, "w", encoding="utf-8") as f_json:
                json.dump(datos_json, f_json, ensure_ascii=False, indent=4, default=str)

            # --- 2. EXPORTAR A TXT ORDENADO ---
            lineas_txt = [
                "=================================================================",
                f" REPORTE DE USUARIOS VERIFICADOS ({len(validados)} registros)",
                f" Fecha de exportación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                "=================================================================\n"
            ]

            for u in validados:
                num = u.get("num")
                num_str = f"#{num}" if num is not None else "[Sin número]"
                nombre = u.get("nombre") or "Sin nombre"
                discord_tag = u.get("discriminador_discord") or "N/A"
                primera_ap = u.get("primera_aparicion") or "No registrada"
                frase = u.get("frase") or "Sin frase"
                descripcion = u.get("descripcion") or "Sin descripción"

                aliases = ", ".join(u.get("aliases", [])) or "Ninguno"
                titulos = ", ".join(u.get("titulos", [])) or "Ninguno"

                lineas_txt.append(f"{num_str} | {nombre} (@{discord_tag})")
                lineas_txt.append("-" * 65)
                lineas_txt.append(f"  • Primera aparición : {primera_ap}")
                lineas_txt.append(f"  • Aliases           : {aliases}")
                lineas_txt.append(f"  • Títulos           : {titulos}")
                lineas_txt.append(f"  • Frase             : \"{frase}\"")
                lineas_txt.append(f"  • Descripción       : {descripcion}")

                # Redes sociales
                redes = u.get("redes", {})
                if redes and isinstance(redes, dict):
                    redes_fmt = ", ".join([f"{k}: {v}" for k, v in redes.items()])
                    lineas_txt.append(f"  • Redes             : {redes_fmt}")
                else:
                    lineas_txt.append("  • Redes             : Ninguna")

                # Estadísticas
                stats = u.get("estadisticas", {})
                if stats and isinstance(stats, dict):
                    stats_fmt = (
                        f"Nivel {stats.get('nivel', 0)} ({stats.get('porcentaje', 0)}%) | "
                        f"XP: {stats.get('xp', 0)} | Mensajes: {stats.get('mensajes', 0)} | "
                        f"⭐ {stats.get('estrellas', 0)} | ❤️ {stats.get('corazones', 0)} | "
                        f"Descont.: {stats.get('descontextualizaciones', 0)}"
                    )
                    lineas_txt.append(f"  • Estadísticas      : {stats_fmt}")

                lineas_txt.append("\n")

            with open(ruta_txt, "w", encoding="utf-8") as f_txt:
                f_txt.write("\n".join(lineas_txt))

            messagebox.showinfo(
                "Exportación Exitosa",
                f"Se exportaron {len(validados)} usuarios verificados.\n\n"
                f"Archivos generados en:\n{carpeta}"
            )

        except Exception as e:
            messagebox.showerror("Error al exportar", f"Ocurrió un error al generar los archivos:\n{e}")

    def guardar_cambios(self):
        """Guarda las modificaciones o crea un nuevo usuario en MongoDB con validación de 'num'."""
        if not self.modo_creacion and not self.usuario_actual_id:
            return

        data_dict = {}

        # Parsear campos (tu código actual de parseo...)
        for clave, obj in self.entries_cache.items():
            if isinstance(obj, tk.BooleanVar):
                data_dict[clave] = obj.get()

            elif isinstance(obj, tk.Entry):
                val = obj.get().strip()
                if val == "":
                    data_dict[clave] = None
                elif val.isdigit():
                    data_dict[clave] = int(val)
                else:
                    try:
                        data_dict[clave] = float(val)
                    except ValueError:
                        data_dict[clave] = val

            elif isinstance(obj, tuple):
                tipo = obj[1]
                widget = obj[0]
                if tipo == "text":
                    data_dict[clave] = widget.get("1.0", "end-1c").strip()
                elif tipo == "list":
                    elementos = [item.strip() for item in widget.get().split(",") if item.strip()]
                    data_dict[clave] = elementos

            elif isinstance(obj, dict):
                sub_dict = {}
                for sub_k, sub_ent in obj.items():
                    val = sub_ent.get().strip()
                    if val == "":
                        sub_dict[sub_k] = None
                    elif val.isdigit():
                        sub_dict[sub_k] = int(val)
                    else:
                        try:
                            sub_dict[sub_k] = float(val)
                        except ValueError:
                            sub_dict[sub_k] = val
                data_dict[clave] = sub_dict

        # Parsear Redes
        redes_dict = {}
        for _, (ent_plat, ent_val) in self.redes_entries.items():
            plat = ent_plat.get().strip()
            val = ent_val.get().strip()
            if plat:
                redes_dict[plat] = val

        data_dict["redes"] = redes_dict

        # Validación obligatoria del discriminador de Discord
        discriminador_val = data_dict.get("discriminador_discord")
        if not discriminador_val or str(discriminador_val).strip() == "":
            messagebox.showerror("Error de validación", "El campo 'Discriminador Discord' es obligatorio para guardar el usuario.")
            return

        # ==========================================
        # LÓGICA DE VALIDACIÓN DEL CAMPO 'num'
        # ==========================================
        nuevo_num = data_dict.get("num")
        
        if isinstance(nuevo_num, (int, float)):
            # Obtener el mayor 'num' actual en la BD (excluyendo al usuario actual si estamos editando)
            query_max = {"num": {"$type": "number"}}
            if not self.modo_creacion and self.usuario_actual_id:
                query_max["_id"] = {"$ne": ObjectId(self.usuario_actual_id)}
            
            pipeline = [
                {"$match": query_max},
                {"$group": {"_id": None, "maxNum": {"$max": "$num"}}}
            ]
            resultado = list(usuarios_info.aggregate(pipeline))
            max_num = resultado[0]["maxNum"] if resultado and "maxNum" in resultado[0] else -1

            # Caso 1: Mayor que el mayor + 1 (Se generarían huecos)
            if nuevo_num > max_num + 1:
                respuesta = messagebox.askyesno(
                    "Advertencia de Huecos",
                    f"El número ingresado ({nuevo_num}) es mayor al siguiente consecutivo recomendado ({max_num + 1}).\n"
                    "Esto dejará huecos en la numeración.\n\n¿Deseas continuar de todas formas?",
                    icon="warning"
                )
                if not respuesta:
                    return # Cancela la operación

            # Caso 2: Menor o igual al mayor actual
            elif nuevo_num <= max_num:
                # Creamos una ventana de diálogo personalizada para las 3 opciones
                eleccion = [None] # Contenedor mutable para capturar la respuesta
                
                dialogo = tk.Toplevel(self)
                dialogo.title("Conflicto de Numeración")
                dialogo.geometry("400x200")
                dialogo.configure(bg=self.COLOR_PANEL)
                dialogo.transient(self)
                dialogo.grab_set()
                
                # Centrar ventana
                dialogo.update_idletasks()
                x = self.winfo_x() + (self.winfo_width() // 2) - 200
                y = self.winfo_y() + (self.winfo_height() // 2) - 100
                dialogo.geometry(f"+{x}+{y}")

                lbl_msg = tk.Label(
                    dialogo, 
                    text=f"El número {nuevo_num} ya está en uso o es menor al máximo actual ({max_num}).\n¿Qué acción deseas realizar?",
                    font=("Segoe UI", 10), bg=self.COLOR_PANEL, fg=self.COLOR_TEXT, wraplength=380, justify="center"
                ),
                lbl_msg[0].pack(pady=20)

                def seleccionar(opcion):
                    eleccion[0] = opcion
                    dialogo.destroy()

                btn_frame = tk.Frame(dialogo, bg=self.COLOR_PANEL)
                btn_frame.pack(pady=10)

                tk.Button(btn_frame, text="Cancelar", bg=self.COLOR_DANGER, fg="white", font=("Segoe UI", 9, "bold"), bd=0, padx=10, pady=5, command=lambda: seleccionar("cancelar")).pack(side="left", padx=5)
                tk.Button(btn_frame, text="Desplazar resto", bg=self.COLOR_ACCENT, fg="white", font=("Segoe UI", 9, "bold"), bd=0, padx=10, pady=5, command=lambda: seleccionar("desplazar")).pack(side="left", padx=5)
                tk.Button(btn_frame, text="Forzar número", bg=self.COLOR_BTN_SAVE, fg="#11111b", font=("Segoe UI", 9, "bold"), bd=0, padx=10, pady=5, command=lambda: seleccionar("forzar")).pack(side="left", padx=5)

                self.wait_window(dialogo)

                if eleccion[0] == "cancelar" or eleccion[0] is None:
                    return
                elif eleccion[0] == "desplazar":
                    # Desplazar a todos los usuarios con num >= nuevo_num sumándoles 1
                    query_filtro = {"num": {"$gte": nuevo_num}}
                    if not self.modo_creacion and self.usuario_actual_id:
                        query_filtro["_id"] = {"$ne": ObjectId(self.usuario_actual_id)}
                    usuarios_info.update_many(query_filtro, {"$inc": {"num": 1}})
                elif eleccion[0] == "forzar":
                    # Simplemente continúa y guarda con el número duplicado/colisionado
                    pass

        try:
            if self.modo_creacion:
                usuarios_info.insert_one(data_dict)
                messagebox.showinfo("Éxito", "Usuario nuevo creado correctamente.")
                self.modo_creacion = False
            else:
                usuarios_info.update_one(
                    {"_id": ObjectId(self.usuario_actual_id)},
                    {"$set": data_dict}
                )
                messagebox.showinfo("Éxito", "Usuario guardado correctamente.")

            self.cargar_lista_usuarios()
            # Recargar el formulario actual si se estaba editando para reflejar cambios si hubo desplazamiento
            if not self.modo_creacion and self.usuario_actual_id:
                self.cargar_formulario_usuario(self.usuario_actual_id)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar en la base de datos: {e}")
        """Guarda las modificaciones o crea un nuevo usuario en MongoDB."""
        if not self.modo_creacion and not self.usuario_actual_id:
            return

        data_dict = {}

        # Parsear campos
        for clave, obj in self.entries_cache.items():
            if isinstance(obj, tk.BooleanVar):
                data_dict[clave] = obj.get()

            elif isinstance(obj, tk.Entry):
                val = obj.get().strip()
                if val == "":
                    data_dict[clave] = None
                elif val.isdigit():
                    data_dict[clave] = int(val)
                else:
                    try:
                        data_dict[clave] = float(val)
                    except ValueError:
                        data_dict[clave] = val

            elif isinstance(obj, tuple):
                tipo = obj[1]
                widget = obj[0]
                if tipo == "text":
                    data_dict[clave] = widget.get("1.0", "end-1c").strip()
                elif tipo == "list":
                    elementos = [item.strip() for item in widget.get().split(",") if item.strip()]
                    data_dict[clave] = elementos

            elif isinstance(obj, dict):
                sub_dict = {}
                for sub_k, sub_ent in obj.items():
                    val = sub_ent.get().strip()
                    if val == "":
                        sub_dict[sub_k] = None
                    elif val.isdigit():
                        sub_dict[sub_k] = int(val)
                    else:
                        try:
                            sub_dict[sub_k] = float(val)
                        except ValueError:
                            sub_dict[sub_k] = val
                data_dict[clave] = sub_dict

        # Parsear Redes
        redes_dict = {}
        for _, (ent_plat, ent_val) in self.redes_entries.items():
            plat = ent_plat.get().strip()
            val = ent_val.get().strip()
            if plat:
                redes_dict[plat] = val

        data_dict["redes"] = redes_dict

        # Validación obligatoria del discriminador de Discord
        discriminador_val = data_dict.get("discriminador_discord")
        if not discriminador_val or str(discriminador_val).strip() == "":
            messagebox.showerror("Error de validación", "El campo 'Discriminador Discord' es obligatorio para guardar el usuario.")
            return

        try:
            if self.modo_creacion:
                # Insertar nuevo documento con la estructura completa
                usuarios_info.insert_one(data_dict)
                messagebox.showinfo("Éxito", "Usuario nuevo creado correctamente.")
                self.modo_creacion = False
            else:
                # Actualizar existente
                usuarios_info.update_one(
                    {"_id": ObjectId(self.usuario_actual_id)},
                    {"$set": data_dict}
                )
                messagebox.showinfo("Éxito", "Usuario guardado correctamente.")

            self.cargar_lista_usuarios()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar en la base de datos: {e}")

if __name__ == "__main__":
    app = PanelUsuariosTkinter()
    app.mainloop()