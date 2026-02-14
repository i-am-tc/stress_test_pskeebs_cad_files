from pathlib import Path

from src.splitter.models import HoleData


class SCADWriter:
    @classmethod
    def write(
        cls,
        filepath: Path,
        name: str,
        holes: list[HoleData],
        length: float,
        width: float,
        height: float = 20.0,
    ) -> None:
        lines = cls._generate_header(name)
        lines.extend(cls._generate_dimensions(length, width, height))
        lines.extend(cls._generate_holes(holes))
        filepath.write_text("\n".join(lines))

    @classmethod
    def _generate_header(cls, name: str) -> list[str]:
        return [
            f"// Part: {name}",
            "// Generated from object_9 split",
            "// Dimensions rounded to 0.01mm precision",
            "",
            "// ========== EDITABLE PARAMETERS ==========",
        ]

    @classmethod
    def _generate_dimensions(
        cls, length: float, width: float, height: float
    ) -> list[str]:
        return [
            f"overall_length = {length:.2f};    // X dimension",
            f"overall_width = {width:.2f};      // Y dimension",
            f"overall_height = {height:.2f};      // Z dimension",
        ]

    @classmethod
    def _generate_holes(cls, holes: list[HoleData]) -> list[str]:
        lines: list[str] = []
        for new_id, hole in enumerate(holes, start=1):
            lines.extend(
                [
                    f"hole_{new_id}_diameter = {hole.diameter:.2f};    // Hole {new_id} diameter",
                    f"hole_{new_id}_x = {hole.x:.2f};      // Hole {new_id} X position",
                    f"hole_{new_id}_y = {hole.y:.2f};      // Hole {new_id} Y position",
                ]
            )
        return lines
