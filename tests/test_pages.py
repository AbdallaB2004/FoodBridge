import pytest

# Every public page should load. Add your new pages to the list as you build them.


@pytest.mark.parametrize(
    "path",
    ["/", "/login", "/register", "/listings", "/listings/add", "/admin"],
)
def test_page_loads(client, path):
    assert client.get(path).status_code == 200


def test_unknown_page_gives_404(client):
    assert client.get("/not-a-page").status_code == 404
