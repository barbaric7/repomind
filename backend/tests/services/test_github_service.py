"""Tests for URL validation & clone error handling (Phase 1 + 10)."""

import pytest

from app.core.exceptions import InvalidRepositoryURL, RepositoryNotFound
from app.services.github_service import parse_repo_name, repository_path


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://github.com/pallets/flask", "flask"),
        ("https://github.com/pallets/flask.git", "flask"),
        ("https://github.com/pallets/flask/", "flask"),
        ("https://github.com/a-b/c.d-e", "c.d-e"),
    ],
)
def test_valid_urls(url, expected):
    assert parse_repo_name(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "github.com/pallets/flask",
        "http://github.com/pallets/flask",
        "https://gitlab.com/pallets/flask",
        "https://github.com/onlyowner",
        "not a url",
        "",
        "https://github.com/owner/repo/extra/path",
    ],
)
def test_invalid_urls(url):
    with pytest.raises(InvalidRepositoryURL):
        parse_repo_name(url)


def test_repository_path_missing():
    with pytest.raises(RepositoryNotFound):
        repository_path("definitely-not-cloned-repo-xyz")
