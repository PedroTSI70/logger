from flask_restful import Resource
from flask import request
from helpers.logging import logger, logging
from helpers.database import get_conn, row_to_dict, psycopg2

class InstituicoesResources(Resource):
    logger.info("Acesso concedido")
    def get(self):
        try:
            db = get_conn()
            cursor = db.cursor()
            # Parâmetros de paginação
            try:
                page = int(request.args.get('page', 1))
                per_page = int(request.args.get('per_page', 100))
                if page < 1:
                    page = 1
                if per_page < 1 or per_page > 500:
                    per_page = 100
            except Exception:
                page = 1
                per_page = 100
            offset = (page - 1) * per_page
            
            # Consulta paginada
            cursor.execute('SELECT * FROM tb_instituicao LIMIT %s OFFSET %s', (per_page, offset))
            columns = [desc[0] for desc in cursor.description]
            instituicoes = cursor.fetchall()
            instituicoes_dict = [dict(zip(columns, row)) for row in instituicoes]

            # Total de registros
            cursor.execute('SELECT COUNT(*) FROM tb_instituicao')
            total = cursor.fetchone()[0]
            
            return {
                'instituicoes': instituicoes_dict,
                'page': page,
                'per_page': per_page,
                'total': total,
                'total_pages': (total // per_page) + (1 if total % per_page else 0)
            }, 200
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao buscar instituições'}, 500
    
class InstituicaoResourceID(Resource):
    logger.info("Acesso concedido")
    def get(self, id):
        try:
            db = get_conn()
            cursor = db.cursor()
            cursor.execute('SELECT * FROM tb_instituicao WHERE id = %s', (id,))
            instituicao = cursor.fetchone()
            if instituicao is None:
                return {'error': 'Instituição não encontrada'}, 404
            return row_to_dict(cursor, instituicao), 200
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao buscar instituição'}, 500
        
    def put(self, id):
        logger.info("Acesso concedido")
        try:
            data = request.get_json()
            
            if not data:
                return {'error': 'Dados não fornecidos'}, 400
            
            # Validar campos obrigatórios
            no_entidade = data.get('no_entidade')
            co_entidade = data.get('co_entidade')
            nu_ano_censo = data.get('nu_ano_censo')
            
            if not no_entidade or not str(no_entidade).strip():
                return {'error': 'Campo no_entidade é obrigatório'}, 400
            
            if not co_entidade:
                return {'error': 'Campo co_entidade é obrigatório'}, 400
            
            if not nu_ano_censo:
                return {'error': 'Campo nu_ano_censo é obrigatório'}, 400
            
            db = get_conn()
            cursor = db.cursor()
            
            # Verificar se instituição existe
            cursor.execute('SELECT id FROM tb_instituicao WHERE id = %s', (id,))
            if cursor.fetchone() is None:
                return {'error': 'Instituição não encontrada'}, 404
            
            # Atualizar TODOS os campos
            cursor.execute(
                '''UPDATE tb_instituicao 
                SET no_entidade = %s, 
                    co_entidade = %s, 
                    no_uf = %s, 
                    sg_uf = %s,
                    co_uf = %s,
                    no_municipio = %s,
                    co_municipio = %s,
                    no_mesorregiao = %s,
                    co_mesorregiao = %s,
                    no_microrregiao = %s,
                    co_microrregiao = %s,
                    no_regiao = %s,
                    co_regiao = %s,
                    nu_ano_censo = %s,
                    qt_mat_bas = %s,
                    qt_mat_prof = %s,
                    qt_mat_eja = %s,
                    qt_mat_esp = %s,
                    qt_mat_fund = %s,
                    qt_mat_inf = %s,
                    qt_mat_med = %s,
                    qt_mat_zr_na = %s,
                    qt_mat_zr_rur = %s,
                    qt_mat_zr_urb = %s,
                    qt_mat_total = %s
                WHERE id = %s 
                RETURNING *''',
                (
                    str(no_entidade).strip(),
                    co_entidade,
                    data.get('no_uf'),
                    data.get('sg_uf'),
                    data.get('co_uf'),
                    data.get('no_municipio'),
                    data.get('co_municipio'),
                    data.get('no_mesorregiao'),
                    data.get('co_mesorregiao'),
                    data.get('no_microrregiao'),
                    data.get('co_microrregiao'),
                    data.get('no_regiao'),
                    data.get('co_regiao'),
                    nu_ano_censo,
                    data.get('qt_mat_bas'),
                    data.get('qt_mat_prof'),
                    data.get('qt_mat_eja'),
                    data.get('qt_mat_esp'),
                    data.get('qt_mat_fund'),
                    data.get('qt_mat_inf'),
                    data.get('qt_mat_med'),
                    data.get('qt_mat_zr_na'),
                    data.get('qt_mat_zr_rur'),
                    data.get('qt_mat_zr_urb'),
                    data.get('qt_mat_total'),
                    id
                )
            )
            instituicao_atualizada = cursor.fetchone()
            db.commit()
            
            logging.info(f'Instituição atualizada: ID {id}')
            return row_to_dict(cursor, instituicao_atualizada), 200
            
        except psycopg2.IntegrityError as e:
            logging.error(f'Erro de integridade: {e}')
            return {'error': 'Código da entidade já existe para outra instituição'}, 409
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao atualizar instituição'}, 500
        
    def delete(self, id):
        logger.info("Acesso concedido")
        try:
            db = get_conn()
            cursor = db.cursor()
            
            # Verificar se instituição existe
            cursor.execute('SELECT id FROM tb_instituicao WHERE id = %s', (id,))
            if cursor.fetchone() is None:
                return {'error': 'Instituição não encontrada'}, 404
            
            # Deletar
            cursor.execute('DELETE FROM tb_instituicao WHERE id = %s', (id,))
            db.commit()
            
            logging.info(f'Instituição deletada: ID {id}')
            return {'message': 'Instituição deletada com sucesso'}, 200
            
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro ao deletar instituição'}, 500

class InstituicoesRankingResource(Resource):
    def get(self, ano):
        logger.info("Acesso concedido")
        """Retorna ranking das top 10 instituições por ano"""
    
        if ano < 2022 or ano > 2024:
            logging.warning(f'Ano inválido solicitado: {ano}')
            return {'error': 'Ano deve estar entre 2022 e 2024'}, 400
        
        logging.info(f'Buscando ranking para o ano {ano}')
        
        try:
            db = get_conn()
            cursor = db.cursor()
            
            cursor.execute('''
                SELECT 
                    no_entidade,
                    co_entidade,
                    no_uf,
                    sg_uf,
                    co_uf,
                    no_municipio,
                    co_municipio,
                    no_mesorregiao,
                    co_mesorregiao,
                    no_microrregiao,
                    co_microrregiao,
                    nu_ano_censo,
                    no_regiao,
                    co_regiao,
                    qt_mat_bas,
                    qt_mat_prof,
                    qt_mat_eja,
                    qt_mat_esp,
                    qt_mat_fund,
                    qt_mat_inf,
                    qt_mat_med,
                    qt_mat_zr_na,
                    qt_mat_zr_rur,
                    qt_mat_zr_urb,
                    qt_mat_total
                FROM tb_instituicao_ranking
                WHERE nu_ano_censo = %s
                ORDER BY qt_mat_total DESC
                LIMIT 10
            ''', (ano,))
            
            ranking = cursor.fetchall()
            
            if not ranking:
                logging.info(f'Nenhum dado encontrado para o ano {ano}')
                return {'error': f'Nenhum dado encontrado para o ano {ano}'}, 404
            
            # Converter para dicionário e adicionar posição
            resultado = []
            columns = [desc[0] for desc in cursor.description]
            for posicao, row in enumerate(ranking, start=1):
                item = dict(zip(columns, row))
                item['nu_ranking'] = posicao
                resultado.append(item)
            
            logging.info(f'Ranking retornado com sucesso: {len(resultado)} instituições')
            return resultado, 200
        
        except psycopg2.Error as e:
            logging.error(f'Erro PostgreSQL: {e}')
            return {'error': 'Erro interno ao buscar ranking'}, 500
