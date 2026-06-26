import customtkinter as ctk
from tkinter import filedialog, messagebox, Canvas

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class DisociadorView(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Anonimización y Numeración Electoral 2026")
        self.geometry("1200x800")

        # --- Variables locales para evitar recolección de basura ---
        self.tk_img = None

        # --- Layout Principal ---
        self.grid_columnconfigure(0, weight=0, minsize=320) # Ancho fijo para el menú izquierdo
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # === PANEL IZQUIERDO ===
        self.panel_izq = ctk.CTkScrollableFrame(self, corner_radius=0)
        self.panel_izq.grid(row=0, column=0, sticky="nsew")
        
        # --- Botones del Menú de Navegación Principal (Navy Blue) ---
        # Colores Navy Blue premium
        self.color_navy_normal = "#1A365D"
        self.color_navy_hover = "#2A4D7C"
        self.color_navy_active = "#0F203D"

        self.btn_menu_disociador = ctk.CTkButton(
            self.panel_izq, 
            text="Disociador", 
            fg_color=self.color_navy_normal, 
            hover_color=self.color_navy_hover, 
            text_color="white",
            font=("Arial", 14, "bold"),
            height=45
        )
        self.btn_menu_disociador.pack(pady=(20, 5), padx=20, fill="x")

        self.btn_menu_numeracion = ctk.CTkButton(
            self.panel_izq, 
            text="Unir y enumerar PDF", 
            fg_color=self.color_navy_normal, 
            hover_color=self.color_navy_hover, 
            text_color="white",
            font=("Arial", 14, "bold"),
            height=45
        )
        self.btn_menu_numeracion.pack(pady=5, padx=20, fill="x")

        self.btn_menu_toolbox = ctk.CTkButton(
            self.panel_izq, 
            text="Toolbox", 
            fg_color=self.color_navy_normal, 
            hover_color=self.color_navy_hover, 
            text_color="white",
            font=("Arial", 14, "bold"),
            height=45
        )
        self.btn_menu_toolbox.pack(pady=5, padx=20, fill="x")

        # Separador superior
        ctk.CTkFrame(self.panel_izq, height=2, fg_color="gray30").pack(fill="x", padx=20, pady=10)

        # --- CONTENEDORES DE CONTROLES (INTERCAMBIABLES) ---

        # 1. Contenedor del Disociador (Anonimización)
        self.frame_controles_disociador = ctk.CTkFrame(self.panel_izq, fg_color="transparent")
        
        ctk.CTkLabel(self.frame_controles_disociador, text="CONTROL DE EDICIÓN", font=("Arial", 16, "bold")).pack(pady=(5,10))
        
        # --- Selector de Formato ---
        self.frame_formato = ctk.CTkFrame(self.frame_controles_disociador, fg_color="transparent")
        self.frame_formato.pack(pady=5, padx=20, fill="x")
        ctk.CTkLabel(self.frame_formato, text="Formato de Documento:", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=2)
        
        self.formato_var = ctk.StringVar(value="Estándar / General")
        self.dropdown_formato = ctk.CTkOptionMenu(
            self.frame_formato, 
            values=["Estándar / General", "Lista 1995", "Lista 2000"],
            variable=self.formato_var,
            fg_color=self.color_navy_normal,
            button_color=self.color_navy_hover,
            button_hover_color=self.color_navy_active
        )
        self.dropdown_formato.pack(fill="x", padx=10, pady=5)
        
        # Separador superior
        ctk.CTkFrame(self.frame_controles_disociador, height=2, fg_color="gray30").pack(fill="x", padx=20, pady=5)
        
        self.btn_cargar = ctk.CTkButton(self.frame_controles_disociador, text="1. Cargar Archivo", text_color="white")
        self.btn_cargar.pack(pady=10, padx=20, fill="x")

        self.frame_modo = ctk.CTkFrame(self.frame_controles_disociador)
        self.frame_modo.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(self.frame_modo, text="Herramienta:", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        self.modo_var = ctk.StringVar(value="auto")
        self.radio_auto = ctk.CTkRadioButton(self.frame_modo, text="Automático (Celda)", variable=self.modo_var, value="auto")
        self.radio_auto.pack(anchor="w", padx=10, pady=5)
        self.radio_manual = ctk.CTkRadioButton(self.frame_modo, text="Manual (Selección por celda)", variable=self.modo_var, value="manual")
        self.radio_manual.pack(anchor="w", padx=10, pady=5)
        self.radio_borrador = ctk.CTkRadioButton(self.frame_modo, text="Selección libre", variable=self.modo_var, value="borrador")
        self.radio_borrador.pack(anchor="w", padx=10, pady=5)

        self.frame_dinamico = ctk.CTkFrame(self.frame_controles_disociador, height=70, fg_color="transparent")
        self.frame_dinamico.pack(pady=5, padx=20, fill="x")
        self.frame_dinamico.pack_propagate(False) 
        
        self.lbl_instruccion = ctk.CTkLabel(self.frame_dinamico, text="", wraplength=230)
        self.entry_celdas = ctk.CTkEntry(self.frame_dinamico, placeholder_text="Ej: 1, 4, 5")

        ctk.CTkFrame(self.frame_controles_disociador, height=2, fg_color="gray30").pack(fill="x", padx=20, pady=5)

        self.btn_procesar = ctk.CTkButton(self.frame_controles_disociador, text="⚡ PROCESAR", fg_color="green", hover_color="darkgreen", text_color="white", text_color_disabled="white", state="disabled")
        self.btn_procesar.pack(pady=10, padx=20, fill="x")

        self.btn_aplicar = ctk.CTkButton(self.frame_controles_disociador, text="📌 FIJAR CAMBIOS", fg_color="#b35900", hover_color="#8c4600", text_color="white", text_color_disabled="white", state="disabled")
        self.btn_aplicar.pack(pady=10, padx=20, fill="x")

        self.btn_deshacer = ctk.CTkButton(self.frame_controles_disociador, text="↩️ DESHACER ÚLTIMO PASO", fg_color="#555555", hover_color="#333333", text_color="white", text_color_disabled="white", state="disabled")
        self.btn_deshacer.pack(pady=10, padx=20, fill="x")

        self.btn_descargar = ctk.CTkButton(self.frame_controles_disociador, text="💾 GUARDAR PDF FINAL", fg_color="#3498db", hover_color="#2980b9", text_color="white", text_color_disabled="white", state="disabled")
        self.btn_descargar.pack(pady=10, padx=20, fill="x")
        
        self.lbl_estado = ctk.CTkLabel(self.frame_controles_disociador, text="Esperando archivo...", text_color="gray", wraplength=250)
        self.lbl_estado.pack(side="bottom", pady=20)


        # 2. Contenedor de Unir y Enumerar PDF
        self.frame_controles_numeracion = ctk.CTkFrame(self.panel_izq, fg_color="transparent")
        
        ctk.CTkLabel(self.frame_controles_numeracion, text="UNIR Y ENUMERAR PDF", font=("Arial", 16, "bold")).pack(pady=(5,10))
        
        self.btn_cargar_numeracion = ctk.CTkButton(self.frame_controles_numeracion, text="1. Cargar PDF(s)", text_color="white")
        self.btn_cargar_numeracion.pack(pady=10, padx=20, fill="x")

        ctk.CTkFrame(self.frame_controles_numeracion, height=2, fg_color="gray30").pack(fill="x", padx=20, pady=5)

        self.btn_enumerar = ctk.CTkButton(
            self.frame_controles_numeracion, 
            text="Enumerar Single PDF", 
            fg_color="green", 
            hover_color="darkgreen", 
            text_color="white", 
            text_color_disabled="white", 
            state="disabled"
        )
        self.btn_enumerar.pack(pady=10, padx=20, fill="x")

        self.btn_unir_enumerar = ctk.CTkButton(
            self.frame_controles_numeracion, 
            text="Unir y enumerar PDFs", 
            fg_color="#b35900", 
            hover_color="#8c4600", 
            text_color="white", 
            text_color_disabled="white", 
            state="disabled"
        )
        self.btn_unir_enumerar.pack(pady=10, padx=20, fill="x")

        self.lbl_estado_numeracion = ctk.CTkLabel(self.frame_controles_numeracion, text="Esperando archivos...", text_color="gray", wraplength=250)
        self.lbl_estado_numeracion.pack(side="bottom", pady=20)


        # 3. Contenedor del Toolbox
        self.frame_controles_toolbox = ctk.CTkFrame(self.panel_izq, fg_color="transparent")
        
        ctk.CTkLabel(self.frame_controles_toolbox, text="TOOLBOX", font=("Arial", 16, "bold")).pack(pady=(5,10))
        ctk.CTkLabel(self.frame_controles_toolbox, text="Herramientas adicionales en construcción...", text_color="gray", wraplength=250).pack(pady=20)


        # === PANEL DERECHO ===
        self.frame_der = ctk.CTkFrame(self, corner_radius=0)
        self.frame_der.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_der.grid_rowconfigure(0, weight=0)
        self.frame_der.grid_rowconfigure(1, weight=1)
        self.frame_der.grid_columnconfigure(0, weight=1)

        self.lbl_titulo_preview = ctk.CTkLabel(self.frame_der, text="Vista Previa Interactiva")
        self.lbl_titulo_preview.grid(row=0, column=0, pady=(5,0))
        
        self.canvas = Canvas(self.frame_der, bg="#2b2b2b", highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew")

        # Activar el panel del Disociador al inicio por defecto
        self.mostrar_panel("disociador")

    def bind_controller(self, controller):
        """Conecta las interacciones del usuario con las funciones del controlador."""
        # Botones de navegación principal
        self.btn_menu_disociador.configure(command=lambda: controller.al_cambiar_panel("disociador"))
        self.btn_menu_numeracion.configure(command=lambda: controller.al_cambiar_panel("numeracion"))
        self.btn_menu_toolbox.configure(command=lambda: controller.al_cambiar_panel("toolbox"))

        # Comandos de Botones del Disociador
        self.btn_cargar.configure(command=controller.al_cargar_archivo)
        self.radio_auto.configure(command=controller.al_cambiar_modo)
        self.radio_manual.configure(command=controller.al_cambiar_modo)
        self.radio_borrador.configure(command=controller.al_cambiar_modo)
        
        self.btn_procesar.configure(command=controller.al_procesar)
        self.btn_aplicar.configure(command=controller.al_aplicar_cambios)
        self.btn_deshacer.configure(command=controller.al_deshacer)
        self.btn_descargar.configure(command=controller.al_guardar)

        # Comandos de Botones de Unir/Enumerar
        self.btn_cargar_numeracion.configure(command=controller.al_cargar_archivos_numeracion)
        self.btn_enumerar.configure(command=controller.al_ejecutar_enumerar)
        self.btn_unir_enumerar.configure(command=controller.al_ejecutar_unir_enumerar)

        # Eventos sobre el Canvas
        self.canvas.bind("<ButtonPress-1>", controller.on_mouse_down)
        self.canvas.bind("<B1-Motion>", controller.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", controller.on_mouse_up)
        
        self.canvas.bind("<MouseWheel>", controller.on_zoom)
        self.canvas.bind("<Button-4>", controller.on_zoom)
        self.canvas.bind("<Button-5>", controller.on_zoom)
        
        self.canvas.bind("<ButtonPress-3>", controller.start_pan)
        self.canvas.bind("<B3-Motion>", controller.do_pan)

    # --- Navegación entre Paneles ---
    def mostrar_panel(self, panel_nombre):
        """Alterna la visibilidad de los controles según la opción seleccionada."""
        if panel_nombre == "disociador":
            self.frame_controles_numeracion.pack_forget()
            self.frame_controles_toolbox.pack_forget()
            self.frame_controles_disociador.pack(fill="both", expand=True)
            self.btn_menu_disociador.configure(fg_color=self.color_navy_active)
            self.btn_menu_numeracion.configure(fg_color=self.color_navy_normal)
            self.btn_menu_toolbox.configure(fg_color=self.color_navy_normal)
            self.actualizar_modo_ui(self.get_modo())
        elif panel_nombre == "numeracion":
            self.frame_controles_disociador.pack_forget()
            self.frame_controles_toolbox.pack_forget()
            self.frame_controles_numeracion.pack(fill="both", expand=True)
            self.btn_menu_disociador.configure(fg_color=self.color_navy_normal)
            self.btn_menu_numeracion.configure(fg_color=self.color_navy_active)
            self.btn_menu_toolbox.configure(fg_color=self.color_navy_normal)
            # Quitar cursor especial de dibujo en el canvas
            self.canvas.configure(cursor="")
        elif panel_nombre == "toolbox":
            self.frame_controles_disociador.pack_forget()
            self.frame_controles_numeracion.pack_forget()
            self.frame_controles_toolbox.pack(fill="both", expand=True)
            self.btn_menu_disociador.configure(fg_color=self.color_navy_normal)
            self.btn_menu_numeracion.configure(fg_color=self.color_navy_normal)
            self.btn_menu_toolbox.configure(fg_color=self.color_navy_active)
            # Quitar cursor especial de dibujo en el canvas
            self.canvas.configure(cursor="")

    # --- Métodos de Consulta ---
    def get_modo(self):
        """Obtiene el modo de herramienta actual."""
        return self.modo_var.get()

    def get_formato(self):
        """Obtiene el formato de documento seleccionado."""
        return self.formato_var.get()

    def get_celdas_entry(self):
        """Obtiene el texto del campo de entrada de celdas."""
        return self.entry_celdas.get()

    # --- Métodos de Actualización Visual (Disociador) ---
    def actualizar_modo_ui(self, modo):
        """Cambia el texto explicativo y widgets según el modo seleccionado."""
        self.lbl_instruccion.pack_forget()
        self.entry_celdas.pack_forget() 

        if modo == "auto":
            self.lbl_instruccion.configure(text="Celdas a Mantener (ej: 1, 4):", text_color="white")
            self.lbl_instruccion.pack(anchor="w")
            self.entry_celdas.pack(fill="x", pady=(2, 0))
            self.canvas.configure(cursor="")
            
        elif modo == "manual":
            self.lbl_instruccion.configure(text="👉 Dibuja VARIOS recuadros ROJOS para SALVAR", text_color="yellow")
            self.lbl_instruccion.pack(pady=10)
            self.canvas.configure(cursor="crosshair")
            
        elif modo == "borrador":
            self.lbl_instruccion.configure(text="🔵 Dibuja VARIOS recuadros AZULES para BORRAR", text_color="#3498db")
            self.lbl_instruccion.pack(pady=10)
            self.canvas.configure(cursor="crosshair")

    def mostrar_imagen(self, tk_img, cw, ch, pan_x, pan_y):
        """Dibuja la imagen PhotoImage en el canvas con el paneo correspondiente."""
        self.limpiar_canvas()
        self.tk_img = tk_img
        self.canvas.create_image(cw // 2 + pan_x, ch // 2 + pan_y, image=self.tk_img, anchor="center")

    def limpiar_canvas(self):
        """Limpia todo el contenido del canvas."""
        self.canvas.delete("all")
        self.tk_img = None

    def canvas_size(self):
        """Devuelve el tamaño del canvas actual (ancho, alto)."""
        self.canvas.update_idletasks()
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 100: cw = 800
        if ch < 100: ch = 600
        return cw, ch

    def dibujar_rectangulo_temporal(self, x1, y1, x2, y2, color):
        """Dibuja un rectángulo temporal en el canvas y devuelve su ID."""
        return self.canvas.create_rectangle(x1, y1, x2, y2, outline=color, width=3)

    def actualizar_rectangulo_temporal(self, rect_id, x1, y1, x2, y2):
        """Actualiza las coordenadas de un rectángulo existente en el canvas."""
        self.canvas.coords(rect_id, x1, y1, x2, y2)

    def eliminar_objeto_canvas(self, obj_id):
        """Elimina un objeto específico del canvas."""
        self.canvas.delete(obj_id)

    def actualizar_estado(self, texto, color="white"):
        """Actualiza el texto del label de estado en la parte inferior izquierda."""
        self.lbl_estado.configure(text=texto, text_color=color)

    def actualizar_titulo_preview(self, texto):
        """Actualiza la etiqueta de título de la vista previa."""
        self.lbl_titulo_preview.configure(text=texto)

    def set_btn_state(self, btn_name, state):
        """Cambia el estado de un botón (normal / disabled)."""
        # Buscar en ambos contenedores de botones
        btn = getattr(self, btn_name, None)
        if btn:
            btn.configure(state=state)

    # --- Métodos de Actualización Visual (Numeración) ---
    def actualizar_estado_numeracion(self, texto, color="white"):
        """Actualiza el texto del label de estado de la sección de numeración."""
        self.lbl_estado_numeracion.configure(text=texto, text_color=color)

    # --- Diálogos Modales ---
    def preguntar_archivo_entrada(self):
        return filedialog.askopenfilename(filetypes=[("Documentos", "*.pdf *.jpg *.png *.bmp")])

    def preguntar_archivos_entrada(self):
        """Muestra un diálogo para seleccionar múltiples PDFs."""
        return filedialog.askopenfilenames(filetypes=[("Archivos PDF", "*.pdf")])

    def preguntar_archivo_salida(self, base_name):
        return filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=f"{base_name}_ANONIMIZADO.pdf",
            filetypes=[("PDF Document", "*.pdf"), ("Imagen JPG", "*.jpg")]
        )

    def preguntar_archivo_salida_numerado(self, default_name):
        """Muestra un diálogo de guardado específico para el PDF numerado."""
        return filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF Document", "*.pdf")]
        )

    def mostrar_error(self, titulo, mensaje):
        messagebox.showerror(titulo, mensaje)

    def mostrar_advertencia(self, titulo, mensaje):
        messagebox.showwarning(titulo, mensaje)

    def mostrar_informacion(self, titulo, mensaje):
        messagebox.showinfo(titulo, mensaje)
