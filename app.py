from flask import Flask, jsonify, request, render_template


app = Flask(__name__)

@app.route("/")
def index():
    return "Backend para cinema paradiso"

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