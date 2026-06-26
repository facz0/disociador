import os
import fitz  # PyMuPDF

# ============================================================================
#  CONFIGURACIÓN DE LA NUMERACIÓN (Ajuste independiente para Vertical y Horizontal)
# ============================================================================
# --- Páginas Verticales (Portrait: width < height) ---
PORTRAIT_MARGIN_RIGHT = 45        # Margen desde el borde derecho (puntos)
PORTRAIT_MARGIN_TOP = 1           # Margen desde el borde superior (puntos)
PORTRAIT_FONT_SIZE_NUMBER = 12    # Tamaño del número (ej: 01)
PORTRAIT_FONT_SIZE_WORD = 7       # Tamaño del nombre (ej: uno)
PORTRAIT_SPACING = 0.1            # Espacio vertical entre número y nombre

# --- Páginas Horizontales (Landscape: width > height) ---
LANDSCAPE_MARGIN_RIGHT = 10       # Margen desde el borde derecho (puntos)
LANDSCAPE_MARGIN_TOP = 5          # Margen desde el borde superior (puntos)
LANDSCAPE_FONT_SIZE_NUMBER = 12   # Tamaño del número (ej: 01)
LANDSCAPE_FONT_SIZE_WORD = 7      # Tamaño del nombre (ej: uno)
LANDSCAPE_SPACING = 1             # Espacio vertical entre número y nombre
# ============================================================================

def numero_a_letras(n):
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

def enumerar_documento(ruta_pdf, ruta_salida, start_num=1):
    doc = fitz.open(ruta_pdf)
    num_paginas = len(doc)
    print(f"\nProcesando {os.path.basename(ruta_pdf)} ({num_paginas} páginas)...")
    
    current_num = start_num
    for i in range(num_paginas):
        page = doc[i]
        rect = page.rect
        width = rect.width
        height = rect.height
        
        # Determinar orientación (vertical vs horizontal)
        is_landscape = width > height
        
        if is_landscape:
            margin_right = LANDSCAPE_MARGIN_RIGHT
            margin_top = LANDSCAPE_MARGIN_TOP
            font_size_number = LANDSCAPE_FONT_SIZE_NUMBER
            font_size_word = LANDSCAPE_FONT_SIZE_WORD
            spacing = LANDSCAPE_SPACING
            orientacion_str = "Horizontal (Landscape)"
        else:
            margin_right = PORTRAIT_MARGIN_RIGHT
            margin_top = PORTRAIT_MARGIN_TOP
            font_size_number = PORTRAIT_FONT_SIZE_NUMBER
            font_size_word = PORTRAIT_FONT_SIZE_WORD
            spacing = PORTRAIT_SPACING
            orientacion_str = "Vertical (Portrait)"
            
        # Texto a dibujar
        num_str = f"{current_num:02d}"
        word_str = numero_a_letras(current_num)
        rot = page.rotation  # Obtener rotación actual de la página (0, 90, 180, 270)
        
        # Obtener los anchos de los textos para alinearlos a la derecha
        num_w = fitz.get_text_length(num_str, fontname="hebo", fontsize=font_size_number)
        word_w = fitz.get_text_length(word_str, fontname="hebo", fontsize=font_size_word)
        
        # Puntos de inserción en el espacio visual (x_inicio, y_baseline)
        y_number = margin_top + font_size_number
        y_word = y_number + spacing + font_size_word
        
        visual_num_point = fitz.Point(width - margin_right - num_w, y_number)
        visual_word_point = fitz.Point(width - margin_right - word_w, y_word)
        
        # Transformar del espacio visual al espacio de coordenadas reales del PDF (derrotado)
        num_point = visual_num_point * page.derotation_matrix
        word_point = visual_word_point * page.derotation_matrix
        
        # Insertar número (negrita, helvetica)
        page.insert_text(num_point, num_str, 
                         fontsize=font_size_number, 
                         fontname="hebo", 
                         color=(0, 0, 0),
                         rotate=rot)
                             
        # Insertar palabra en minúsculas (negrita, helvetica)
        page.insert_text(word_point, word_str, 
                         fontsize=font_size_word, 
                         fontname="hebo", 
                         color=(0, 0, 0),
                         rotate=rot)
        
        print(f"  Pág {i+1} [{orientacion_str}]: {num_str} ({word_str}) | Dim: {width:.1f}x{height:.1f} | Rot: {rot}")
        current_num += 1
        
    doc.save(ruta_salida)
    doc.close()
    print(f"Guardado PDF numerado en: {ruta_salida}")
    return current_num - start_num

def render_pages_to_images(ruta_pdf, out_dir):
    doc = fitz.open(ruta_pdf)
    os.makedirs(out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(ruta_pdf))[0]
    
    print(f"Renderezando páginas de {base_name} a imágenes...")
    for i in range(len(doc)):
        page = doc[i]
        pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72)) # 150 DPI
        out_path = os.path.join(out_dir, f"{base_name}_pag_{i+1}.png")
        pix.save(out_path)
        print(f"  Imagen guardada: {out_path}")
    doc.close()

if __name__ == "__main__":
    test_dir = r"prueba_numeracion"
    rendered_dir = os.path.join(test_dir, "rendered")
    
    # 1. Numerar primer PDF
    pdf1_in = os.path.join(test_dir, "1. FRANCISCO LAMBERTO REYES VINCES.pdf")
    pdf1_out = os.path.join(test_dir, "1_test_numerado.pdf")
    enumerar_documento(pdf1_in, pdf1_out, start_num=1)
    render_pages_to_images(pdf1_out, rendered_dir)
    
    # 2. Numerar segundo PDF (empezando en 5)
    pdf2_in = os.path.join(test_dir, "2. PERCY ARAUJO FRANCO.pdf")
    pdf2_out = os.path.join(test_dir, "2_test_numerado.pdf")
    enumerar_documento(pdf2_in, pdf2_out, start_num=5)
    render_pages_to_images(pdf2_out, rendered_dir)
    
    print("\n¡Proceso de prueba completado!")
