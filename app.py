"""Aplikasi Flask IEEE Citation Checker (sitasi + daftar pustaka)."""

from flask import Flask, jsonify, render_template, request

from DFA_Dapus import check_dapus
from DFA_sitasi import check_text as check_sitasi

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/sitasi", methods=["POST"])
def api_sitasi():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = request.form.to_dict() if request.form else {}
    teks = data.get("teks", "")
    if not isinstance(teks, str):
        teks = str(teks)
    # Selalu pecah per kalimat, lalu jejak tiap kalimat.
    return jsonify(check_sitasi(teks, mode="kalimat"))


@app.route("/api/dapus", methods=["POST"])
def api_dapus():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = request.form.to_dict() if request.form else {}
    teks = data.get("teks", "")
    if not isinstance(teks, str):
        teks = str(teks)
    return jsonify(check_dapus(teks))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
