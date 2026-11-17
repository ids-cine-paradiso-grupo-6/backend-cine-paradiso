from flask import Blueprint, jsonify
from mysql.connector import Error

from src.services.estadisticas_service import obtener_estadisticas
from src.utils import error, limpiar_registro

estadisticas_bp = Blueprint("estadisticas", __name__)


@estadisticas_bp.route("/estadisticas", methods=["GET"])
def get_estadisticas():
    try:
        resultado = obtener_estadisticas()
        return jsonify(limpiar_registro(resultado)), 200
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudieron calcular las estadísticas", str(exc), 500)