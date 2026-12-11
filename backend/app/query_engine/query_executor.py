from tree_sitter import Query, QueryCursor


class QueryExecutor:

    @staticmethod
    def execute(language, tree, query_source):

        query = Query(language, query_source)
 
        cursor = QueryCursor(query)

        return cursor.captures(tree.root_node)