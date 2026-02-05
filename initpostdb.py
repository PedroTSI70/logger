import psycopg2
from psycopg2 import OperationalError
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent

def get_connection():
    """Retorna conexão com PostgreSQL."""
    return psycopg2.connect(
        dbname="flaskapp_db",
        user="admin",
        password="admin123",
        host="localhost",
        port="5432"
    )

def create_tables(conn):
    """Cria as tabelas no PostgreSQL."""
    print("📋 Criando as tabelas...")
    
    cursor = conn.cursor()
    
    with open('schema.sql', encoding='utf-8') as f:
        cursor.execute(f.read())
    
    conn.commit()
    cursor.close()
    print("✅ Tabelas criadas!")

def insert_usuario_padrao(conn):
    """Insere usuário padrão."""
    print("👤 Inserindo usuário padrão...")
    
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM tb_usuario")
    count = cursor.fetchone()[0]
    
    if count == 0:
        cursor.execute(
            "INSERT INTO tb_usuario (nome, cpf, nascimento) VALUES (%s, %s, %s)",
            ('João da Silva', '00011122255', '2025-10-30')
        )
        conn.commit()
        print("✅ Usuário padrão inserido!")
    else:
        print("⚠️ Usuários já existem, pulando inserção padrão.")
    
    cursor.close()

def load_instituicoes_2024(conn):
    """Carrega dados de instituições do CSV 2024 para tb_instituicao."""
    csv_file = 'microdados_ed_basica_2024.csv'
    csv_path = BASE / csv_file
    
    if not csv_path.exists():
        print(f"⚠️ Arquivo {csv_file} não encontrado.")
        return
    
    print(f"📂 Carregando {csv_file} para tb_instituicao...")
    
    df = pd.read_csv(csv_path, sep=';', encoding='latin-1', low_memory=False)
    print(f"   Total de registros no CSV: {len(df)}")
    
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tb_instituicao")
    
    count = 0
    errors = 0
    for _, row in df.iterrows():
        try:
            cursor.execute('''
                INSERT INTO tb_instituicao 
                (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (
                str(row.get('CO_ENTIDADE', '')),
                str(row.get('NO_ENTIDADE', '')),
                int(row.get('CO_UF', 0)) if pd.notna(row.get('CO_UF')) else 0,
                int(row.get('CO_MUNICIPIO', 0)) if pd.notna(row.get('CO_MUNICIPIO')) else 0,
                int(row.get('QT_MAT_BAS', 0)) if pd.notna(row.get('QT_MAT_BAS')) else 0,
                int(row.get('QT_MAT_PROF', 0)) if pd.notna(row.get('QT_MAT_PROF')) else 0,
                int(row.get('QT_MAT_ESP', 0)) if pd.notna(row.get('QT_MAT_ESP')) else 0
            ))
            count += 1
        except Exception as e:
            errors += 1
            if errors <= 5:
                print(f"   Erro na linha {count + errors}: {e}")
            continue
    
    conn.commit()
    cursor.close()
    print(f"✅ {count} instituições carregadas! ({errors} erros)")

def load_ranking(conn, csv_file):
    """Carrega dados de ranking de um CSV específico."""
    csv_path = BASE / csv_file
    
    if not csv_path.exists():
        print(f"⚠️ Arquivo {csv_file} não encontrado.")
        return
    
    print(f"📂 Carregando {csv_file} para tb_instituicao_ranking...")
    
    df = pd.read_csv(csv_path, sep=';', encoding='latin-1', low_memory=False)
    print(f"   Total de registros no CSV: {len(df)}")
    
    cursor = conn.cursor()
    
    # Pega o ano do CSV
    ano = df['NU_ANO_CENSO'].iloc[0] if 'NU_ANO_CENSO' in df.columns else 0
    
    # Remove apenas dados do ano específico
    cursor.execute("DELETE FROM tb_instituicao_ranking WHERE nu_ano_censo = %s", (int(ano),))
    
    count = 0
    errors = 0
    for _, row in df.iterrows():
        try:
            qt_mat_total = (
                int(row.get('QT_MAT_BAS', 0) or 0) +
                int(row.get('QT_MAT_PROF', 0) or 0) +
                int(row.get('QT_MAT_EJA', 0) or 0) +
                int(row.get('QT_MAT_ESP', 0) or 0)
            )
            
            cursor.execute('''
                INSERT INTO tb_instituicao_ranking 
                (no_entidade, co_entidade, no_uf, sg_uf, co_uf, no_municipio, co_municipio,
                 no_mesorregiao, co_mesorregiao, no_microrregiao, co_microrregiao,
                 nu_ano_censo, no_regiao, co_regiao,
                 qt_mat_bas, qt_mat_prof, qt_mat_eja, qt_mat_esp, qt_mat_fund, qt_mat_inf, qt_mat_med,
                 qt_mat_zr_na, qt_mat_zr_rur, qt_mat_zr_urb, qt_mat_total)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (
                str(row.get('NO_ENTIDADE', '')),
                str(row.get('CO_ENTIDADE', '')),
                str(row.get('NO_UF', '')),
                str(row.get('SG_UF', '')),
                int(row.get('CO_UF', 0)) if pd.notna(row.get('CO_UF')) else 0,
                str(row.get('NO_MUNICIPIO', '')),
                int(row.get('CO_MUNICIPIO', 0)) if pd.notna(row.get('CO_MUNICIPIO')) else 0,
                str(row.get('NO_MESORREGIAO', '')),
                str(row.get('CO_MESORREGIAO', '')),
                str(row.get('NO_MICRORREGIAO', '')),
                str(row.get('CO_MICRORREGIAO', '')),
                int(row.get('NU_ANO_CENSO', 0)) if pd.notna(row.get('NU_ANO_CENSO')) else 0,
                str(row.get('NO_REGIAO', '')),
                int(row.get('CO_REGIAO', 0)) if pd.notna(row.get('CO_REGIAO')) else 0,
                int(row.get('QT_MAT_BAS', 0)) if pd.notna(row.get('QT_MAT_BAS')) else 0,
                int(row.get('QT_MAT_PROF', 0)) if pd.notna(row.get('QT_MAT_PROF')) else 0,
                int(row.get('QT_MAT_EJA', 0)) if pd.notna(row.get('QT_MAT_EJA')) else 0,
                int(row.get('QT_MAT_ESP', 0)) if pd.notna(row.get('QT_MAT_ESP')) else 0,
                int(row.get('QT_MAT_FUND', 0)) if pd.notna(row.get('QT_MAT_FUND')) else 0,
                int(row.get('QT_MAT_INF', 0)) if pd.notna(row.get('QT_MAT_INF')) else 0,
                int(row.get('QT_MAT_MED', 0)) if pd.notna(row.get('QT_MAT_MED')) else 0,
                int(row.get('QT_MAT_ZR_NA', 0)) if pd.notna(row.get('QT_MAT_ZR_NA')) else 0,
                int(row.get('QT_MAT_ZR_RUR', 0)) if pd.notna(row.get('QT_MAT_ZR_RUR')) else 0,
                int(row.get('QT_MAT_ZR_URB', 0)) if pd.notna(row.get('QT_MAT_ZR_URB')) else 0,
                qt_mat_total
            ))
            count += 1
        except Exception as e:
            errors += 1
            if errors <= 5:
                print(f"   Erro na linha {count + errors}: {e}")
            continue
    
    conn.commit()
    cursor.close()
    print(f"✅ {count} registros de ranking carregados! ({errors} erros)")

def main():
    print("🚀 Iniciando criação das tabelas PostgreSQL...")
    print("=" * 50)
    
    conn = None
    try:
        conn = get_connection()
        print("✅ Conectado ao banco flaskapp_db!")
        print("=" * 50)
        
        # Criar tabelas
        create_tables(conn)
        
        # Inserir usuário padrão
        insert_usuario_padrao(conn)
        
        print("=" * 50)
        print("📊 Carregando dados das instituições...")
        print("=" * 50)
        
        # Carregar tb_instituicao (2024)
        load_instituicoes_2024(conn)
        
        # Carregar tb_instituicao_ranking (2022, 2023, 2024)
        load_ranking(conn, 'microdados_ed_basica_2022.csv')
        load_ranking(conn, 'microdados_ed_basica_2023.csv')
        load_ranking(conn, 'microdados_ed_basica_2024.csv')
        
        print("=" * 50)
        print("🎉 Inicialização concluída com sucesso!")
        
    except OperationalError as e:
        print(f"❌ Falha na conexão: {e}")
        if hasattr(e, 'pgcode'):
            print(f"PostgreSQL Error Code: {e.pgcode}")
    
    except psycopg2.Error as e:
        print(f"❌ Erro psycopg2: {e}")
    
    except Exception as e:
        print(f"❌ Erro geral: {e}")
    
    finally:
        if conn:
            print("🔒 Fechando conexão...")
            conn.close()

if __name__ == "__main__":
    main()