from app.services.symbol_service import SymbolService


class CallIndex:

    @staticmethod
    def resolve(analysis):

        symbol_index = SymbolService.build_index(
            analysis
        )

        resolved = []

        for call in analysis["calls"]:

            targets = symbol_index.find_function(
                call.callee
            )

            resolved.append(
                {
                    "call": call,
                    "targets": targets,
                }
            )

        return resolved