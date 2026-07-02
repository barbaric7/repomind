from collections import defaultdict


class SymbolIndex:

    def __init__(self):

        self.functions = defaultdict(list)
        self.classes = defaultdict(list)

    def build(self, analysis):

        for function in analysis["functions"]:
            self.functions[function.name].append(function)

        for cls in analysis["classes"]:
            self.classes[cls.name].append(cls)

        return self

    def find_function(self, name):

        return self.functions.get(name, [])

    def find_class(self, name):

        return self.classes.get(name, [])