import cv2
import numpy as np
from model import DisociadorModel

def detectar_tabla_robusta(img_cv2):
    """
    Entorno de prueba MEJORADO.
    Problemas resueltos:
    1. Binarización ruidosa: La marca de agua (fondo gris) se volvía ruido con adaptiveThreshold. Usaremos un Threshold Global.
    2. Códigos de barras: Generaban líneas verticales. Usaremos un kernel vertical más alto que el código de barras para destruirlo.
    3. Líneas inventadas: El MORPH_CLOSE al principio unía el ruido. Ahora primero filtraremos líneas reales (MORPH_OPEN) y LUEGO uniremos los huecos (MORPH_CLOSE).
    """
    alto, ancho = img_cv2.shape[:2]
    
    # 1. Escala de grises
    gray = cv2.cvtColor(img_cv2, cv2.COLOR_BGR2GRAY)
    
    # 2. Binarización Global (Ignora la marca de agua gris)
    # Todo lo que sea más oscuro que 130 se vuelve blanco (líneas/texto negro), el resto negro.
    # Esto debería limpiar completamente el fondo gris texturizado.
    _, thresh = cv2.threshold(gray, 130, 255, cv2.THRESH_BINARY_INV)
    
    # 3. Extraer Líneas Horizontales Reales (MORPH_OPEN)
    # Usamos un kernel de 1/15 del ancho. Es lo suficientemente largo para ignorar texto,
    # pero suficientemente corto para sobrevivir a pesar del hueco que deja el sticker.
    h_len = max(10, int(ancho / 15))
    h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (h_len, 1))
    det_h = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, h_kernel)
    
    # 4. Extraer Líneas Verticales Reales (MORPH_OPEN)
    # Usamos un kernel de 1/8 del alto. Los códigos de barras son bajos (aprox 1/15 del alto).
    # Un kernel tan alto DESTRUIRÁ los códigos de barras, dejando solo las líneas divisorias de las columnas.
    v_len = max(10, int(alto / 8))
    v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, v_len))
    det_v = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, v_kernel)
    
    # 5. ESTRATEGIA NUEVA Y ROBUSTA: No confiar en "cuadrículas cerradas".
    # Debido a los stickers, los recuadros nunca cierran perfectamente.
    # En su lugar, usaremos matemáticas simples: Buscamos todas las "alturas (Y)" donde hay una línea horizontal
    # y todos los "anchos (X)" donde hay una línea vertical.
    
    # --- Encontrar divisiones horizontales (coordenadas Y) ---
    contours_h, _ = cv2.findContours(det_h, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    y_centers = []
    for cnt in contours_h:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > (ancho * 0.3): # Si la línea sobrevive y mide más del 30% del ancho de la página
            y_centers.append(y + h // 2)
            
    # Agrupar las "Y" que estén muy juntas (a veces una línea gruesa se detecta como dos cercanas)
    y_centers.sort()
    y_lines = []
    if y_centers:
        grupo_actual = [y_centers[0]]
        for i in range(1, len(y_centers)):
            if y_centers[i] - y_centers[i-1] <= 20: # 20 píxeles de tolerancia
                grupo_actual.append(y_centers[i])
            else:
                y_lines.append(int(np.mean(grupo_actual)))
                grupo_actual = [y_centers[i]]
        y_lines.append(int(np.mean(grupo_actual)))
        
    # --- Encontrar límites verticales izquierdo y derecho (coordenadas X) ---
    # En lugar de depender de las líneas verticales (que a veces se borran en los extremos),
    # tomaremos el inicio y fin de las líneas horizontales largas. ¡Son mucho más confiables!
    x_starts = []
    x_ends = []
    for cnt in contours_h:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > (ancho * 0.5): # Si es una línea que cruza más de la mitad de la página
            x_starts.append(x)
            x_ends.append(x + w)
            
    if x_starts and x_ends:
        x_min = min(x_starts)
        x_max = max(x_ends)
    else:
        x_min = int(ancho * 0.05)
        x_max = int(ancho * 0.95)
        
    # 6. Construir las filas "Personales" intersectando estas matemáticas
    filas_candidatas = []
    
    # Cada espacio entre dos líneas horizontales consecutivas es una fila potencial
    for i in range(len(y_lines) - 1):
        y1 = y_lines[i]
        y2 = y_lines[i+1]
        h = y2 - y1
        w = x_max - x_min
        
        # Filtro básico: descartar espacios ridículamente grandes o pequeños
        if (alto * 0.01) < h < (alto * 0.20):
            filas_candidatas.append((x_min, y1, w, h))
            
    # FILTRO ESTADÍSTICO PARA ELIMINAR FILAS FALSAS (Como la del borde inferior de observaciones)
    filas_unicas = []
    if filas_candidatas:
        # Encontramos la altura más común (mediana) entre todas las candidatas.
        # Como hay 10 personas, esas 10 filas dominarán la estadística.
        alturas = [f[3] for f in filas_candidatas]
        altura_mediana = np.median(alturas)
        
        for f in filas_candidatas:
            x, y, w, h = f
            # Redujimos la tolerancia al 12% como sugeriste. 
            # Las filas de electores son idénticas, pero la de "OBSERVACIONES" es visiblemente
            # más pequeña (o más grande). Al ajustar este margen, la descartamos limpiamente.
            if abs(h - altura_mediana) <= (altura_mediana * 0.12):
                filas_unicas.append(f)
                
    img_debug = img_cv2.copy()
    
    # Dibujar las filas en AZUL
    for x, y, w, h in filas_unicas:
        cv2.rectangle(img_debug, (x, y), (x+w, y+h), (255, 0, 0), 3) # Azul
        
    tabla_box = None
    if filas_unicas:
        # Calcular el gran recuadro rojo que engloba TODAS las filas
        min_x = min([f[0] for f in filas_unicas])
        min_y = min([f[1] for f in filas_unicas])
        max_x = max([f[0] + f[2] for f in filas_unicas])
        max_y = max([f[1] + f[3] for f in filas_unicas])
        
        tabla_box = (min_x, min_y, max_x - min_x, max_y - min_y)
        cv2.rectangle(img_debug, (min_x, min_y), (max_x, max_y), (0, 0, 255), 5)
        
    def redimensionar(img, max_h=800):
        h, w = img.shape[:2]
        if h > max_h:
            r = max_h / float(h)
            return cv2.resize(img, (int(w * r), max_h))
        return img
        
    cv2.imshow("1. Binarizacion Limpia", redimensionar(thresh))
    cv2.imshow("2. Lineas Horizontales", redimensionar(det_h))
    cv2.imshow("3. Lineas Verticales (Sin Barcodes)", redimensionar(det_v))
    cv2.imshow("4. Deteccion Matematica Inquebrantable", redimensionar(img_debug))
    
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    return tabla_box

if __name__ == "__main__":
    import tkinter as tk
    from tkinter import filedialog
    
    # Abrir ventana de diálogo para seleccionar el archivo de prueba
    root = tk.Tk()
    root.withdraw()
    print("Selecciona un documento de 1995 o con stickers para la prueba...")
    ruta = filedialog.askopenfilename(
        title="Selecciona la imagen o PDF de prueba", 
        filetypes=[("Documentos", "*.pdf *.jpg *.png")]
    )
    
    if ruta:
        print(f"\nCargando archivo: {ruta}")
        try:
            # Usar la función estática de tu modelo para cargar PDFs o Imágenes
            img_cv2 = DisociadorModel.cargar_archivo_como_cv2(ruta)
            print("Archivo cargado con éxito. Ejecutando algoritmo robusto...")
            box = detectar_tabla_robusta(img_cv2)
            
            if box:
                print(f"\n¡ÉXITO! Tabla principal detectada en las coordenadas: {box}")
            else:
                print("\nFALLO: No se detectó ninguna tabla principal. Necesitamos ajustar el threshold.")
        except Exception as e:
            print(f"Error procesando el archivo: {e}")
    else:
        print("No se seleccionó ningún archivo.")
