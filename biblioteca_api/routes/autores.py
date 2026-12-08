# Desenvolvido por Miguel Moura
from flask import Blueprint, jsonify, request
from database import get_db
from routes.auth import token_required, admin_required

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")

@autores_bp.get("")
@token_required
def listar_autores():
    db = get_db()
    try:
        rows = db.execute("SELECT id, nome, nacionalidade FROM autores ORDER BY id").fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        db.close()

@autores_bp.get("/<int:autor_id>")
@token_required
def consultar_autor(autor_id):
    db = get_db()
    try:
        row = db.execute("SELECT id, nome, nacionalidade FROM autores WHERE id = ?", (autor_id,)).fetchone()
        if row is None:
            return jsonify({"erro": "Autor não encontrado"}), 404
        return jsonify(dict(row)), 200
    finally:
        db.close()

@autores_bp.post("")
@admin_required
def cadastrar_autor():
    data = request.get_json(silent=True) or {}
    nome = data.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    db = get_db()
    try:
        cur = db.execute("INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
                         (nome.strip(), data.get("nacionalidade")))
        db.commit()
        return jsonify({"mensagem": "Autor cadastrado", "id": cur.lastrowid}), 201
    finally:
        db.close()

@autores_bp.put("/<int:autor_id>")
@admin_required
def atualizar_autor(autor_id):
    data = request.get_json(silent=True) or {}
    nome = data.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    db = get_db()
    try:
        cur = db.execute("UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
                         (nome.strip(), data.get("nacionalidade"), autor_id))
        db.commit()
        if cur.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado"}), 404
        return jsonify({"mensagem": "Autor atualizado"}), 200
    finally:
        db.close()

@autores_bp.delete("/<int:autor_id>")
@admin_required
def excluir_autor(autor_id):
    db = get_db()
    try:
        cur = db.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        db.commit()
        if cur.rowcount == 0:
            return jsonify({"erro": "Autor não encontrado"}), 404
        return jsonify({"mensagem": "Autor excluído"}), 200
    except Exception:
        db.rollback()
        return jsonify({"erro": "Não é possível excluir autor que possui livros vinculados"}), 409
    finally:
        db.close()
