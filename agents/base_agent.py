"""
Clase base para todos los agentes del sistema.
Define la interfaz común: run(context) -> dict
"""

from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Interfaz común para todos los agentes."""

    @abstractmethod
    def run(self, context: dict) -> dict:
        """
        Ejecuta el agente con el contexto dado.

        Args:
            context: diccionario con los datos de entrada del agente.

        Returns:
            diccionario con los resultados del agente.
        """
