import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


class TestProjectStructure:
    def test_requirements_txt_exists(self):
        req_file = PROJECT_ROOT / "requirements.txt"
        assert req_file.exists(), "requirements.txt not found"

    def test_requirements_txt_contains_trimesh(self):
        req_file = PROJECT_ROOT / "requirements.txt"
        content = req_file.read_text()
        assert "trimesh" in content.lower(), "trimesh not in requirements.txt"

    def test_requirements_txt_contains_numpy(self):
        req_file = PROJECT_ROOT / "requirements.txt"
        content = req_file.read_text()
        assert "numpy" in content.lower(), "numpy not in requirements.txt"

    def test_src_package_exists(self):
        src_init = PROJECT_ROOT / "src" / "__init__.py"
        assert src_init.exists(), "src/__init__.py not found"

    def test_tests_package_exists(self):
        tests_init = PROJECT_ROOT / "tests" / "__init__.py"
        assert tests_init.exists(), "tests/__init__.py not found"

    def test_openscad_output_directory_exists(self):
        openscad_dir = PROJECT_ROOT / "openscad"
        assert openscad_dir.exists(), "openscad/ directory not found"

    def test_src_importable(self):
        result = subprocess.run(
            [sys.executable, "-c", "import src"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, f"import src failed: {result.stderr}"
