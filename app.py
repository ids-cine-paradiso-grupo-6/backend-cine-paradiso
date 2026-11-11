from flask import Flask, jsonify, render_template
from dotenv import load_dotenv
from flask_cors import CORS

from src.routes.locales_salas_routes import locales_salas_bp
from src.routes.servicios_routes import servicios_bp
from src.routes.peliculas_routes import peliculas_bp
from src.routes.funciones_routes import funciones_bp
from src.routes.peliculas_routes import peliculas_bp
from src.routes.compras import compras_bp
from src.routes.estadisticas_routes import estadisticas_bp
from src.routes.auth_routes import auth_bp
from src.routes.usuarios_routes import usuarios_bp
from src.routes.peliculas_routes import peliculas_bp

load_dotenv()

def create_app():
	app = Flask(__name__)
	CORS(app)
	app.json.sort_keys = False

	app.register_blueprint(locales_salas_bp)
	app.register_blueprint(servicios_bp)
	app.register_blueprint(funciones_bp)
	app.register_blueprint(peliculas_bp)
	app.register_blueprint(compras_bp)
	app.register_blueprint(estadisticas_bp)
	app.register_blueprint(auth_bp)
	app.register_blueprint(usuarios_bp)

	@app.errorhandler(404)
	def not_found(_error):
		return jsonify({"errors": [{
			"code": "RECURSO_NO_ENCONTRADO",
			"message": "El recurso no existe",
			"level": "error",
			"description": "La ruta o el identificador solicitado no existe"
		}]}), 404

	@app.errorhandler(405)
	def method_not_allowed(_error):
		return jsonify({"errors": [{
			"code": "METODO_NO_PERMITIDO",
			"message": "Método HTTP no permitido",
			"level": "error",
			"description": "La ruta no admite el método HTTP recibido"
		}]}), 405

	@app.errorhandler(400)
	def bad_request(exc):
		# Sin esto, los abort(400) de los validadores caerían en el handler de Exception y darían 500.
		return jsonify({"errors": [{
			"code": "ERROR_VALIDACION",
			"message": "Solicitud inválida",
			"level": "error",
			"description": exc.description
		}]}), 400

	@app.errorhandler(Exception)
	def internal_error(error):
		return jsonify({"errors": [{
			"code": "ERROR_INTERNO",
			"message": str(error),
			"level": "error",
			"description": "El servidor no pudo completar la solicitud"
		}]}), 500
	
	return app


app = create_app()

#el preview lo uso para que sean visibles los templates durante el desarrollo
#despues puede ser borrado
@app.route("/preview/<nombre_mail>")
def preview_mail(nombre_mail):
	return render_template(
		f"emails/{nombre_mail}.html",
		nombre="usuario 1",
		#TODO poner url bien
		url_login="https://www.google.com",
	)

if __name__ == "__main__":
	app.run(debug=True, port=5000)