from app.index.symbol_index import SymbolIndex


class SymbolService:

    @staticmethod
    def build_index(analysis):

        return SymbolIndex().build(analysis)