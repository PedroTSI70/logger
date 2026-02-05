from flask import request, jsonify
from models.InstituicaoEnsino import InstituicaoEnsino
from helpers.data import getInstituicoesEnsino, saveInstituicoesEnsino
from helpers.application import app, api
from pathlib import Path
import json
import logging

from resources.HomeResource import HomeResources
from resources.UsuariosResource import UsuariosResources
from resources.UsuariosResource import UsuariosResourceID
from resources.InstituicoesResource import InstituicoesResources
from resources.InstituicoesResource import InstituicaoResourceID
from resources.InstituicoesResource import InstituicoesRankingResource

api.add_resource(HomeResources, '/')
api.add_resource(UsuariosResources, '/postgres/usuarios')
api.add_resource(UsuariosResourceID, '/postgres/usuarios/<int:id>')
api.add_resource(InstituicoesResources, '/postgres/instituicoes')
api.add_resource(InstituicaoResourceID, '/postgres/instituicoes/<int:id>')
api.add_resource(InstituicoesRankingResource, '/postgres/ranking/<int:ano>')


BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / 'data'
USERS_FILE = DATA_DIR / 'usuarios.json'
IES_FILE = DATA_DIR / 'instituicoesensino.json'

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def read_json_file(file_path):
    """Lê um arquivo JSON e retorna seu conteúdo."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def write_json_file(file_path, data):
    """Escreve dados em um arquivo JSON."""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def row_to_dict(cursor, row):
    """Converte uma linha do cursor PostgreSQL em dicionário."""
    if row is None:
        return None
    columns = [desc[0] for desc in cursor.description]
    return dict(zip(columns, row))

def rows_to_dict(cursor, rows):
    """Converte múltiplas linhas do cursor PostgreSQL em lista de dicionários."""
    columns = [desc[0] for desc in cursor.description]
    return [dict(zip(columns, row)) for row in rows]


### Usuarios CRUD (arquivo JSON)


@app.get('/usuarios')
def get_usuarios():
    users = read_json_file(USERS_FILE)
    return jsonify(users), 200


@app.get('/usuarios/<int:uid>')
def get_usuario(uid: int):
    users = read_json_file(USERS_FILE)
    user = next((u for u in users if u.get('id') == uid), None)
    if user is None:
        return {'error': 'Usuario não encontrado'}, 404
    return jsonify(user), 200


@app.post('/usuarios')
def create_usuario():
    data = request.get_json()
    if not data or not data.get('nome') or not data.get('cpf') or not data.get('nascimento'):
        return {'error': 'payload inválido, campos obrigatórios: nome, cpf, nascimento'}, 400

    users = read_json_file(USERS_FILE)
    next_id = max((u.get('id', 0) for u in users), default=0) + 1
    new_user = {'id': next_id, 'nome': data['nome'], 'cpf': data['cpf'], 'nascimento': data['nascimento']}
    users.append(new_user)
    write_json_file(USERS_FILE, users)
    return jsonify(new_user), 201


@app.put('/usuarios/<int:uid>')
def update_usuario(uid: int):
    data = request.get_json()
    if not data:
        return {'error': 'payload inválido'}, 400
    users = read_json_file(USERS_FILE)
    for i, u in enumerate(users):
        if u.get('id') == uid:
            for k in ('nome', 'cpf', 'nascimento'):
                if k in data:
                    u[k] = data[k]
            users[i] = u
            write_json_file(USERS_FILE, users)
            return jsonify(u), 200
    return {'error': 'Usuario não encontrado'}, 404


@app.delete('/usuarios/<int:uid>')
def delete_usuario(uid: int):
    users = read_json_file(USERS_FILE)
    new_users = [u for u in users if u.get('id') != uid]
    if len(new_users) == len(users):
        return {'error': 'Usuario não encontrado'}, 404
    write_json_file(USERS_FILE, new_users)
    return '', 204


### Instituições de Ensino CRUD (arquivo JSON)


@app.get('/instituicoesensino')
def list_instituicoes():
    ies = getInstituicoesEnsino()
    ies_json = [ie.to_json() for ie in ies]
    return jsonify(ies_json), 200


@app.get('/instituicoesensino/<codigo>')
def get_instituicao_by_codigo(codigo: str):
    ies = getInstituicoesEnsino()
    ie = next((i for i in ies if str(i.codigo) == str(codigo)), None)
    if ie is None:
        return {'error': 'Instituição não encontrada'}, 404
    return jsonify(ie.to_json()), 200


@app.post('/instituicoesensino')
def create_instituicao():
    data = request.get_json()
    if not data or not data.get('codigo') or not data.get('nome'):
        return {'error': 'payload inválido, campos obrigatórios: codigo, nome'}, 400
    ies = getInstituicoesEnsino()
    if any(str(i.codigo) == str(data['codigo']) for i in ies):
        return {'error': 'Instituição com esse codigo já existe'}, 409
    ie = InstituicaoEnsino.from_json(data)
    ies.append(ie)
    saveInstituicoesEnsino(ies)
    return jsonify(ie.to_json()), 201


@app.put('/instituicoesensino/<codigo>')
def update_instituicao(codigo: str):
    data = request.get_json()
    if not data:
        return {'error': 'payload inválido'}, 400
    ies = getInstituicoesEnsino()
    for i, inst in enumerate(ies):
        if str(inst.codigo) == str(codigo):
            for k in ('nome', 'co_uf', 'co_municipio', 'qt_mat_bas', 'qt_mat_prof', 'qt_mat_eja', 'qt_mat_esp'):
                if k in data:
                    setattr(inst, k, data[k])
            ies[i] = inst
            saveInstituicoesEnsino(ies)
            return jsonify(inst.to_json()), 200
    return {'error': 'Instituição não encontrada'}, 404


@app.delete('/instituicoesensino/<codigo>')
def delete_instituicao(codigo: str):
    ies = getInstituicoesEnsino()
    new_ies = [i for i in ies if str(i.codigo) != str(codigo)]
    if len(new_ies) == len(ies):
        return {'error': 'Instituição não encontrada'}, 404
    saveInstituicoesEnsino(new_ies)
    return '', 204


### Rotas PostgreSQL
### Definidas em resources/UsuariosResource.py e resources/InstituicoesResource.py   

if __name__ == '__main__':
    app.run(debug=True)