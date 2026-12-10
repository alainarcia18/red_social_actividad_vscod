# Módulo de Análisis de Actividad para Red Social

Proyecto en Python que procesa y organiza acciones de usuarios (`publicar`, `comentar`, `reaccionar`, `compartir`) aplicando estructuras de datos clásicas:

- `list`: arreglo dinámico de eventos en tiempo real y consulta rápida de los últimos `N` eventos.
- `LinkedList`: historial cronológico por usuario dentro de `Usuario`.
- `Stack`: pila por usuario dentro de `Moderador` para detectar más de `X` acciones idénticas consecutivas.
- `Queue`: cola FIFO de moderación para revisión manual.
- `set`: registro de usuarios únicos activos en la sesión.

## Estructura del proyecto

- `analizador_actividad.py`: clases `Accion`, `Nodo`, `LinkedList`, `Stack`, `Queue`, `Usuario`, `Moderador` y `AnalizadorActividad`.
- `app_gui.py`: interfaz gráfica de escritorio en `tkinter` (sin dependencias externas).
- `main.py`: menú interactivo en consola como alternativa por terminal.
- `test_analizador_actividad.py`: pruebas unitarias con `unittest`.
- `requirements.txt`: referencia de dependencias (solo biblioteca estándar).
- `.env.example`: ejemplo de configuración del umbral sospechoso.
- `.gitignore`: exclusiones recomendadas para GitHub.

## Cómo ejecutar en Visual Studio Code (Windows PowerShell)

1. Descomprime el `.zip` y abre la carpeta extraída en VS Code (**File > Open Folder**).
2. En la terminal integrada (PowerShell), prepara el entorno virtual:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Ejecuta la interfaz gráfica o las pruebas:

```powershell
# Abrir interfaz gráfica en tkinter
.\.venv\Scripts\python.exe app_gui.py

# Ejecutar pruebas unitarias
.\.venv\Scripts\python.exe -m unittest -v

# Ejecutar menú por consola (opcional)
.\.venv\Scripts\python.exe main.py
```


