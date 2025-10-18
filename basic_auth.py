import base64
from typing import Tuple

def make_basic_auth(username: str, password: str) -> str:
    """
    Return the HTTP Basic Authorization header value for the given credentials.
    Example return: "Basic aXNlcm5hbWU6cGFzc3dvcmQ="
    """
    # Combine credentials and encode as bytes
    creds = f"{username}:{password}".encode("utf-8")
    # Base64-encode and decode back to str
    token = base64.b64encode(creds).decode("ascii")
    return f"Basic {token}"

# Example usage:
if __name__ == "__main__":
    user = "4b5674a1-e4c9-454d-b997-e2847df8c7d8"
    pwd = "s3cr3t!"
    auth_header = make_basic_auth(user, pwd)
    print("Authorization header value:")
    print(auth_header)
