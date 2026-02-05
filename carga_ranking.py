import csv
import sqlite3
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('carga_ranking.log'),
        logging.StreamHandler()
    ]
)

CSV_FILES = {
    2022: 'microdados_ed_basica_2022.csv',
    2023: 'microdados_ed_basica_2023.csv',
    2024: 'microdados_ed_basica_2024.csv',
}

DB_PATH = 'censoescolar.db'
SCHEMA_FILE = 'schema.sql'

def to_int_safe(v):
    """Converte valor para inteiro de forma segura"""
    if v is None or v == '':
        return 0
    s = str(v).strip()
    s = s.replace('.', '').replace(',', '')
    try:
        return int(s)
    except:
        try:
            return int(float(s))
        except:
            return 0

def to_str_safe(v):
    """Converte valor para string de forma segura"""
    return str(v).strip() if v else ''

def inicializar_banco():
    """Cria a tabela tb_instituicao_ranking"""
    logging.info('Inicializando banco de dados...')
    try:
        conn = sqlite3.connect(DB_PATH)
        with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        logging.info('Banco de dados inicializado com sucesso')
    except Exception as e:
        logging.error(f'Erro ao inicializar banco: {e}')
        raise

def calcular_qt_mat_total(row):
    """Calcula o total de matrículas"""
    campos_mat = [
        'QT_MAT_BAS', 'QT_MAT_PROF', 'QT_MAT_EJA', 'QT_MAT_ESP',
        'QT_MAT_FUND', 'QT_MAT_INF', 'QT_MAT_MED'
    ]
    total = sum(to_int_safe(row.get(campo, 0)) for campo in campos_mat)
    return total

def processar_csv(ano, path, conn):
    """Processa um arquivo CSV e insere no banco"""
    logging.info(f'Processando CSV do ano {ano}: {path}')
    
    if not Path(path).exists():
        logging.warning(f'Arquivo não encontrado: {path}')
        return 0, 0
    
    cursor = conn.cursor()
    inseridos = 0
    erros = 0
    
    try:
        with open(path, newline='', encoding='latin-1') as csvfile:
            reader = csv.DictReader(csvfile, delimiter=';')
            
            batch = []
            for i, row in enumerate(reader, start=1):
                try:
                    co_entidade = to_str_safe(row.get('CO_ENTIDADE'))
                    
                    if not co_entidade:
                        erros += 1
                        continue
                    
                    # Extrair todos os campos necessários
                    qt_mat_bas = to_int_safe(row.get('QT_MAT_BAS', 0))
                    qt_mat_prof = to_int_safe(row.get('QT_MAT_PROF', 0))
                    qt_mat_eja = to_int_safe(row.get('QT_MAT_EJA', 0))
                    qt_mat_esp = to_int_safe(row.get('QT_MAT_ESP', 0))
                    qt_mat_fund = to_int_safe(row.get('QT_MAT_FUND', 0))
                    qt_mat_inf = to_int_safe(row.get('QT_MAT_INF', 0))
                    qt_mat_med = to_int_safe(row.get('QT_MAT_MED', 0))
                    qt_mat_zr_na = to_int_safe(row.get('QT_MAT_ZR_NA', 0))
                    qt_mat_zr_rur = to_int_safe(row.get('QT_MAT_ZR_RUR', 0))
                    qt_mat_zr_urb = to_int_safe(row.get('QT_MAT_ZR_URB', 0))
                    
                    # Calcular total
                    qt_mat_total = qt_mat_bas + qt_mat_prof + qt_mat_eja + qt_mat_esp + qt_mat_fund + qt_mat_inf + qt_mat_med
                    
                    dados = (
                        to_str_safe(row.get('NO_ENTIDADE')),
                        co_entidade,
                        to_str_safe(row.get('NO_UF')),
                        to_str_safe(row.get('SG_UF')),
                        to_str_safe(row.get('CO_UF')),
                        to_str_safe(row.get('NO_MUNICIPIO')),
                        to_str_safe(row.get('CO_MUNICIPIO')),
                        to_str_safe(row.get('NO_MESORREGIAO')),
                        to_str_safe(row.get('CO_MESORREGIAO')),
                        to_str_safe(row.get('NO_MICRORREGIAO')),
                        to_str_safe(row.get('CO_MICRORREGIAO')),
                        ano,
                        to_str_safe(row.get('NO_REGIAO')),
                        to_str_safe(row.get('CO_REGIAO')),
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
                    )
                    
                    batch.append(dados)
                    
                    # Commit em lotes de 1000
                    if len(batch) >= 1000:
                        cursor.executemany('''
                            INSERT INTO tb_instituicao_ranking 
                            (no_entidade, co_entidade, no_uf, sg_uf, co_uf, no_municipio, 
                             co_municipio, no_mesorregiao, co_mesorregiao, no_microrregiao,
                             co_microrregiao, nu_ano_censo, no_regiao, co_regiao,
                             qt_mat_bas, qt_mat_prof, qt_mat_eja, qt_mat_esp,
                             qt_mat_fund, qt_mat_inf, qt_mat_med,
                             qt_mat_zr_na, qt_mat_zr_rur, qt_mat_zr_urb, qt_mat_total)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', batch)
                        conn.commit()
                        inseridos += len(batch)
                        logging.info(f'Processadas {i} linhas... (Inseridos: {inseridos})')
                        batch = []
                
                except Exception as e:
                    logging.error(f'Erro na linha {i}: {e}')
                    erros += 1
            
            # Inserir lote final
            if batch:
                cursor.executemany('''
                    INSERT INTO tb_instituicao_ranking 
                    (no_entidade, co_entidade, no_uf, sg_uf, co_uf, no_municipio, 
                     co_municipio, no_mesorregiao, co_mesorregiao, no_microrregiao,
                     co_microrregiao, nu_ano_censo, no_regiao, co_regiao,
                     qt_mat_bas, qt_mat_prof, qt_mat_eja, qt_mat_esp,
                     qt_mat_fund, qt_mat_inf, qt_mat_med,
                     qt_mat_zr_na, qt_mat_zr_rur, qt_mat_zr_urb, qt_mat_total)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', batch)
                conn.commit()
                inseridos += len(batch)
        
        logging.info(f'CSV {ano} concluído: {inseridos} inseridos, {erros} erros')
        return inseridos, erros
    
    except Exception as e:
        logging.error(f'Erro ao processar CSV {ano}: {e}')
        return inseridos, erros

def main():
    """Executa a carga completa"""
    logging.info('=== Iniciando carga de dados para ranking ===')
    
    # Inicializar banco
    inicializar_banco()
    
    # Processar cada CSV
    conn = sqlite3.connect(DB_PATH)
    total_inseridos = 0
    total_erros = 0
    
    for ano, arquivo in CSV_FILES.items():
        inseridos, erros = processar_csv(ano, arquivo, conn)
        total_inseridos += inseridos
        total_erros += erros
    
    conn.close()
    
    logging.info('=== Carga finalizada ===')
    logging.info(f'Total inserido: {total_inseridos}')
    logging.info(f'Total de erros: {total_erros}')

if __name__ == '__main__':
    main()