class Usuario():
    def __init__(self, id, nome, cpf, nascimento):
        self.id = id
        self.nome = nome
        self.cpf = cpf
        self.nascimento = nascimento

    def __repr__(self):
        return f'<Usuario {self.nome}, {self.cpf}, {self.nascimento}>'

    def to_json(self):
        return {"id": self.id, "nome": self.nome, "cpf": self.cpf, "nascimento": self.nascimento}

    @classmethod
    def from_json(cls, d: dict):
        return cls(d.get('id'), d.get('nome'), d.get('cpf'), d.get('nascimento'))