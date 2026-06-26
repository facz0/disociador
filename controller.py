import os
from PIL import Image, ImageTk

class DisociadorController:
    def __init__(self, model, view):
        self.model = model
        self.view = view

        # --- Variables de control e interacción transitorias de la vista ---
        self.activo_panel = "disociador"  # Paneles: "disociador" o "numeracion"
        self.start_x = None
        self.start_y = None
        self.rect_ids = []
        self.scale_factor = 1.0
        self.img_pil_mostrada_size = (0, 0)
        self.pan_start_x = 0
        self.pan_start_y = 0

        # Vincular callbacks a la vista
        self.view.bind_controller(self)

    def al_cambiar_panel(self, panel_nombre):
        """Maneja el cambio de pestaña principal en la UI."""
        self.activo_panel = panel_nombre
        self.view.mostrar_panel(panel_nombre)
        
        # Sincronizar el canvas según el panel activo
        if panel_nombre == "disociador":
            if self.model.img_cv2_original is not None:
                self.refrescar_vista_imagen()
            else:
                self.view.limpiar_canvas()
                self.view.actualizar_titulo_preview("Vista Previa Interactiva")
        elif panel_nombre == "numeracion":
            if self.model.rutas_pdf_cargados:
                self.refrescar_vista_imagen_numeracion()
            else:
                self.view.limpiar_canvas()
                self.view.actualizar_titulo_preview("Vista Previa de Documentos")
        elif panel_nombre == "toolbox":
            self.view.limpiar_canvas()
            self.view.actualizar_titulo_preview("Toolbox - Vista Previa")

    def al_cargar_archivo(self):
        """Manejador para la carga de archivos del Disociador (Pestaña Disociador)."""
        if self.activo_panel != "disociador":
            return
            
        path = self.view.preguntar_archivo_entrada()
        if not path:
            return
        
        try:
            self.model.cargar_documento(path)
            self.view.actualizar_estado(f"Cargado: {os.path.basename(path)}")
            self.refrescar_vista_imagen()
            
            # Resetear estados de botones del disociador
            self.view.set_btn_state("btn_procesar", "normal")
            self.view.set_btn_state("btn_aplicar", "disabled")
            self.view.set_btn_state("btn_deshacer", "disabled")
            self.view.set_btn_state("btn_descargar", "disabled")
            
            # Sincronizar el modo UI inicial
            self.al_cambiar_modo()
        except Exception as e:
            self.view.mostrar_error("Error", str(e))

    def al_cambiar_modo(self):
        """Manejador del cambio de herramienta/modo de selección en disociación."""
        if self.activo_panel != "disociador":
            return

        # Auto-Fijar: Si cambia de herramienta y había cambios sin guardar, fijar cambios primero
        if self.model.img_cv2_procesada is not None:
            self.al_aplicar_cambios()

        modo = self.view.get_modo()
        self.view.actualizar_modo_ui(modo)
        self.limpiar_selecciones_mouse()

    def limpiar_selecciones_mouse(self):
        """Limpia los rectángulos en progreso del canvas y limpia los bboxes del modelo."""
        for rid in self.rect_ids:
            self.view.eliminar_objeto_canvas(rid)
        self.rect_ids.clear()
        self.model.limpiar_bboxes()

    def refrescar_vista_imagen(self):
        """Actualiza la imagen mostrada calculando zoom, paneo y factor de escala (Disociador)."""
        if self.activo_panel != "disociador":
            return
            
        img_actual = self.model.img_cv2_procesada if self.model.img_cv2_procesada is not None else self.model.img_cv2_original
        if img_actual is None:
            return

        img_pil = self.model.cv2_to_pil(img_actual)
        cw, ch = self.view.canvas_size()
        iw, ih = img_pil.size
        
        # Escala base adaptativa + zoom
        base_scale = min(cw / iw, ch / ih)
        self.scale_factor = base_scale * self.model.zoom_factor
        
        new_w, new_h = int(iw * self.scale_factor), int(ih * self.scale_factor)
        
        # Límite de seguridad
        if new_w < 50 or new_h < 50 or new_w > 15000 or new_h > 15000:
            return

        img_pil_mostrada = img_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
        self.img_pil_mostrada_size = img_pil_mostrada.size
        
        tk_img = ImageTk.PhotoImage(img_pil_mostrada)
        self.view.mostrar_imagen(tk_img, cw, ch, self.model.pan_x, self.model.pan_y)

    # ====================================================================================
    #  Acciones y flujo para el módulo de Unir y Enumerar PDF
    # ====================================================================================

    def al_cargar_archivos_numeracion(self):
        """Manejador para la carga de archivos PDF en la pestaña de unión/numeración."""
        rutas = self.view.preguntar_archivos_entrada()
        if not rutas:
            return
            
        self.model.registrar_pdfs(rutas)
        
        # Crear texto de estado listando los archivos
        lista_nombres = [f"• {os.path.basename(r)}" for r in rutas]
        texto_estado = f"Cargados {len(rutas)} archivo(s):\n" + "\n".join(lista_nombres)
        self.view.actualizar_estado_numeracion(texto_estado)
        
        # Configurar botones en función de la cantidad de archivos
        if len(rutas) == 1:
            self.view.set_btn_state("btn_enumerar", "normal")
            self.view.set_btn_state("btn_unir_enumerar", "disabled")
        elif len(rutas) > 1:
            self.view.set_btn_state("btn_enumerar", "disabled")
            self.view.set_btn_state("btn_unir_enumerar", "normal")
        else:
            self.view.set_btn_state("btn_enumerar", "disabled")
            self.view.set_btn_state("btn_unir_enumerar", "disabled")
            
        # Refrescar la vista previa del primer PDF
        self.refrescar_vista_imagen_numeracion()

    def refrescar_vista_imagen_numeracion(self):
        """Muestra en el canvas la primera página del primer PDF cargado como vista previa."""
        if not self.model.rutas_pdf_cargados:
            return
            
        ruta_pdf = self.model.rutas_pdf_cargados[0]
        try:
            # Obtener vista previa de primera página (renderizada a 150 DPI)
            img_pil = self.model.obtener_vista_previa_pdf(ruta_pdf, dpi=150)
            cw, ch = self.view.canvas_size()
            iw, ih = img_pil.size
            
            base_scale = min(cw / iw, ch / ih)
            new_w, new_h = int(iw * base_scale), int(ih * base_scale)
            
            if 50 <= new_w <= 15000 and 50 <= new_h <= 15000:
                img_pil_mostrada = img_pil.resize((new_w, new_h), Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(img_pil_mostrada)
                self.view.mostrar_imagen(tk_img, cw, ch, 0, 0)
                self.view.actualizar_titulo_preview(f"Vista previa: {os.path.basename(ruta_pdf)} (Pág 1)")
        except Exception as e:
            self.view.mostrar_error("Error de vista previa", str(e))

    def al_ejecutar_enumerar(self):
        """Ejecuta el flujo para numerar un único PDF cargado."""
        if not self.model.rutas_pdf_cargados:
            return
            
        ruta_entrada = self.model.rutas_pdf_cargados[0]
        base_name = os.path.splitext(os.path.basename(ruta_entrada))[0]
        
        ruta_salida = self.view.preguntar_archivo_salida_numerado(f"{base_name}_NUMERADO.pdf")
        if not ruta_salida:
            return
            
        try:
            self.model.enumerar_un_solo_pdf(ruta_salida)
            self.view.mostrar_informacion("Éxito", "El archivo PDF ha sido enumerado y guardado correctamente.")
        except Exception as e:
            self.view.mostrar_error("Error", f"No se pudo completar la numeración: {e}")

    def al_ejecutar_unir_enumerar(self):
        """Ejecuta el flujo para fusionar múltiples PDFs y enumerarlos de forma correlativa."""
        if len(self.model.rutas_pdf_cargados) < 2:
            return
            
        ruta_salida = self.view.preguntar_archivo_salida_numerado("PDF_UNIDO_Y_NUMERADO.pdf")
        if not ruta_salida:
            return
            
        try:
            self.model.unir_y_enumerar_multiples_pdfs(ruta_salida)
            self.view.mostrar_informacion("Éxito", "Los archivos PDF han sido unidos y enumerados correctamente.")
        except Exception as e:
            self.view.mostrar_error("Error", f"No se pudo completar la fusión y numeración: {e}")

    # --- Gestión de Eventos del Ratón (Limitados al panel del Disociador) ---
    def on_mouse_down(self, event):
        if self.activo_panel != "disociador":
            return
        modo = self.view.get_modo()
        if modo == "auto" or self.model.img_cv2_original is None:
            return
            
        self.start_x = event.x
        self.start_y = event.y
        color_dibujo = "blue" if modo == "borrador" else "red" 
        
        new_rect = self.view.dibujar_rectangulo_temporal(self.start_x, self.start_y, self.start_x, self.start_y, color_dibujo)
        self.rect_ids.append(new_rect)

    def on_mouse_drag(self, event):
        if self.activo_panel != "disociador" or not self.rect_ids:
            return
        self.view.actualizar_rectangulo_temporal(self.rect_ids[-1], self.start_x, self.start_y, event.x, event.y)

    def on_mouse_up(self, event):
        if self.activo_panel != "disociador" or not self.rect_ids:
            return
        # Descartar clicks muy pequeños accidentales
        if abs(event.x - self.start_x) < 5 or abs(event.y - self.start_y) < 5:
            self.view.eliminar_objeto_canvas(self.rect_ids.pop())
            return

        cw, ch = self.view.canvas_size()
        iw_shown, ih_shown = self.img_pil_mostrada_size
        
        # Offset teniendo en cuenta el centrado y el paneo
        offset_x = (cw - iw_shown) // 2 + self.model.pan_x
        offset_y = (ch - ih_shown) // 2 + self.model.pan_y
        
        # Conversión de coordenadas de la vista a las coordenadas reales de la imagen OpenCV
        real_x1 = int((min(self.start_x, event.x) - offset_x) / self.scale_factor)
        real_y1 = int((min(self.start_y, event.y) - offset_y) / self.scale_factor)
        real_x2 = int((max(self.start_x, event.x) - offset_x) / self.scale_factor)
        real_y2 = int((max(self.start_y, event.y) - offset_y) / self.scale_factor)
        
        self.model.agregar_bbox(real_x1, real_y1, real_x2, real_y2)

    def on_zoom(self, event):
        if self.activo_panel != "disociador" or self.model.img_cv2_original is None:
            return
        
        # Soporte multiplataforma para zoom
        if hasattr(event, 'delta') and event.delta != 0:
            if event.delta > 0:
                self.model.zoom_factor *= 1.25
            else:
                self.model.zoom_factor /= 1.25
        elif hasattr(event, 'num'):
            if event.num == 4:
                self.model.zoom_factor *= 1.25
            elif event.num == 5:
                self.model.zoom_factor /= 1.25

        # Límite del zoom (máximo x10, mínimo x0.2)
        self.model.zoom_factor = max(0.2, min(self.model.zoom_factor, 10.0))
        self.refrescar_vista_imagen()

    def start_pan(self, event):
        if self.activo_panel != "disociador":
            return
        self.pan_start_x = event.x
        self.pan_start_y = event.y

    def do_pan(self, event):
        if self.activo_panel != "disociador" or self.model.img_cv2_original is None:
            return
            
        dx = event.x - self.pan_start_x
        dy = event.y - self.pan_start_y
        
        self.model.pan_x += dx
        self.model.pan_y += dy
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        
        self.refrescar_vista_imagen()

    # --- Acciones / Procesamiento de Datos (Disociador) ---
    def al_procesar(self):
        """Manejador para el procesamiento según la herramienta actual."""
        if self.model.img_cv2_original is None:
            return
            
        modo = self.view.get_modo()
        formato = self.view.get_formato() # Novedad: Obtener formato
        
        try:
            if modo == "auto":
                texto_celdas = self.view.get_celdas_entry()
                if not texto_celdas:
                    self.view.mostrar_advertencia("!", "Escribe al menos una celda (ej: 1, 4)")
                    return
                self.model.procesar_automatico(texto_celdas, formato)
            
            elif modo == "manual":
                if not self.model.bboxes_reales:
                    self.view.mostrar_advertencia("!", "Dibuja al menos un recuadro primero.")
                    return
                self.model.procesar_manual(formato)
            
            elif modo == "borrador":
                if not self.model.bboxes_reales:
                    self.view.mostrar_advertencia("!", "Dibuja al menos un recuadro primero.")
                    return
                self.model.procesar_borrador()

            self.refrescar_vista_imagen()
            
            self.view.set_btn_state("btn_aplicar", "normal")
            self.view.set_btn_state("btn_descargar", "normal")
            self.view.actualizar_titulo_preview("Vista Previa (No guardada aún)")
        except Exception as e:
            self.view.mostrar_error("Error", str(e))

    def al_aplicar_cambios(self):
        """Fija los cambios aplicados en la sesión actual."""
        if self.model.img_cv2_procesada is None:
            return
            
        if self.model.fijar_cambios():
            self.view.set_btn_state("btn_deshacer", "normal")
            self.refrescar_vista_imagen()
            self.view.set_btn_state("btn_aplicar", "disabled")
            self.view.actualizar_titulo_preview("Cambios Fijados.")

    def al_deshacer(self):
        """Revierte el último cambio fijado."""
        if self.model.deshacer():
            self.refrescar_vista_imagen()
            self.view.actualizar_titulo_preview("Paso deshecho. Imagen restaurada.")
            self.view.set_btn_state("btn_aplicar", "disabled")
            
            if len(self.model.historial) == 0:
                self.view.set_btn_state("btn_deshacer", "disabled")

    def al_guardar(self):
        """Guarda la imagen procesada o el estado original en formato PDF o JPG (Disociador)."""
        img_final = self.model.img_cv2_procesada if self.model.img_cv2_procesada is not None else self.model.img_cv2_original
        if img_final is None:
            return

        base = os.path.splitext(os.path.basename(self.model.ruta_archivo_actual))[0]
        path = self.view.preguntar_archivo_salida(base)
        
        if path:
            try:
                img_pil = self.model.cv2_to_pil(img_final)
                if path.lower().endswith(".pdf"):
                    img_pil.save(path, "PDF", resolution=300.0)
                else:
                    img_pil.save(path, quality=100, subsampling=0)
                self.view.mostrar_informacion("Éxito", "Archivo guardado correctamente.")
            except Exception as e:
                self.view.mostrar_error("Error al guardar", str(e))
