from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)

historico_db = []


def numero(valor):
    return float(str(valor).strip().replace(",", "."))


def calcular(a, operador, b):
    try:
        if operador == "+":
            r = a + b
        elif operador == "-":
            r = a - b
        elif operador == "*":
            r = a * b
        elif operador == "/":
            if b == 0:
                return False, "Não é possível dividir por zero."
            r = a / b
        elif operador == "**":
            if abs(b) > 1000:
                return False, "Expoente muito grande."
            r = a ** b
        else:
            return False, "Operador inválido."
    except OverflowError:
        return False, "Resultado grande demais."

    if isinstance(r, complex):
        return False, "Resultado inválido."
    return True, r


@app.get("/")
def pagina_inicial():
    # Procura o index.html em "templates/" ou na mesma pasta do app.py
    for pasta in (BASE_DIR / "templates", BASE_DIR):
        if (pasta / "index.html").exists():
            return send_from_directory(pasta, "index.html")
    return (
        "Arquivo index.html não encontrado. Coloque-o na mesma pasta do app.py "
        "ou dentro de uma pasta chamada 'templates'.",
        404,
    )


@app.post("/api/calcular")
def api_calcular():
    dados = request.get_json(silent=True) or {}
    try:
        a = numero(dados.get("a"))
        b = numero(dados.get("b"))
        operador = str(dados.get("operador", ""))
    except (TypeError, ValueError):
        return jsonify(ok=False, mensagem="Digite números válidos."), 400

    ok, resultado = calcular(a, operador, b)
    if not ok:
        return jsonify(ok=False, mensagem=resultado), 400

    historico_db.insert(0, {
        "a": a, "operador": operador, "b": b, "resultado": resultado
    })
    del historico_db[30:]
    return jsonify(ok=True, resultado=resultado)


@app.get("/api/historico")
def api_historico():
    return jsonify(ok=True, itens=historico_db)


@app.delete("/api/historico")
def api_limpar_historico():
    historico_db.clear()
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True, port=5001)