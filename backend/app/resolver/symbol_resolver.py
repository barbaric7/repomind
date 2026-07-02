from app.services.symbol_service import SymbolService


class SymbolResolver:

    @staticmethod
    def resolve_function(
        analysis,
        name: str,
    ):

        index = SymbolService.build_index(
            analysis
        )

        return index.find_function(name)

    @staticmethod
    def resolve_class(
        analysis,
        name: str,
    ):

        index = SymbolService.build_index(
            analysis
        )

        return index.find_class(name)