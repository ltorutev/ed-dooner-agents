#!/usr/bin/env python
import sys
import warnings

from engineering_team.crew import EngineeringTeam
import engineering_team.patch  # noqa: F401 — applies CrewAI MCP monkey-patch on import
from engineering_team.crew import EngineeringTeam
from .tools.sandbox_tools import reset_sandbox

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

requirements = """
Un sistema sencillo de gestión de cuentas para una plataforma de simulación de operaciones bursátiles.
El sistema debe permitir a los usuarios crear una cuenta, depositar fondos y retirar fondos.
El sistema debe permitir a los usuarios registrar la compra o venta de acciones, indicando la cantidad.
El sistema debe calcular el valor total de la cartera del usuario y las ganancias o pérdidas respecto al depósito inicial.
El sistema debe informar de las posiciones y las ganancias o pérdidas del usuario en cualquier momento.
El sistema debe mostrar las transacciones que haya realizado el usuario a lo largo del tiempo.
Debe impedir que el usuario retire fondos si eso deja el saldo en negativo, compre más acciones de las que puede pagar o venda acciones que no posee.
El sistema dispone de una función get_share_price(symbol), que devuelve el precio actual de una acción, y de una implementación de prueba con precios fijos para AAPL, TSLA y GOOGL.
Si ya se han completado algunas tareas en ejecuciones anteriores, el sistema debe ser capaz de continuar desde donde se quedó sin duplicar ni perder información.
"""

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    inputs = {"requirements": requirements}

    try:
        EngineeringTeam().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {"requirements": requirements}
    try:
        EngineeringTeam().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        EngineeringTeam().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {"requirements": requirements}

    try:
        EngineeringTeam().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "requirements": requirements,
    }

    try:
        result = EngineeringTeam().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
