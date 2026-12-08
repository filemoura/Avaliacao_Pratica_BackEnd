# Desenvolvido por Miguel Moura
from flask import Blueprint, jsonify, request
from database import get_db
from routes.auth import token_required, admin_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")

CONSULTA = """
SELECT l.id, l.titulo, l.ano, l.autor_id,
       a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
FROM livros l
JOIN autores a ON a.id = l.autor_id
"""

@livros_bp.get("")
@token_required
def listar_livros():
    db = get_db()
    try:
        rows = db.execute(CONSULTA + " ORDER BY l.id").fetchall()
        return jsonify([dict(row) for row in rows]), 200
    finally:
        db.close()

@livros_bp.get("/<int:livro_id>")
@token_required
def consultar_livro(livro_id):
    db = get_db()
    try:
        row = db.execute(CONSULTA + " WHERE l.id = ?", (livro_id,)).fetchone()
        if row is None:
            return jsonify({"erro": "Livro não encontrado"}), 404
        return jsonify(dict(row)), 200
    finally:
        db.close()

@livros_bp.post("")
@admin_required
def cadastrar_livro():
    data = request.get_json(silent=True) or {}
    titulo, autor_id = data.get("titulo"), data.get("autor_id")
    if not isinstance(titulo, str) or not titulo.strip() or autor_id is None:
        return jsonify({"erro": "Título e autor_id são obrigatórios"}), 400
    db = get_db()
    try:
        autor = db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
        if autor is None:
            return jsonify({"erro": "Autor informado não existe"}), 404
        cur = db.execute("INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
                         (titulo.strip(), data.get("ano"), autor_id))
        db.commit()
        return jsonify({"mensagem": "Livro cadastrado", "id": cur.lastrowid}), 201
    except (ValueError, TypeError):
        db.rollback()
        return jsonify({"erro": "Dados inválidos"}), 400
    finally:
        db.close()

@livros_bp.put("/<int:livro_id>")
@admin_required
def atualizar_livro(livro_id):
    data = request.get_json(silent=True) or {}
    titulo, autor_id = data.get("titulo"), data.get("autor_id")
    if not isinstance(titulo, str) or not titulo.strip() or autor_id is None:
        return jsonify({"erro": "Título e autor_id são obrigatórios"}), 400
    db = get_db()
    try:
        if db.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone() is None:
            return jsonify({"erro": "Livro não encontrado"}), 404
        if db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
            return jsonify({"erro": "Autor informado não existe"}), 404
        db.execute("UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
                   (titulo.strip(), data.get("ano"), autor_id, livro_id))
        db.commit()
        return jsonify({"mensagem": "Livro atualizado"}), 200
    except (ValueError, TypeError):
        db.rollback()
        return jsonify({"erro": "Dados inválidos"}), 400
    finally:
        db.close()

@livros_bp.delete("/<int:livro_id>")
@admin_required
def excluir_livro(livro_id):
    db = get_db()
    try:
        cur = db.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        db.commit()
        if cur.rowcount == 0:
            return jsonify({"erro": "Livro não encontrado"}), 404
        return jsonify({"mensagem": "Livro excluído"}), 200
    finally:
        db.close()
