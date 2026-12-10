"""Punto de entrada interactivo para ejecutar el módulo en VS Code."""

from __future__ import annotations

import os
from analizador_actividad import AnalizadorActividad, ejecutar_demostracion


def leer_umbral() -> int:
    valor = os.getenv("UMBRAL_SOSPECHOSO", "3")
    try:
        umbral = int(valor)
        return umbral if umbral >= 1 else 3
    except ValueError:
        return 3


def menu_interactivo() -> None:
    analizador = AnalizadorActividad(umbral_sospechoso=leer_umbral())

    while True:
        print("\n=== Análisis de Actividad - Red Social ===")
        print("1. Registrar acción")
        print("2. Ver últimas N acciones")
        print("3. Consultar historial de un usuario")
        print("4. Revisar siguiente acción sospechosa (Cola FIFO)")
        print("5. Ver estadísticas globales")
        print("6. Ejecutar demostración automática")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            id_usuario = input("ID de usuario: ").strip()
            tipo = input("Tipo (publicar, comentar, reaccionar, compartir): ").strip().lower()
            contenido = None
            if tipo in {"publicar", "comentar"}:
                contenido = input("Contenido: ").strip()
            try:
                accion, sospechosa = analizador.registrar_accion(id_usuario, tipo, contenido)
                estado = " [SOSPECHOSA -> Cola de moderación]" if sospechosa else ""
                print(f"Registrada: {accion}{estado}")
            except ValueError as err:
                print(f"Error de validación: {err}")

        elif opcion == "2":
            try:
                n = int(input("Cantidad N de acciones recientes: ").strip())
            except ValueError:
                print("Ingrese un número entero válido.")
                continue
            acciones = analizador.obtener_ultimas_acciones(n)
            if not acciones:
                print("No hay acciones registradas.")
            for acc in acciones:
                print(f"- {acc}")

        elif opcion == "3":
            id_usuario = input("ID de usuario a consultar: ").strip()
            historial = analizador.obtener_historial_usuario(id_usuario)
            if not historial:
                print(f"No hay historial para '{id_usuario}'.")
            for acc in historial:
                print(f"- {acc}")

        elif opcion == "4":
            siguiente = analizador.revisar_siguiente_sospechosa()
            if siguiente is None:
                print("La cola de moderación está vacía.")
            else:
                print(f"Acción revisada (FIFO): {siguiente}")

        elif opcion == "5":
            stats = analizador.obtener_estadisticas()
            for clave, valor in stats.items():
                print(f"- {clave}: {valor}")

        elif opcion == "6":
            ejecutar_demostracion()

        elif opcion == "0":
            print("Saliendo...")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    menu_interactivo()
