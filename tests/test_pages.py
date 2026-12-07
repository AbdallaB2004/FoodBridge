import pytest

@pytest.mark.parametrize(
    "path",
    ["/", "/login", "/register", "/listings", "/admin"],
)
def test_page_loads(client, path):
    assert client.get(path).status_code == 200


def test_add_listing_needs_login(client):
    # /listings/add is for logged-in donors only (FB-E2 / FOOD-5), so a
    # visitor who isn't logged in gets sent to the login page instead.
    response = client.get("/listings/add")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]