import os, re, tempfile
from pathlib import Path
import app as civic

civic.BASE = Path(tempfile.mkdtemp())
os.environ["ADMIN_PASSWORD"] = "test-only"
client = civic.app.test_client()


def token():
    return re.search(r'name="token" value="(\w+)"', client.get("/").text).group(1)


def test_register_and_admin():
    data = {"token": token(), "description": "Deep pothole on the road near school", "lat": "9.51", "lon": "77.63"}
    assert "tracking code" in client.post("/", data=data).text
    client.post("/admin", data={"token": token(), "password": "test-only"})
    page = client.get("/admin").text
    assert "Roads" in page and "Deep pothole" in page


if __name__ == "__main__":
    test_register_and_admin()
    print("Test passed")