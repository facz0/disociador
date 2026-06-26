import os
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image

class DisociadorModel:
    def __init__(self):
        # --- Estado del Disociador ---
        self.ruta_archivo_actual = None
        self.img_cv2_original = None     
        self.img_cv2_procesada = None    
        self.historial = [] 
        self.bboxes_reales = [] 
        self.zoom_factor = 1.0
        self.pan_x = 0
        self.pan_y = 0

        # --- Estado del Fusionador / Numerador ---
        self.rutas_pdf_cargados = []

    def cargar_documento(self, ruta_archivo):
        """Carga el documento e inicializa el estado del modelo para disociación."""
        self.img_cv2_original = self.cargar_archivo_como_cv2(ruta_archivo)
        self.ruta_archivo_actual = ruta_archivo
        self.img_cv2_procesada = None 
        self.historial = [] 
        self.bboxes_reales = []
        self.zoom_factor = 1.0
        self.pan_x = 0
        self.pan_y = 0

    def procesar_automatico(self, string_celdas, formato="Estándar / General"):
        """Aplica censura automática basada en índices de celdas."""
        if self.img_cv2_original is None:
            raise Exception("No hay imagen cargada.")
        img_trabajo = self.img_cv2_original.copy()
        
        if formato == "Lista 1995":
            self.img_cv2_procesada = self.aplicar_censura_automatica_1995(img_trabajo, string_celdas)
        elif formato == "Lista 2000":
            self.img_cv2_procesada = self.aplicar_censura_automatica_2000(img_trabajo, string_celdas)
        else:
            self.img_cv2_procesada = self.aplicar_censura_automatica(img_trabajo, string_celdas)
            
        return self.img_cv2_procesada

    def procesar_manual(self, formato="Estándar / General"):
        """Aplica censura manual usando bboxes reales dibujados por el usuario."""
        if self.img_cv2_original is None:
            raise Exception("No hay imagen cargada.")
        if not self.bboxes_reales:
            raise Exception("Dibuja al menos un recuadro primero.")
        img_trabajo = self.img_cv2_original.copy()
        
        if formato == "Lista 1995":
            self.img_cv2_procesada = self.aplicar_censura_manual_1995(img_trabajo, self.bboxes_reales)
        elif formato == "Lista 2000":
            self.img_cv2_procesada = self.aplicar_censura_manual_2000(img_trabajo, self.bboxes_reales)
        else:
            self.img_cv2_procesada = self.aplicar_censura_manual(img_trabajo, self.bboxes_reales)
            
        return self.img_cv2_procesada

    def procesar_borrador(self):
        """Aplica borrado manual usando bboxes reales dibujados por el usuario."""
        if self.img_cv2_original is None:
            raise Exception("No hay imagen cargada.")
        if not self.bboxes_reales:
            raise Exception("Dibuja al menos un recuadro primero.")
        img_trabajo = self.img_cv2_original.copy()
        self.img_cv2_procesada = self.aplicar_borrado_manual(img_trabajo, self.bboxes_reales)
        return self.img_cv2_procesada

    def fijar_cambios(self):
        """Fija los cambios actuales guardando el estado anterior en el historial."""
        if self.img_cv2_procesada is None:
            return False
        self.historial.append(self.img_cv2_original.copy())
        self.img_cv2_original = self.img_cv2_procesada.copy() 
        self.img_cv2_procesada = None 
        self.bboxes_reales = []
        return True

    def deshacer(self):
        """Revierte al último cambio fijado si existe historial."""
        if not self.historial: 
            return False
        self.img_cv2_original = self.historial.pop()
        self.img_cv2_procesada = None 
        self.bboxes_reales = []
        return True

    def limpiar_bboxes(self):
        """Limpia los bounding boxes reales acumulados."""
        self.bboxes_reales.clear()

    def agregar_bbox(self, x1, y1, x2, y2):
        """Agrega un bounding box a la lista de bboxes reales."""
        self.bboxes_reales.append((x1, y1, x2, y2))

    # ====================================================================================
    #  Lógica de Negocio: Unir y Enumerar PDFs
    # ====================================================================================

    def registrar_pdfs(self, rutas):
        """Registra la lista de archivos PDF cargados en memoria."""
        self.rutas_pdf_cargados = list(rutas)

    def limpiar_pdfs_cargados(self):
        """Limpia la lista de PDFs registrados."""
        self.rutas_pdf_cargados = []

    def obtener_vista_previa_pdf(self, ruta_pdf, dpi=150):
        """Genera una imagen PIL de la primera página del PDF para vista previa."""
        try:
            doc = fitz.open(ruta_pdf)
            page = doc.load_page(0)
            zoom = dpi / 72
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).copy()
            img_cv2 = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
            doc.close()
            return self.cv2_to_pil(img_cv2)
        except Exception as e:
            raise Exception(f"No se pudo renderizar la vista previa del PDF: {e}")

    def numero_a_letras(self, n):
        """Convierte un número entero a su representación en palabras en español (minúsculas)."""
        if n == 0:
            return "cero"
        
        unidades = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve"]
        decenas = ["", "diez", "veinte", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
        especiales = {
            11: "once", 12: "doce", 13: "trece", 14: "catorce", 15: "quince",
            16: "dieciséis", 17: "diecisiete", 18: "dieciocho", 19: "diecinueve",
            21: "veintiuno", 22: "veintidós", 23: "veintitrés", 24: "veinticuatro", 25: "veinticinco",
            26: "veintiséis", 27: "veintisiete", 28: "veintiocho", 29: "veintinueve"
        }
        centenas = ["", "cien", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos", "ochocientos", "novecientos"]

        def convert_below_1000(num):
            if num in especiales:
                return especiales[num]
            c = num // 100
            remainder = num % 100
            res = []
            if c > 0:
                if c == 1 and remainder > 0:
                    res.append("ciento")
                else:
                    res.append(centenas[c])
            if remainder > 0:
                if remainder in especiales:
                    res.append(especiales[remainder])
                else:
                    d = remainder // 10
                    u = remainder % 10
                    if d > 0:
                        res.append(decenas[d])
                        if u > 0:
                            res.append("y")
                    if u > 0:
                        res.append(unidades[u])
            return " ".join(res)

        if n < 1000:
            return convert_below_1000(n)
        else:
            m = n // 1000
            remainder = n % 1000
            res = []
            if m == 1:
                res.append("mil")
            else:
                res.append(convert_below_1000(m) + " mil")
            if remainder > 0:
                res.append(convert_below_1000(remainder))
            return " ".join(res)

    def aplicar_numeracion_a_documento(self, doc, start_num=1):
        """Aplica la numeración en la esquina superior derecha de todas las páginas de un documento fitz.Document."""
        num_paginas = len(doc)
        current_num = start_num
        
        # --- Parámetros de Configuración Independientes ---
        # Vertical (Portrait)
        portrait_margin_right = 45
        portrait_margin_top = 1
        portrait_font_size_number = 12
        portrait_font_size_word = 9
        portrait_spacing = 0.1

        # Horizontal (Landscape)
        landscape_margin_right = 10
        landscape_margin_top = 5
        landscape_font_size_number = 12
        landscape_font_size_word = 9
        landscape_spacing = 1
        
        for i in range(num_paginas):
            page = doc[i]
            rect = page.rect
            width = rect.width
            height = rect.height
            rot = page.rotation  # Obtener rotación actual de la página (0, 90, 180, 270)
            
            # Determinar orientación (vertical vs horizontal)
            is_landscape = width > height
            
            if is_landscape:
                margin_right = landscape_margin_right
                margin_top = landscape_margin_top
                font_size_number = landscape_font_size_number
                font_size_word = landscape_font_size_word
                spacing = landscape_spacing
            else:
                margin_right = portrait_margin_right
                margin_top = portrait_margin_top
                font_size_number = portrait_font_size_number
                font_size_word = portrait_font_size_word
                spacing = portrait_spacing
            
            # Texto a insertar
            num_str = f"{current_num:02d}"
            word_str = self.numero_a_letras(current_num)
            
            # Calcular anchos del texto para alineación a la derecha
            num_w = fitz.get_text_length(num_str, fontname="hebo", fontsize=font_size_number)
            word_w = fitz.get_text_length(word_str, fontname="hebo", fontsize=font_size_word)
            
            # Puntos de inserción baseline en el espacio VISUAL
            y_number = margin_top + font_size_number
            y_word = y_number + spacing + font_size_word
            
            visual_num_point = fitz.Point(width - margin_right - num_w, y_number)
            visual_word_point = fitz.Point(width - margin_right - word_w, y_word)
            
            # Transformar del espacio visual al espacio de coordenadas reales del PDF (derrotado)
            num_point = visual_num_point * page.derotation_matrix
            word_point = visual_word_point * page.derotation_matrix
            
            # Escribir en la página aplicando la rotación del texto correspondiente
            page.insert_text(num_point, num_str, fontsize=font_size_number, fontname="hebo", color=(0, 0, 0), rotate=rot)
            page.insert_text(word_point, word_str, fontsize=font_size_word, fontname="hebo", color=(0, 0, 0), rotate=rot)
            
            current_num += 1
            
        return current_num - start_num

    def enumerar_un_solo_pdf(self, ruta_salida):
        """Numeración de un solo PDF cargado."""
        if not self.rutas_pdf_cargados:
            raise Exception("No hay archivos PDF cargados.")
        
        ruta_entrada = self.rutas_pdf_cargados[0]
        doc = fitz.open(ruta_entrada)
        
        self.aplicar_numeracion_a_documento(doc, start_num=1)
        
        doc.save(ruta_salida)
        doc.close()

    def unir_y_enumerar_multiples_pdfs(self, ruta_salida):
        """Fusiona múltiples PDFs cargados y los enumera de forma correlativa."""
        if len(self.rutas_pdf_cargados) < 2:
            raise Exception("Se requieren al menos 2 archivos PDF para unir.")
        
        doc_fusionado = fitz.open()
        
        # Unir documentos
        for ruta in self.rutas_pdf_cargados:
            doc_temp = fitz.open(ruta)
            doc_fusionado.insert_pdf(doc_temp)
            doc_temp.close()
            
        # Enumerar de forma correlativa
        self.aplicar_numeracion_a_documento(doc_fusionado, start_num=1)
        
        doc_fusionado.save(ruta_salida)
        doc_fusionado.close()

    # ====================================================================================
    #  Algoritmos de Procesamiento de Imagen y Visión Artificial (Antes ProcesadorBackend)
    # ====================================================================================

    @staticmethod
    def cargar_archivo_como_cv2(ruta_archivo):
        ext = os.path.splitext(ruta_archivo)[1].lower()
        if ext == '.pdf':
            try:
                doc = fitz.open(ruta_archivo)
                page = doc.load_page(0)
                zoom = 300 / 72  # 300 DPI
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                img_np = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n).copy()
                img_cv2 = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
                doc.close()
                return img_cv2
            except Exception as e:
                raise Exception(f"Error leyendo PDF: {e}")
        elif ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff']:
            try:
                with open(ruta_archivo, "rb") as f:
                    chunk = f.read()
                chunk_arr = np.frombuffer(chunk, dtype=np.uint8)
                img_cv2 = cv2.imdecode(chunk_arr, cv2.IMREAD_COLOR)
                return img_cv2
            except Exception as e:
                 raise Exception(f"No se pudo leer la imagen: {e}")
        else:
            raise Exception("Formato no soportado.")

    @staticmethod
    def detectar_tabla_dinamica(img_cv2):
        gray = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2GRAY)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (int(img_cv2.shape[1] / 30), 1))
        v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, int(img_cv2.shape[0] / 30)))
        det_h = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kernel, iterations=2)
        det_v = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, v_kernel, iterations=2)
        mask_grid = det_h + det_v
        contours, _ = cv2.findContours(mask_grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        tabla_box = None
        max_area = 0
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            area = w * h
            if area > 100000 and w > 500 and h > 500:
                if area > max_area:
                    max_area = area
                    tabla_box = (x, y, w, h)
        return tabla_box

    @staticmethod
    def obtener_coordenadas_celdas(rect_tabla, padding=0):
        x, y, w, h = rect_tabla
        cell_w_bruto = w // 2
        cell_h_bruto = h // 5
        celdas = []
        for row in range(5):
            for col in range(2):
                cx1 = x + col * cell_w_bruto
                cy1 = y + row * cell_h_bruto
                cx2 = cx1 + cell_w_bruto
                cy2 = cy1 + cell_h_bruto
                if padding > 0:
                    if col == 0: cx1 += padding
                    if col == 1: cx2 -= padding
                    if row == 0: cy1 += padding
                    if row == 4: cy2 -= padding
                celdas.append((cx1, cy1, cx2, cy2))
        return celdas

    @staticmethod
    def obtener_sub_bloques_sensibles(x1, y1, x2, y2):
        w, h = x2 - x1, y2 - y1
        return [
            # DNI (Solo número a la izquierda, dejamos el código de barras libre)
            (int(x1), int(y1), int(x1 + w * 0.22), int(y1 + h * 0.18)), 
            # FOTO
            (int(x1), int(y1 + h * 0.25), int(x1 + w * 0.24), int(y2)), 
            # HUELLA
            (int(x1 + w * 0.75), int(y1), int(x2), int(y1 + h * 0.65))  
        ]

    @staticmethod
    def aplicar_censura_automatica(img_cv2, string_celdas):
        rect = DisociadorModel.detectar_tabla_dinamica(img_cv2)
        if not rect: raise Exception("No se detectó tabla.")
        celdas = DisociadorModel.obtener_coordenadas_celdas(rect, padding=8)
        
        try:
            indices_objetivo = [int(x.strip()) - 1 for x in string_celdas.split(',') if x.strip().isdigit()]
        except:
            raise Exception("Formato inválido. Usa números separados por comas (ej: 1, 4)")
            
        if not indices_objetivo: indices_objetivo = [0] 

        img_out = img_cv2.copy()
        for i, (cx1, cy1, cx2, cy2) in enumerate(celdas):
            if i not in indices_objetivo:
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (255, 255, 255), -1)
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (200, 200, 200), 1)
            else:
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (0, 0, 0), 2)
        return img_out

    @staticmethod
    def aplicar_censura_manual(img_cv2, lista_bboxes):
        rect_tabla = DisociadorModel.detectar_tabla_dinamica(img_cv2)
        if not rect_tabla: raise Exception("No se detectó tabla.")
        celdas_estrictas = DisociadorModel.obtener_coordenadas_celdas(rect_tabla, padding=0)
        
        tx, ty, tw, th = rect_tabla
        img_out = img_cv2.copy()
        cv2.rectangle(img_out, (tx, ty), (tx + tw, ty + th), (255, 255, 255), -1)

        indices_protagonistas = set()

        for mx1, my1, mx2, my2 in lista_bboxes:
            h_img, w_img = img_cv2.shape[:2]
            mx1, my1 = int(max(0, mx1)), int(max(0, my1))
            mx2, my2 = int(min(w_img, mx2)), int(min(h_img, my2))
            
            img_out[my1:my2, mx1:mx2] = img_cv2[my1:my2, mx1:mx2]
            
            center_x, center_y = (mx1 + mx2) // 2, (my1 + my2) // 2
            for i, (cx1, cy1, cx2, cy2) in enumerate(celdas_estrictas):
                if cx1 <= center_x <= cx2 and cy1 <= center_y <= cy2:
                    indices_protagonistas.add(i)

        for i, (cx1, cy1, cx2, cy2) in enumerate(celdas_estrictas):
            if i not in indices_protagonistas:
                bloques = DisociadorModel.obtener_sub_bloques_sensibles(cx1, cy1, cx2, cy2)
                for (bx1, by1, bx2, by2) in bloques:
                    cv2.rectangle(img_out, (bx1, by1), (bx2, by2), (255, 255, 255), -1)
            cv2.rectangle(img_out, (int(cx1), int(cy1)), (int(cx2), int(cy2)), (200, 200, 200), 1)

        return img_out

    # ====================================================================================
    #  Lógica Específica Formato 1995
    # ====================================================================================

    @staticmethod
    def _obtener_filas_1995(img_cv2):
        gray = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 130, 255, cv2.THRESH_BINARY_INV)
        alto, ancho = thresh.shape
        
        h_len = int(ancho / 30)
        h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (h_len, 1))
        det_h = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kernel)
        
        contours_h, _ = cv2.findContours(det_h, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        y_centers = []
        x_starts = []
        x_ends = []
        for cnt in contours_h:
            x, y, w, h = cv2.boundingRect(cnt)
            if w > (ancho * 0.3):
                y_centers.append(y + h // 2)
            if w > (ancho * 0.5):
                x_starts.append(x)
                x_ends.append(x + w)
                
        y_centers.sort()
        y_lines = []
        if y_centers:
            grupo_actual = [y_centers[0]]
            for i in range(1, len(y_centers)):
                if y_centers[i] - y_centers[i-1] <= 20:
                    grupo_actual.append(y_centers[i])
                else:
                    y_lines.append(int(np.mean(grupo_actual)))
                    grupo_actual = [y_centers[i]]
            y_lines.append(int(np.mean(grupo_actual)))
            
        if x_starts and x_ends:
            x_min = min(x_starts)
            x_max = max(x_ends)
        else:
            x_min = int(ancho * 0.05)
            x_max = int(ancho * 0.95)
            
        filas_candidatas = []
        for i in range(len(y_lines) - 1):
            y1 = y_lines[i]
            y2 = y_lines[i+1]
            h = y2 - y1
            w = x_max - x_min
            if (alto * 0.01) < h < (alto * 0.20):
                filas_candidatas.append((x_min, y1, w, h))
                
        filas_unicas = []
        if filas_candidatas:
            alturas = [f[3] for f in filas_candidatas]
            altura_mediana = np.median(alturas)
            for f in filas_candidatas:
                x, y, w, h = f
                if abs(h - altura_mediana) <= (altura_mediana * 0.12):
                    filas_unicas.append(f)
                    
        return filas_unicas

    @staticmethod
    def aplicar_censura_automatica_1995(img_cv2, string_celdas):
        filas = DisociadorModel._obtener_filas_1995(img_cv2)
        if not filas: raise Exception("No se detectaron filas de electores (Formato 1995).")
        
        try:
            indices_objetivo = [int(x.strip()) - 1 for x in string_celdas.split(',') if x.strip().isdigit()]
        except:
            raise Exception("Formato inválido. Usa números separados por comas (ej: 1, 4)")
            
        if not indices_objetivo: indices_objetivo = [0] 

        img_out = img_cv2.copy()
        for i, (x, y, w, h) in enumerate(filas):
            if i not in indices_objetivo:
                cv2.rectangle(img_out, (x, y), (x+w, y+h), (255, 255, 255), -1)
                cv2.rectangle(img_out, (x, y), (x+w, y+h), (200, 200, 200), 1)
            else:
                cv2.rectangle(img_out, (x, y), (x+w, y+h), (0, 0, 0), 2)
        return img_out

    @staticmethod
    def aplicar_censura_manual_1995(img_cv2, lista_bboxes):
        filas = DisociadorModel._obtener_filas_1995(img_cv2)
        if not filas: raise Exception("No se detectaron filas de electores (Formato 1995).")
        
        min_x = min([f[0] for f in filas])
        min_y = min([f[1] for f in filas])
        max_x = max([f[0] + f[2] for f in filas])
        max_y = max([f[1] + f[3] for f in filas])
        
        img_out = img_cv2.copy()
        cv2.rectangle(img_out, (min_x, min_y), (max_x, max_y), (255, 255, 255), -1)

        for mx1, my1, mx2, my2 in lista_bboxes:
            h_img, w_img = img_cv2.shape[:2]
            mx1, my1 = int(max(0, mx1)), int(max(0, my1))
            mx2, my2 = int(min(w_img, mx2)), int(min(h_img, my2))
            
            img_out[my1:my2, mx1:mx2] = img_cv2[my1:my2, mx1:mx2]

        for i, (x, y, w, h) in enumerate(filas):
            cv2.rectangle(img_out, (x, y), (x+w, y+h), (200, 200, 200), 1)

        return img_out

    # ====================================================================================
    #  Lógica Específica Formato 2000
    # ====================================================================================

    @staticmethod
    def _obtener_coordenadas_celdas_2000(rect_tabla):
        x, y, w, h = rect_tabla
        cell_w_bruto = w // 4
        cell_h_bruto = h // 5
        celdas = []
        for row in range(5):
            for col in range(4):
                cx1 = x + col * cell_w_bruto
                cy1 = y + row * cell_h_bruto
                cx2 = cx1 + cell_w_bruto
                cy2 = cy1 + cell_h_bruto
                celdas.append((cx1, cy1, cx2, cy2))
        return celdas

    @staticmethod
    def aplicar_censura_automatica_2000(img_cv2, string_celdas):
        rect = DisociadorModel.detectar_tabla_dinamica(img_cv2)
        if not rect: raise Exception("No se detectó tabla principal (Formato 2000).")
        celdas = DisociadorModel._obtener_coordenadas_celdas_2000(rect)
        
        try:
            indices_objetivo = [int(x.strip()) - 1 for x in string_celdas.split(',') if x.strip().isdigit()]
        except:
            raise Exception("Formato inválido. Usa números separados por comas (ej: 1, 4)")
            
        if not indices_objetivo: indices_objetivo = [0] 

        img_out = img_cv2.copy()
        for i, (cx1, cy1, cx2, cy2) in enumerate(celdas):
            if i not in indices_objetivo:
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (255, 255, 255), -1)
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (200, 200, 200), 1)
            else:
                cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (0, 0, 0), 2)
        return img_out

    @staticmethod
    def aplicar_censura_manual_2000(img_cv2, lista_bboxes):
        rect_tabla = DisociadorModel.detectar_tabla_dinamica(img_cv2)
        if not rect_tabla: raise Exception("No se detectó tabla principal (Formato 2000).")
        celdas = DisociadorModel._obtener_coordenadas_celdas_2000(rect_tabla)
        
        tx, ty, tw, th = rect_tabla
        img_out = img_cv2.copy()
        cv2.rectangle(img_out, (tx, ty), (tx + tw, ty + th), (255, 255, 255), -1)

        for mx1, my1, mx2, my2 in lista_bboxes:
            h_img, w_img = img_cv2.shape[:2]
            mx1, my1 = int(max(0, mx1)), int(max(0, my1))
            mx2, my2 = int(min(w_img, mx2)), int(min(h_img, my2))
            
            img_out[my1:my2, mx1:mx2] = img_cv2[my1:my2, mx1:mx2]

        for i, (cx1, cy1, cx2, cy2) in enumerate(celdas):
            cv2.rectangle(img_out, (cx1, cy1), (cx2, cy2), (200, 200, 200), 1)

        return img_out

    @staticmethod
    def aplicar_borrado_manual(img_cv2, lista_bboxes):
        img_out = img_cv2.copy()
        for mx1, my1, mx2, my2 in lista_bboxes:
            h_img, w_img = img_cv2.shape[:2]
            mx1, my1 = int(max(0, mx1)), int(max(0, my1))
            mx2, my2 = int(min(w_img, mx2)), int(min(h_img, my2))
            cv2.rectangle(img_out, (mx1, my1), (mx2, my2), (255, 255, 255), -1)
        return img_out

    @staticmethod
    def cv2_to_pil(img_cv2):
        img_rgb = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2RGB)
        return Image.fromarray(img_rgb)
