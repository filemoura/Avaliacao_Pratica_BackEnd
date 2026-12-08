# Desenvolvido por Miguel Moura
import os
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

auth_bp = Blueprint("auth", __name__)

def token_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"erro": "Token ausente. Use Authorization: Bearer <token>"}), 401
        try:
            payload = jwt.decode(
                parts[1],
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"]
            )
            g.usuario = {"id": payload["sub"], "perfil": payload["perfil"], "nome": payload["nome"]}
        except (jwt.InvalidTokenError, KeyError, TypeError):
            return jsonify({"erro": "Token inválido ou expirado"}), 401
        return func(*args, **kwargs)
    return wrapper

def admin_required(func):
    @wraps(func)
    @token_required
    def wrapper(*args, **kwargs):
        if g.usuario["perfil"] != "administrador":
            return jsonify({"erro": "Acesso permitido apenas para administradores"}), 403
        return func(*args, **kwargs)
    return wrapper

@auth_bp.post("/cadastro")
def cadastro():
    data = request.get_json(silent=True) or {}
    nome = data.get("nome")
    email = data.get("email")
    senha = data.get("senha")
    if not all(isinstance(v, str) and v.strip() for v in (nome, email, senha)):
        return jsonify({"erro": "Nome, e-mail e senha são obrigatórios"}), 400
    if len(senha) < 6:
        return jsonify({"erro": "A senha deve ter pelo menos 6 caracteres"}), 400

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'usuario')",
            (nome.strip(), email.strip().lower(), generate_password_hash(senha))
        )
        db.commit()
        return jsonify({"mensagem": "Usuário cadastrado", "id": cursor.lastrowid, "perfil": "usuario"}), 201
    except Exception as exc:
        db.rollback()
        if "UNIQUE constraint failed" in str(exc):
            return jsonify({"erro": "E-mail já cadastrado"}), 409
        return jsonify({"erro": "Não foi possível cadastrar o usuário"}), 400
    finally:
        db.close()

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email, senha = data.get("email"), data.get("senha")
    if not email or not senha:
        return jsonify({"erro": "E-mail e senha são obrigatórios"}), 400

    db = get_db()
    try:
        user = db.execute("SELECT * FROM usuarios WHERE email = ?", (email.strip().lower(),)).fetchone()
    finally:
        db.close()
    if user is None or not check_password_hash(user["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas"}), 401

    now = datetime.now(timezone.utc)
    token = jwt.encode({
        "sub": user["id"],
        "nome": user["nome"],
        "perfil": user["perfil"],
        "iat": now,
        "exp": now + timedelta(hours=2)
    }, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token, "tipo": "Bearer", "expira_em": "2 horas"}), 200

@auth_bp.get("/perfil")
@token_required
def perfil():
    return jsonify(g.usuario), 200
