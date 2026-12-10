"""Módulo de análisis de actividad para una red social.

Implementa el registro, historial cronológico por usuario, detección de
actividad sospechosa, cola de moderación FIFO y estadísticas globales usando
estructuras de datos clásicas:
    - list: arreglo dinámico de eventos en tiempo real.
    - LinkedList: historial cronológico de acciones por usuario.
    - Stack: pila por usuario para rastrear acciones consecutivas idénticas.
    - Queue: cola FIFO de moderación para revisión manual.
    - set: conjunto de usuarios únicos activos en la sesión.
"""

from __future__ import annotations

from collections import deque
from datetime import datetime, timedelta
from typing import Dict, Iterator, List, Optional, Set, Tuple


TIPOS_ACCION_VALIDOS: Set[str] = {
    "publicar",
    "comentar",
    "reaccionar",
    "compartir",
}
TIPOS_CON_CONTENIDO: Set[str] = {"publicar", "comentar"}


class Accion:
    """Representa una acción realizada por un usuario en la red social."""

    def __init__(
        self,
        id_usuario: str,
        tipo_accion: str,
        timestamp: Optional[datetime] = None,
        contenido: Optional[str] = None,
    ) -> None:
        if not id_usuario or not isinstance(id_usuario, str):
            raise ValueError("id_usuario debe ser una cadena no vacía.")

        tipo_normalizado = tipo_accion.strip().lower()
        if tipo_normalizado not in TIPOS_ACCION_VALIDOS:
            raise ValueError(
                f"tipo_accion inválido: '{tipo_accion}'. "
                f"Valores permitidos: {sorted(TIPOS_ACCION_VALIDOS)}."
            )

        if tipo_normalizado in TIPOS_CON_CONTENIDO:
            if contenido is None or not str(contenido).strip():
                raise ValueError(
                    f"La acción '{tipo_normalizado}' requiere contenido no vacío."
                )
            contenido_final: Optional[str] = str(contenido).strip()
        else:
            if contenido is not None and str(contenido).strip() != "":
                raise ValueError(
                    f"La acción '{tipo_normalizado}' no admite contenido."
                )
            contenido_final = None

        self.id_usuario: str = id_usuario.strip()
        self.tipo_accion: str = tipo_normalizado
        self.timestamp: datetime = timestamp if timestamp is not None else datetime.now()
        self.contenido: Optional[str] = contenido_final

    def es_identica_a(self, otra: Accion) -> bool:
        """Determina si dos acciones son idénticas en tipo y contenido."""
        return (
            self.tipo_accion == otra.tipo_accion
            and self.contenido == otra.contenido
        )

    def __repr__(self) -> str:
        ts = self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        detalle = f", contenido={self.contenido!r}" if self.contenido is not None else ""
        return (
            f"Accion(id_usuario={self.id_usuario!r}, "
            f"tipo_accion={self.tipo_accion!r}, timestamp={ts!r}{detalle})"
        )


class Nodo:
    """Nodo individual para la lista enlazada de acciones."""

    def __init__(self, accion: Accion) -> None:
        self.accion: Accion = accion
        self.siguiente: Optional[Nodo] = None


class LinkedList:
    """Lista enlazada simple que mantiene acciones en orden cronológico."""

    def __init__(self) -> None:
        self.cabeza: Optional[Nodo] = None
        self.cola: Optional[Nodo] = None
        self._tamano: int = 0

    def agregar(self, accion: Accion) -> None:
        """Inserta una acción manteniendo el orden cronológico por timestamp.

        Es O(1) en el caso común (eventos que llegan en tiempo real en orden).
        """
        nuevo_nodo = Nodo(accion)

        if self.cabeza is None:
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        elif self.cola is not None and accion.timestamp >= self.cola.accion.timestamp:
            self.cola.siguiente = nuevo_nodo
            self.cola = nuevo_nodo
        elif accion.timestamp < self.cabeza.accion.timestamp:
            nuevo_nodo.siguiente = self.cabeza
            self.cabeza = nuevo_nodo
        else:
            actual = self.cabeza
            while (
                actual.siguiente is not None
                and actual.siguiente.accion.timestamp <= accion.timestamp
            ):
                actual = actual.siguiente
            nuevo_nodo.siguiente = actual.siguiente
            actual.siguiente = nuevo_nodo

        self._tamano += 1

    def obtener_todas(self) -> List[Accion]:
        """Devuelve todas las acciones de la lista en orden cronológico."""
        return list(self)

    def __iter__(self) -> Iterator[Accion]:
        actual = self.cabeza
        while actual is not None:
            yield actual.accion
            actual = actual.siguiente

    def __len__(self) -> int:
        return self._tamano


class Stack:
    """Pila (LIFO) para rastrear acciones consecutivas recientes de un usuario."""

    def __init__(self) -> None:
        self._elementos: List[Accion] = []

    def push(self, accion: Accion) -> None:
        """Apila una acción en el tope."""
        self._elementos.append(accion)

    def pop(self) -> Accion:
        """Desapila y devuelve la acción en el tope."""
        if self.is_empty():
            raise IndexError("La pila está vacía.")
        return self._elementos.pop()

    def peek(self) -> Optional[Accion]:
        """Consulta el elemento en el tope sin retirarlo."""
        if self.is_empty():
            return None
        return self._elementos[-1]

    def clear(self) -> None:
        """Vacía la pila."""
        self._elementos.clear()

    def is_empty(self) -> bool:
        """Indica si la pila no contiene elementos."""
        return len(self._elementos) == 0

    def __len__(self) -> int:
        return len(self._elementos)


class Queue:
    """Cola (FIFO) de moderación para revisión manual de acciones sospechosas."""

    def __init__(self) -> None:
        self._elementos: deque[Accion] = deque()

    def enqueue(self, accion: Accion) -> None:
        """Agrega una acción sospechosa al final de la cola."""
        self._elementos.append(accion)

    def dequeue(self) -> Optional[Accion]:
        """Retira y devuelve la acción más antigua en la cola (FIFO)."""
        if self.is_empty():
            return None
        return self._elementos.popleft()

    def peek(self) -> Optional[Accion]:
        """Consulta la siguiente acción por revisar sin retirarla."""
        if self.is_empty():
            return None
        return self._elementos[0]

    def is_empty(self) -> bool:
        """Indica si la cola de moderación está vacía."""
        return len(self._elementos) == 0

    def listar_pendientes(self) -> List[Accion]:
        """Devuelve una copia de las acciones pendientes en orden FIFO."""
        return list(self._elementos)

    def __len__(self) -> int:
        return len(self._elementos)


class Usuario:
    """Representa a un usuario y mantiene su historial en una lista enlazada."""

    def __init__(self, id_usuario: str) -> None:
        self.id_usuario: str = id_usuario
        self.historial: LinkedList = LinkedList()

    def registrar_accion(self, accion: Accion) -> None:
        """Agrega una acción al historial cronológico del usuario."""
        self.historial.agregar(accion)

    def obtener_historial(self) -> List[Accion]:
        """Devuelve el historial completo del usuario en orden cronológico."""
        return self.historial.obtener_todas()


class Moderador:
    """Detecta actividad sospechosa mediante pilas y gestiona la cola FIFO."""

    def __init__(self, umbral_repeticiones: int = 3) -> None:
        """Inicializa el moderador.

        Args:
            umbral_repeticiones: Cantidad máxima permitida (X) de acciones
                idénticas consecutivas. Si un usuario supera X (> X),
                la acción se marca como sospechosa y entra en la cola FIFO.
        """
        if umbral_repeticiones < 1:
            raise ValueError("umbral_repeticiones debe ser al menos 1.")

        self.umbral_repeticiones: int = umbral_repeticiones
        self.pilas_por_usuario: Dict[str, Stack] = {}
        self.cola_revision: Queue = Queue()
        self.usuarios_sospechosos: Set[str] = set()

    def evaluar_accion(self, accion: Accion) -> bool:
        """Evalúa una acción usando la pila del usuario.

        Retorna True si la acción supera las X repeticiones idénticas
        consecutivas y es enviada a la cola de moderación.
        """
        pila = self.pilas_por_usuario.setdefault(accion.id_usuario, Stack())
        ultima_accion = pila.peek()

        if ultima_accion is not None and ultima_accion.es_identica_a(accion):
            pila.push(accion)
        else:
            pila.clear()
            pila.push(accion)

        if len(pila) > self.umbral_repeticiones:
            self.cola_revision.enqueue(accion)
            self.usuarios_sospechosos.add(accion.id_usuario)
            return True

        return False

    def revisar_siguiente(self) -> Optional[Accion]:
        """Extrae la siguiente acción sospechosa de la cola FIFO para revisión."""
        return self.cola_revision.dequeue()

    def pendientes_revision(self) -> List[Accion]:
        """Lista las acciones pendientes en la cola de moderación."""
        return self.cola_revision.listar_pendientes()


class AnalizadorActividad:
    """Integra registro de eventos, historiales, moderación y estadísticas."""

    def __init__(self, umbral_sospechoso: int = 3) -> None:
        self.eventos: List[Accion] = []  # Arreglo dinámico de eventos
        self.usuarios: Dict[str, Usuario] = {}
        self.usuarios_activos: Set[str] = set()  # Conjunto de usuarios únicos
        self.moderador: Moderador = Moderador(umbral_repeticiones=umbral_sospechoso)

    def registrar_accion(
        self,
        id_usuario: str,
        tipo_accion: str,
        contenido: Optional[str] = None,
        timestamp: Optional[datetime] = None,
    ) -> Tuple[Accion, bool]:
        """Registra una nueva acción en tiempo real en todas las estructuras.

        Retorna una tupla (accion, es_sospechosa).
        """
        accion = Accion(
            id_usuario=id_usuario,
            tipo_accion=tipo_accion,
            timestamp=timestamp,
            contenido=contenido,
        )

        # 1. Almacenar en arreglo dinámico
        self.eventos.append(accion)

        # 2. Actualizar conjunto de usuarios únicos activos
        self.usuarios_activos.add(accion.id_usuario)

        # 3. Registrar en la lista enlazada del usuario
        if accion.id_usuario not in self.usuarios:
            self.usuarios[accion.id_usuario] = Usuario(accion.id_usuario)
        self.usuarios[accion.id_usuario].registrar_accion(accion)

        # 4. Evaluar actividad sospechosa (pila + cola FIFO)
        es_sospechosa = self.moderador.evaluar_accion(accion)

        return accion, es_sospechosa

    def obtener_ultimas_acciones(self, n: int) -> List[Accion]:
        """Recupera rápidamente los últimos N eventos registrados."""
        if n <= 0:
            return []
        return self.eventos[-n:]

    def obtener_historial_usuario(self, id_usuario: str) -> List[Accion]:
        """Consulta el historial cronológico (LinkedList) de un usuario."""
        usuario = self.usuarios.get(id_usuario)
        if usuario is None:
            return []
        return usuario.obtener_historial()

    def revisar_siguiente_sospechosa(self) -> Optional[Accion]:
        """Procesa la siguiente acción en la cola de revisión manual (FIFO)."""
        return self.moderador.revisar_siguiente()

    def obtener_estadisticas(self) -> Dict[str, object]:
        """Genera el reporte de estadísticas globales de la sesión."""
        return {
            "total_acciones": len(self.eventos),
            "cantidad_usuarios_unicos": len(self.usuarios_activos),
            "usuarios_sospechosos": sorted(self.moderador.usuarios_sospechosos),
            "pendientes_en_cola_revision": len(self.moderador.cola_revision),
        }


def ejecutar_demostracion() -> None:
    """Demostración y verificación de todas las funcionalidades del módulo."""
    analizador = AnalizadorActividad(umbral_sospechoso=3)
    base = datetime(2026, 12, 9, 10, 0, 0)

    # 1. Acciones normales de varios usuarios
    analizador.registrar_accion("u_ana", "publicar", "Hola red social", base)
    analizador.registrar_accion("u_luis", "comentar", "Bienvenida Ana", base + timedelta(seconds=10))
    analizador.registrar_accion("u_ana", "reaccionar", None, base + timedelta(seconds=20))
    analizador.registrar_accion("u_maria", "compartir", None, base + timedelta(seconds=30))

    # 2. Actividad sospechosa: u_bot realiza 5 comentarios idénticos consecutivos (> 3)
    for i in range(5):
        _, sospechosa = analizador.registrar_accion(
            "u_bot",
            "comentar",
            "Compra aquí barato",
            base + timedelta(seconds=40 + i),
        )
        assert sospechosa == (i >= 3), "Error en el umbral de detección sospechosa."

    # 3. Otro usuario sospechoso con reacciones repetidas consecutivas
    for i in range(4):
        _, sospechosa = analizador.registrar_accion(
            "u_luis",
            "reaccionar",
            None,
            base + timedelta(seconds=50 + i),
        )
        assert sospechosa == (i >= 3), "Error al detectar reacciones consecutivas."

    # Verificaciones
    ultimas_3 = analizador.obtener_ultimas_acciones(3)
    assert len(ultimas_3) == 3

    historial_ana = analizador.obtener_historial_usuario("u_ana")
    assert len(historial_ana) == 2
    assert historial_ana[0].timestamp <= historial_ana[1].timestamp

    stats = analizador.obtener_estadisticas()
    assert stats["total_acciones"] == 13
    assert stats["cantidad_usuarios_unicos"] == 4
    assert stats["usuarios_sospechosos"] == ["u_bot", "u_luis"]
    assert stats["pendientes_en_cola_revision"] == 3

    print("=== Estadísticas Globales ===")
    for clave, valor in stats.items():
        print(f"- {clave}: {valor}")

    print("\n=== Últimas 3 acciones globales ===")
    for acc in ultimas_3:
        print(f"- {acc}")

    print("\n=== Historial de u_ana (LinkedList) ===")
    for acc in historial_ana:
        print(f"- {acc}")

    print("\n=== Revisión manual en cola FIFO ===")
    orden = 1
    while True:
        pendiente = analizador.revisar_siguiente_sospechosa()
        if pendiente is None:
            break
        print(f"{orden}. Revisando: {pendiente}")
        orden += 1

    assert len(analizador.moderador.cola_revision) == 0
    print("\nTodas las verificaciones finalizaron correctamente.")


if __name__ == "__main__":
    ejecutar_demostracion()