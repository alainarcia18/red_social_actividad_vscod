"""Pruebas unitarias para el módulo analizador_actividad."""

from datetime import datetime, timedelta
import unittest

from analizador_actividad import Accion, AnalizadorActividad


class TestAnalizadorActividad(unittest.TestCase):
    def setUp(self) -> None:
        self.base = datetime(2026, 12, 10, 9, 0, 0)
        self.analizador = AnalizadorActividad(umbral_sospechoso=3)

    def test_validacion_tipo_y_contenido(self) -> None:
        with self.assertRaises(ValueError):
            Accion("u1", "eliminar", self.base)

        with self.assertRaises(ValueError):
            Accion("u1", "publicar", self.base, contenido="")

        with self.assertRaises(ValueError):
            Accion("u1", "reaccionar", self.base, contenido="no permitido")

    def test_ultimas_n_acciones(self) -> None:
        for i in range(5):
            self.analizador.registrar_accion(
                f"u{i}", "reaccionar", None, self.base + timedelta(seconds=i)
            )
        ultimas = self.analizador.obtener_ultimas_acciones(2)
        self.assertEqual([a.id_usuario for a in ultimas], ["u3", "u4"])
        self.assertEqual(self.analizador.obtener_ultimas_acciones(0), [])

    def test_historial_usuario_orden_cronologico(self) -> None:
        self.analizador.registrar_accion("u_ana", "comentar", "Segundo", self.base + timedelta(seconds=20))
        self.analizador.registrar_accion("u_ana", "publicar", "Primero", self.base)
        self.analizador.registrar_accion("u_ana", "compartir", None, self.base + timedelta(seconds=10))

        historial = self.analizador.obtener_historial_usuario("u_ana")
        self.assertEqual([a.tipo_accion for a in historial], ["publicar", "compartir", "comentar"])

    def test_deteccion_sospechosa_y_cola_fifo(self) -> None:
        # 4 acciones idénticas consecutivas (> 3): solo la 4ta se marca sospechosa
        for i in range(4):
            _, sospechosa = self.analizador.registrar_accion(
                "u_bot", "comentar", "Spam", self.base + timedelta(seconds=i)
            )
            self.assertEqual(sospechosa, i == 3)

        # Interrumpir racha con otra acción reinicia la pila
        _, sospechosa = self.analizador.registrar_accion(
            "u_bot", "compartir", None, self.base + timedelta(seconds=10)
        )
        self.assertFalse(sospechosa)

        # Segundo usuario sospechoso
        for i in range(4):
            self.analizador.registrar_accion(
                "u_spam2", "reaccionar", None, self.base + timedelta(seconds=20 + i)
            )

        primera = self.analizador.revisar_siguiente_sospechosa()
        segunda = self.analizador.revisar_siguiente_sospechosa()
        self.assertIsNotNone(primera)
        self.assertIsNotNone(segunda)
        self.assertEqual(primera.id_usuario, "u_bot")
        self.assertEqual(segunda.id_usuario, "u_spam2")
        self.assertIsNone(self.analizador.revisar_siguiente_sospechosa())

    def test_estadisticas_globales(self) -> None:
        self.analizador.registrar_accion("u1", "publicar", "Hola", self.base)
        self.analizador.registrar_accion("u1", "reaccionar", None, self.base + timedelta(seconds=1))
        self.analizador.registrar_accion("u2", "compartir", None, self.base + timedelta(seconds=2))

        stats = self.analizador.obtener_estadisticas()
        self.assertEqual(stats["total_acciones"], 3)
        self.assertEqual(stats["cantidad_usuarios_unicos"], 2)
        self.assertEqual(stats["usuarios_sospechosos"], [])
        self.assertEqual(stats["pendientes_en_cola_revision"], 0)


if __name__ == "__main__":
    unittest.main()
