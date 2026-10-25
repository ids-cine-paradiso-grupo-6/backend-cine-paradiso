from flask import Flask, jsonify, request


app = Flask(__name__)

@app.route("/")
def index():
    return "Backend para cinema paradiso"

if __name__ == "__main__":
    app.run(debug=True, port=5000)