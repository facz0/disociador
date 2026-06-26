# Sistema de Anonimización y Numeración Electoral 2026

Esta es una aplicación de escritorio desarrollada en Python orientada al procesamiento seguro y automatizado de formatos y expedientes electorales. Permite la censura de datos sensibles (anonimización) para proteger la identidad y, de manera complementaria, provee herramientas para unir y foliar (numerar) los expedientes procesados cumpliendo con formatos administrativos.

## 🚀 Características Principales

La herramienta se divide en dos módulos principales accesibles desde su panel lateral:

### 1. Disociador (Anonimización de Documentos)
Diseñado para censurar datos sensibles de imágenes o documentos PDF basándose en un sistema de detección de tablas y celdas.

*   **Procesamiento Automático:** Capaz de detectar la cuadrícula/tabla del documento. Puedes especificar qué celdas conservar (ej. indicando "1, 4") y la aplicación oscurecerá la información sensible (DNI, fotos, huellas, firmas) de las demás celdas de forma inteligente.
*   **Selección Manual:** Permite dibujar recuadros de color rojo sobre las zonas que se desea **mantener visibles**. Automáticamente tapará los datos sensibles del resto de celdas detectadas.
*   **Borrador Libre:** Permite dibujar recuadros de color azul para oscurecer y tapar libremente cualquier zona no deseada del formato.
*   **Herramientas Visuales:** Sistema de historial con opción de "Deshacer último paso", paneo (click derecho y arrastrar), zoom in/out (rueda del ratón) y previsualización en tiempo real.
*   **Formatos Soportados:** Entrada de archivos en `.pdf`, `.jpg`, `.png`, `.bmp` y exportación final en `.pdf` o `.jpg`.

### 2. Unir y Enumerar PDF (Foliación)
Herramienta de utilidad para organizar expedientes finales añadiendo numeración consecutiva.

*   **Foliación Inteligente:** Numera automáticamente todas las páginas del PDF. La numeración se estampa en la esquina superior derecha indicando el dígito (ej. `01`, `02`) y debajo su valor escrito en letras (ej. `uno`, `dos`).
*   **Unión de Archivos:** Permite seleccionar y cargar múltiples PDFs al mismo tiempo, los cuales son combinados secuencialmente en un solo documento final antes de ser foliados.
*   **Adaptación de Orientación:** Detecta automáticamente si las hojas están en formato horizontal o vertical, aplicando márgenes y configuraciones de tamaño de texto de forma dinámica.

## 🏗️ Arquitectura del Proyecto

El sistema está diseñado respetando rigurosamente el patrón **MVC (Modelo - Vista - Controlador)**, garantizando código mantenible y desacoplado:

*   **`DisociadorAPP.py`**: Es el archivo principal o de entrada (`entry point`). Su única función es instanciar las partes del sistema (Modelo, Vista, Controlador) y arrancar la aplicación.
*   **`model.py`**: Contiene la **lógica de negocio**.
    *   Gestiona el estado interno (historial de ediciones, zoom, coordenadas de recuadros).
    *   Maneja la lógica pesada usando **OpenCV** (detección de tablas y procesamientos de imagen) y **PyMuPDF** (manejo y foliación de PDFs).
*   **`view.py`**: Contiene exclusivamente la **Interfaz de Usuario (GUI)**. 
    *   Está construida usando `customtkinter` para un diseño moderno (Navy Blue, botones estilizados, frames responsivos).
    *   Gestiona la ventana principal, botones, entradas de texto y el `Canvas` donde se muestran y manipulan las imágenes.
*   **`controller.py`**: Actúa como intermediario. 
    *   Recibe las acciones del usuario (clicks, selección de archivos, pulsación de botones) capturadas por la Vista.
    *   Ejecuta los procesos correspondientes en el Modelo y luego ordena a la Vista que se actualice para mostrar los resultados al usuario.

## 🛠️ Requisitos e Instalación

Para ejecutar este proyecto, es necesario tener instalado Python 3 y las siguientes bibliotecas de terceros.

### Dependencias

Puedes instalarlas usando el instalador de paquetes de Python (`pip`):

```bash
pip install customtkinter
pip install opencv-python
pip install PyMuPDF
pip install Pillow
pip install numpy
```

## 🖥️ Cómo ejecutar la aplicación

1. Abre una terminal o consola de comandos.
2. Navega hasta el directorio raíz del proyecto.
3. Ejecuta el archivo principal de la aplicación:

```bash
python DisociadorAPP.py
```
