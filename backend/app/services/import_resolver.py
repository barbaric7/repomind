from app.services.symbol_index import SymbolIndex


class ImportResolver:

    @staticmethod
    def resolve(imports, symbol_index):

        resolved = []

        for imp in imports:

            symbols = symbol_index.get_classes(
                imp.module.split(".")[-1]
            )

            resolved.append(
                {
                    "import": imp,
                    "targets": symbols,
                }
            )

        return resolved