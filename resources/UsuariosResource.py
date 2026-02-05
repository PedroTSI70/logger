from flask_restful import Resource
from flask import request
from helpers.logging import logger, logging
from helpers.database import get_conn, rows_to_dict, row_to_dict, psycopg2

class UsuariosResources(Resource):
    def get(self):
        logger.info("Acesso concedido")
        try:
            db = get_conn()
            cursor = db.cursor()
            cursor.execute('SELECT * FROM tb_usuario')
            usuarios = cursor.fetchall()
            return rows_to_dict(cursor, usuarios), 200
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao buscar usuários'}, 500
        
    def post(self):
        logger.info("Acesso concedido")
        try:
            data = request.get_json()
            
            if not data:
                return {'error': 'Dados não fornecidos'}, 400
            
            nome = data.get('nome')
            cpf = data.get('cpf')
            nascimento = data.get('nascimento')
            
            # Validações
            if not nome or not str(nome).strip():
                return {'error': 'Campo nome é obrigatório'}, 400
            
            if not cpf or len(str(cpf)) != 11 or not str(cpf).isdigit():
                return {'error': 'CPF deve conter 11 dígitos numéricos'}, 400
            
            if not nascimento:
                return {'error': 'Campo nascimento é obrigatório'}, 400
            
            # Inserir no banco
            db = get_conn()
            cursor = db.cursor()
            cursor.execute(
                '''INSERT INTO tb_usuario (nome, cpf, nascimento) 
                VALUES (%s, %s, %s) 
                RETURNING id, nome, cpf, nascimento''',
                (str(nome).strip(), cpf, nascimento)
            )
            novo_usuario = cursor.fetchone()
            db.commit()
            
            logging.info(f'Usuário criado: {nome}')
            return row_to_dict(cursor, novo_usuario), 201
            
        except psycopg2.IntegrityError as e:
            logging.error(f'Erro de integridade: {e}')
            return {'error': 'CPF já cadastrado'}, 409
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao criar usuário'}, 500
     
class UsuariosResourceID(Resource):
    def get(self, id):
        logger.info("Acesso concedido")
        try:
            db = get_conn()
            cursor = db.cursor()
            cursor.execute('SELECT * FROM tb_usuario WHERE id = %s', (id,))
            usuario = cursor.fetchone()
            if usuario is None:
                return {'error': 'Usuário não encontrado'}, 404
            return row_to_dict(cursor, usuario), 200
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao buscar usuário'}, 500

    def put(self, id):
        logger.info("Acesso concedido")
        try:
            data = request.get_json()
            
            if not data:
                return {'error': 'Dados não fornecidos'}, 400
            
            nome = data.get('nome')
            cpf = data.get('cpf')
            nascimento = data.get('nascimento')
            
            # Validações
            if not nome or not str(nome).strip():
                return {'error': 'Campo nome é obrigatório'}, 400
            
            if not cpf or len(str(cpf)) != 11 or not str(cpf).isdigit():
                return {'error': 'CPF deve conter 11 dígitos numéricos'}, 400
            
            if not nascimento:
                return {'error': 'Campo nascimento é obrigatório'}, 400
            
            db = get_conn()
            cursor = db.cursor()

            # Verificar se usuário existe
            cursor.execute('SELECT id FROM tb_usuario WHERE id = %s', (id,))
            if cursor.fetchone() is None:
                return {'error': 'Usuário não encontrado'}, 404
            
            # Atualizar
            cursor.execute(
                '''UPDATE tb_usuario 
                   SET nome = %s, cpf = %s, nascimento = %s 
                   WHERE id = %s 
                   RETURNING id, nome, cpf, nascimento''',
                (str(nome).strip(), cpf, nascimento, id)
            )
            usuario_atualizado = cursor.fetchone()
            db.commit()
            
            logging.info(f'Usuário atualizado: ID {id}')
            return row_to_dict(cursor, usuario_atualizado), 200
            
        except psycopg2.IntegrityError as e:
            logging.error(f'Erro de integridade: {e}')
            return {'error': 'CPF já cadastrado para outro usuário'}, 409
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao atualizar usuário'}, 500
        
    def delete(self, id):
        logger.info("Acesso concedido")
        try:
            db = get_conn()
            cursor = db.cursor()
            
            # Verificar se usuário existe
            cursor.execute('SELECT id FROM tb_usuario WHERE id = %s', (id,))
            if cursor.fetchone() is None:
                return {'error': 'Usuário não encontrado'}, 404
            
            # Deletar
            cursor.execute('DELETE FROM tb_usuario WHERE id = %s', (id,))
            db.commit()
            
            logging.info(f'Usuário deletado: ID {id}')
            return {'message': 'Usuário deletado com sucesso'}, 200
            
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao deletar usuário'}, 500