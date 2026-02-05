from flask_restful import Resource

class HomeResources(Resource):
    def get(self):
        return '{"versão":"2.0.0"}', 200