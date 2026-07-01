class SymbolIndex:

    def __init__(self):

        self.functions = {}

        self.classes = {}

    def add_function(self, function):

        self.functions.setdefault(
            function.name,
            []
        ).append(function)

    def add_class(self, cls):

        self.classes.setdefault(
            cls.name,
            []
        ).append(cls)

    def get_functions(self, name):

        return self.functions.get(name, [])

    def get_classes(self, name):

        return self.classes.get(name, [])