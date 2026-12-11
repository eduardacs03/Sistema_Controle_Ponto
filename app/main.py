from flask import Flask, request
from app.database import get_db_connection, init_db
from app.regras import calcular_minutos_trabalhados, formatar_horas

def create_app(db_path="ponto.db"):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path
    init_db(db_path)

    @app.route("/funcionarios", methods=["POST"])
    def cadastrar_funcionario():
        nome = request.form["nome"]
        cpf = request.form["cpf"]
        carga_diaria = int(request.form["carga_diaria"])
        carga_semanal = int(request.form["carga_semanal"])

        conn = get_db_connection(app.config["DB_PATH"])
        conn.execute(
            "INSERT INTO funcionarios (nome, cpf, carga_diaria, carga_semanal) VALUES (?, ?, ?, ?)",
            (nome, cpf, carga_diaria, carga_semanal)
        )
        conn.commit()
        conn.close()
        return "Funcionário cadastrado com sucesso", 200

    @app.route("/ponto", methods=["POST"])
    def registrar_ponto():
        dados = {
            "entrada": request.form["entrada"],
            "inicio_intervalo": request.form["inicio_intervalo"],
            "fim_intervalo": request.form["fim_intervalo"],
            "saida": request.form["saida"],
        }
        minutos = calcular_minutos_trabalhados(dados)

        conn = get_db_connection(app.config["DB_PATH"])
        conn.execute(
            """INSERT INTO registros_ponto 
               (funcionario_id, data, entrada, inicio_intervalo, fim_intervalo, saida, minutos_trabalhados)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                int(request.form["funcionario_id"]),
                request.form["data"],
                dados["entrada"],
                dados["inicio_intervalo"],
                dados["fim_intervalo"],
                dados["saida"],
                minutos
            )
        )
        conn.commit()
        conn.close()
        return "Marcação registrada com sucesso", 200

    @app.route("/espelho", methods=["GET"])
    def gerar_espelho():
        func_id = int(request.args["funcionario_id"])
        mes = request.args["mes"].zfill(2)
        ano = request.args["ano"]
        filtro_data = f"{ano}-{mes}-%"

        conn = get_db_connection(app.config["DB_PATH"])
        registros = conn.execute(
            "SELECT * FROM registros_ponto WHERE funcionario_id = ? AND data LIKE ?",
            (func_id, filtro_data)
        ).fetchall()
        conn.close()

        total_minutos = sum(r["minutos_trabalhados"] for r in registros)
        linhas = [f"{r['data']}: {formatar_horas(r['minutos_trabalhados'])}" for r in registros]
        relatorio = "\n".join(linhas) + f"\nTotal: {formatar_horas(total_minutos)}"
        return relatorio, 200

    return app