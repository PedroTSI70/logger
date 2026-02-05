class InstituicaoEnsino():

    def __init__(self, codigo, nome, co_uf, co_municipio, qt_mat_bas, qt_mat_prof, qt_mat_eja, qt_mat_esp):
        self.codigo = codigo
        self.nome = nome
        self.co_uf = co_uf
        self.co_municipio = co_municipio
        self.qt_mat_bas = qt_mat_bas
        self.qt_mat_prof = qt_mat_prof
        self.qt_mat_eja = qt_mat_eja
        self.qt_mat_esp = qt_mat_esp

    def __repr__(self):
        return f'<InstituicaoEnsino {self.codigo}>'

    def to_json(self):
        return {"codigo": self.codigo, "nome": self.nome, "co_uf": self.co_uf, "co_municipio": self.co_municipio, "qt_mat_bas": self.qt_mat_bas, "qt_mat_prof": self.qt_mat_prof, "qt_mat_eja": self.qt_mat_eja, "qt_mat_esp": self.qt_mat_esp}
    # classmethod serve para criar uma InstituicaoEnsino a partir de um dicionário JSON
    @classmethod
    def from_json(cls, d: dict):
        # Alguns dados podem não ter esse campo, por isso o default 0
        qt_mat_eja = d.get('qt_mat_eja', 0)
        return cls(d.get('codigo'), d.get('nome'), d.get('co_uf'), d.get('co_municipio'), d.get('qt_mat_bas'), d.get('qt_mat_prof'), qt_mat_eja, d.get('qt_mat_esp'))