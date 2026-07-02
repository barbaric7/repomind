from collections import defaultdict


class DependencyIndex:

    def __init__(self):

        self.imports = defaultdict(list)

    def build(self, analysis):

        for imp in analysis["imports"]:

            self.imports[imp.module].append(
                imp
            )

        return self

    def find(self, module):

        return self.imports.get(
            module,
            [],
        )