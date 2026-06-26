import cv2
import numpy as np
import sys
import os

# Simulando la lógica del Disociador General para la nueva lista de 2000
def detectar_tabla_dinamica(img_cv2):
    gray = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2GRAY)
    # Binarización adaptativa (útil si hay sombras)
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    
    h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (int(img_cv2.shape[1] / 30), 1))
    v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, int(img_cv2.shape[0] / 30)))
    
    det_h = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kernel, iterations=2)
    det_v = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, v_kernel, iterations=2)
    
    mask_grid = det_h + det_v
    contours, _ = cv2.findContours(mask_grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    tabla_box = None
    max_area = 0
    img_debug = img_cv2.copy()
    
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        # Filtramos recuadros pequeños
        if area > 100000 and w > 500 and h > 500:
            if area > max_area:
                max_area = area
                tabla_box = (x, y, w, h)
                
    if tabla_box:
        tx, ty, tw, th = tabla_box
        # Dibujamos el gran recuadro contenedor en rojo
        cv2.rectangle(img_debug, (tx, ty), (tx+tw, ty+th), (0, 0, 255), 5)
        
    return tabla_box, thresh, mask_grid, img_debug

def obtener_coordenadas_celdas_2000(rect_tabla):
    x, y, w, h = rect_tabla
    # Dividimos en 4 columnas y 5 filas
    cell_w_bruto = w // 4
    cell_h_bruto = h // 5
    
    celdas = []
    # OpenCV usa Y de arriba a abajo, y X de izquierda a derecha.
    # Recorremos primero por filas y luego por columnas.
    for row in range(5):
        for col in range(4):
            cx1 = x + col * cell_w_bruto
            cy1 = y + row * cell_h_bruto
            cx2 = cx1 + cell_w_bruto
            cy2 = cy1 + cell_h_bruto
            celdas.append((cx1, cy1, cx2, cy2))
            
    return celdas

def cargar_archivo_como_cv2(ruta_archivo):
    ext = os.path.splitext(ruta_archivo)[1].lower()
    if ext == '.pdf':
        import fitz  # PyMuPDF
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
            print(f"Error leyendo PDF: {e}")
            return None
    else:
        try:
            with open(ruta_archivo, "rb") as f:
                chunk = f.read()
            chunk_arr = np.frombuffer(chunk, dtype=np.uint8)
            img_cv2 = cv2.imdecode(chunk_arr, cv2.IMREAD_COLOR)
            return img_cv2
        except Exception as e:
            print(f"No se pudo leer la imagen: {e}")
            return None

def main():
    import tkinter as tk
    from tkinter import filedialog
    
    root = tk.Tk()
    root.withdraw()
    ruta = filedialog.askopenfilename(title="Selecciona el PDF o Imagen del 2000", filetypes=[("Archivos", "*.pdf *.jpg *.png *.jpeg *.bmp")])
    
    if ruta:
        print(f"Procesando: {ruta}")
        
        img_cv2 = cargar_archivo_como_cv2(ruta)
        if img_cv2 is None:
            print("No se pudo cargar el archivo.")
            return
        
        box, thresh, mask_grid, img_debug = detectar_tabla_dinamica(img_cv2)
        
        if box:
            print(f"¡Tabla encontrada! Coordenadas: {box}")
            celdas = obtener_coordenadas_celdas_2000(box)
            
            # Dibujamos las 20 celdas en verde para verificar
            for (x1, y1, x2, y2) in celdas:
                cv2.rectangle(img_debug, (x1, y1), (x2, y2), (0, 255, 0), 3)
        else:
            print("No se encontró la tabla exterior gigante.")
            
        def redimensionar(img, max_h=800):
            h, w = img.shape[:2]
            if h > max_h:
                r = max_h / float(h)
                return cv2.resize(img, (int(w * r), max_h))
            return img
            
        cv2.imshow("1. Binarizacion", redimensionar(thresh))
        cv2.imshow("2. Cuadricula Extraida", redimensionar(mask_grid))
        cv2.imshow("3. 20 Celdas Generadas", redimensionar(img_debug))
        
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("Operación cancelada.")

if __name__ == '__main__':
    main()
