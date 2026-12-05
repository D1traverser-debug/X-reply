from x_reply.discover import DEFAULT_SEARCH_QUERY, resolve_search_query


def test_empty_repository_variable_uses_default_query():
    assert resolve_search_query("") == DEFAULT_SEARCH_QUERY
    assert resolve_search_query(None) == DEFAULT_SEARCH_QUERY


def test_explicit_query_is_preserved():
    assert resolve_search_query("from:example python") == "from:example python"
