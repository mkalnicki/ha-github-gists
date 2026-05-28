from homeassistant.components.application_credentials import AuthorizationServer


def authorization_server() -> AuthorizationServer:
    return AuthorizationServer(
        authorize_url="https://github.com/login/oauth/authorize",
        token_url="https://github.com/login/oauth/access_token",
    )
