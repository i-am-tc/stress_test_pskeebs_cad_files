import argparse
import logging
import sys
from pathlib import Path

from src.mesh_parser import MeshParser
from src.geometry_analyzer import GeometryAnalyzer
from src.openscad_generator import OpenSCADGenerator

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def convert(input_path: Path, output_dir: Path) -> Path | None:
    if not input_path.exists():
        return None

    mesh = MeshParser.parse_3mf(input_path)
    geometry = GeometryAnalyzer.analyze(mesh)

    if geometry.complexity == "empty":
        return None

    name = input_path.stem
    openscad_code = OpenSCADGenerator.generate(geometry, name)

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{name}.scad"
    output_path.write_text(openscad_code)

    return output_path


def batch_convert(input_dir: Path, output_dir: Path) -> list[Path | None]:
    results: list[Path | None] = []

    model_files = sorted(input_dir.glob("*.model"))
    output_dir.mkdir(parents=True, exist_ok=True)

    for model_file in model_files:
        try:
            result = convert(model_file, output_dir)
            if result is None:
                logger.warning("Skipped empty/invalid mesh: %s", model_file.name)
            results.append(result)
        except Exception as e:
            logger.warning("Failed to process %s: %s", model_file.name, e)
            results.append(None)

    return results


def main():
    parser = argparse.ArgumentParser(
        description="Convert 3MF mesh files to OpenSCAD parametric files"
    )
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to input .model file or directory (with --batch)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output directory for .scad files",
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Process all .model files in input directory",
    )

    args = parser.parse_args()

    if not args.input.exists():
        print(f"Error: Input path not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.batch:
        if not args.input.is_dir():
            print("Error: --batch requires input to be a directory", file=sys.stderr)
            sys.exit(1)

        results = batch_convert(args.input, args.output)
        successful = sum(1 for r in results if r is not None)
        print(f"Processed {successful}/{len(results)} files successfully")

        if successful == 0:
            sys.exit(1)
        sys.exit(0)

    result = convert(args.input, args.output)

    if result is None:
        print(f"Error: Conversion failed for {args.input}", file=sys.stderr)
        sys.exit(1)

    print(f"Generated: {result}")
    sys.exit(0)


if __name__ == "__main__":
    main()
