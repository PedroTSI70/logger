import csv
import sqlite3

# Leitura do CSV
dados = []
with open('microdados_ed_basica_2023.csv', newline='', encoding='latin-1') as csvfile:
    reader = csv.DictReader(csvfile, delimiter=';')
    for row in reader:
        dados.append(row)

# Inserção no banco de dados SQLite
conn = sqlite3.connect('censoescolar.db')
cursor = conn.cursor()

for row in dados:
    codigo = row['CO_ENTIDADE']
    nome = row['NO_ENTIDADE']
    co_uf = row['CO_UF']
    co_municipio = row['CO_MUNICIPIO']
    qt_mat_bas = row['QT_MAT_BAS']
    qt_mat_prof = row['QT_MAT_PROF']
    qt_mat_esp = row['QT_MAT_ESP']
    
    cursor.execute(
        "INSERT INTO tb_instituicao (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_esp)
    )

conn.commit()
conn.close()

print("Dados inseridos com sucesso!")