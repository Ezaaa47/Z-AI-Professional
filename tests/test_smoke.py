def test_project_layout():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    assert (root / "run.py").exists()
    assert (root / "app" / "services" / "ai_service.py").exists()
