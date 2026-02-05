from models.InstituicaoEnsino import InstituicaoEnsino
from pathlib import Path
import json

DATA_DIR = Path(__file__).resolve().parent.parent.parent / 'data'
IES_FILE = DATA_DIR / 'instituicoesensino.json'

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

def getInstituicoesEnsino():
    """Lê as instituições do arquivo JSON e retorna uma lista de objetos InstituicaoEnsino."""
    instituicoesEnsino = []
    instituicoesEnsinoJson = read_json_file(IES_FILE)

    # Conversão para o objeto de InstituicaoEnsino.
    for instituicaoEnsinoJson in instituicoesEnsinoJson:
        ie = InstituicaoEnsino.from_json(instituicaoEnsinoJson)
        instituicoesEnsino.append(ie)

    return instituicoesEnsino


def saveInstituicoesEnsino(instituicoes):
    """Recebe iterável de InstituicaoEnsino ou dicionários e salva no arquivo JSON."""
    out = []
    for i in instituicoes:
        if hasattr(i, 'to_json'):
            out.append(i.to_json())
        else:
            out.append(i)
    write_json_file(IES_FILE, out)
