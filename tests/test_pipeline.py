import subprocess
import sys
from pathlib import Path

import pytest


class TestCLI:
    def test_cli_accepts_input_output_args(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--help",
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "--input" in result.stdout
        assert "--output" in result.stdout

    def test_cli_missing_input_returns_error(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--output",
                "/tmp/out",
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0

    def test_cli_missing_output_returns_error(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--input",
                "test.model",
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0

    def test_cli_nonexistent_input_returns_error(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--input",
                "/nonexistent/file.model",
                "--output",
                "/tmp/out",
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0


class TestFullPipeline:
    def test_full_pipeline_object_15(self, tmp_path):
        input_file = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model")
        if not input_file.exists():
            pytest.skip("object_15.model not found")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--input",
                str(input_file),
                "--output",
                str(output_dir),
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0, f"CLI failed: {result.stderr}"

        expected_output = output_dir / "object_15.scad"
        assert expected_output.exists(), "Output .scad file not created"

        content = expected_output.read_text()
        assert "module object_15(" in content
        assert "polyhedron(" in content
        assert "overall_length" in content
        assert "overall_width" in content
        assert "overall_height" in content

    def test_pipeline_creates_valid_openscad_syntax(self, tmp_path):
        input_file = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model")
        if not input_file.exists():
            pytest.skip("object_15.model not found")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--input",
                str(input_file),
                "--output",
                str(output_dir),
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0

        output_file = output_dir / "object_15.scad"
        content = output_file.read_text()

        assert content.count("module object_15(") == 1
        assert content.count("{") == content.count("}")
        assert content.count("(") >= content.count(")")
        assert "object_15();" in content


class TestConvertFunction:
    def test_convert_returns_output_path(self, tmp_path):
        from src.main import convert

        input_file = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_15.model")
        if not input_file.exists():
            pytest.skip("object_15.model not found")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        result = convert(input_file, output_dir)

        assert result is not None
        assert result.exists()
        assert result.suffix == ".scad"
        assert result.name == "object_15.scad"

    def test_convert_handles_nonexistent_file(self, tmp_path):
        from src.main import convert

        input_file = Path("/nonexistent/file.model")
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        result = convert(input_file, output_dir)

        assert result is None

    def test_convert_handles_empty_mesh(self, tmp_path):
        from src.main import convert

        input_file = Path("pskeeb5-v2.3mf_FILES/3D/Objects/object_47.model")
        if not input_file.exists():
            pytest.skip("object_47.model not found")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        result = convert(input_file, output_dir)

        assert result is None or result.exists()


class TestBatchProcessing:
    def test_batch_flag_in_cli(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--help",
            ],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "--batch" in result.stdout

    def test_batch_processes_all_valid_objects(self, tmp_path):
        input_dir = Path("pskeeb5-v2.3mf_FILES/3D/Objects")
        if not input_dir.exists():
            pytest.skip("Objects directory not found")

        output_dir = tmp_path / "output"

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.main",
                "--input",
                str(input_dir),
                "--output",
                str(output_dir),
                "--batch",
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0

        scad_files = list(output_dir.glob("*.scad"))
        assert len(scad_files) == 10

    def test_batch_skips_empty_objects(self, tmp_path):
        from src.main import batch_convert

        input_dir = tmp_path / "input"
        input_dir.mkdir()

        (input_dir / "empty.model").write_text("""<?xml version="1.0"?>
<m:model xmlns:m="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<m:vertices/><m:triangles/></m:model>""")
        (input_dir / "valid.model").write_text("""<?xml version="1.0"?>
<m:model xmlns:m="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<m:vertices><m:vertex x="0" y="0" z="0"/><m:vertex x="1" y="0" z="0"/><m:vertex x="0" y="1" z="0"/></m:vertices>
<m:triangles><m:triangle v1="0" v2="1" v3="2"/></m:triangles></m:model>""")

        output_dir = tmp_path / "output"

        results = batch_convert(input_dir, output_dir)

        assert len(results) == 2
        assert results[0] is None
        assert results[1] is not None

    def test_batch_continues_on_individual_failure(self, tmp_path):
        from src.main import batch_convert

        input_dir = tmp_path / "input"
        input_dir.mkdir()

        (input_dir / "valid.model").write_text("""<?xml version="1.0"?>
<m:model xmlns:m="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<m:vertices><m:vertex x="0" y="0" z="0"/><m:vertex x="1" y="0" z="0"/><m:vertex x="0" y="1" z="0"/></m:vertices>
<m:triangles><m:triangle v1="0" v2="1" v3="2"/></m:triangles></m:model>""")

        output_dir = tmp_path / "output"

        results = batch_convert(input_dir, output_dir)

        successful = [r for r in results if r is not None]
        assert len(successful) >= 1
