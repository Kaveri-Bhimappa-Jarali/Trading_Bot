import cli


def test_load_environment_reads_dotenv_from_project_root(tmp_path, monkeypatch):
    env_path = tmp_path / ".env"
    env_path.write_text("API_KEY=test-key\nAPI_SECRET=test-secret\n", encoding="utf-8")

    monkeypatch.setattr(cli, "__file__", str(tmp_path / "cli.py"))
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("API_SECRET", raising=False)

    api_key, api_secret = cli.load_environment()

    assert api_key == "test-key"
    assert api_secret == "test-secret"
