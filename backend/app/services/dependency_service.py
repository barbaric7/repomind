from app.index.dependency_index import DependencyIndex


class DependencyService:

    @staticmethod
    def build_index(analysis):

        return DependencyIndex().build(analysis)