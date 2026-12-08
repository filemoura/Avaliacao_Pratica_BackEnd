import click
from flask import Flask, jsonify
from database import init_db, get_db
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp, generate_password_hash

def create_app():
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "troque-esta-chave-em-producao")

    init_db()
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(auth_bp)

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"erro": "Recurso não encontrado"}), 404

    @app.errorhandler(500)
    def internal_error(_):
        return jsonify({"erro": "Erro interno do servidor"}), 500

    @app.cli.command("criar-admin")
    @click.option("--nome", prompt="Nome")
    @click.option("--email", prompt="E-mail")
    @click.password_option()
    def criar_admin(nome, email, password):
        """Cria um usuário administrador para a aplicação."""
        db = get_db()
        try:
            db.execute(
                "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'administrador')",
                (nome, email, generate_password_hash(password))
            )
            db.commit()
            click.echo("Administrador criado com sucesso.")
        except Exception:
            db.rollback()
            raise click.ClickException("Não foi possível criar. Verifique se o e-mail já existe.")
        finally:
            db.close()

    return app

import os
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
