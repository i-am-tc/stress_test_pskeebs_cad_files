from dataclasses import dataclass, field
import numpy as np
import trimesh

from src.mesh_parser import MeshData


@dataclass
class CylinderFeature:
    axis: str
    center: tuple[float, float]
    radius: float
    height: float
    type: str


@dataclass
class AnalyzedGeometry:
    bounding_box: tuple[float, float, float]
    mesh: MeshData | None = None
    cylinders: list[CylinderFeature] = field(default_factory=list)
    complexity: str = "simple"


class GeometryAnalyzer:
    RADIUS_TOLERANCE = 0.5

    @classmethod
    def analyze(cls, mesh: MeshData) -> AnalyzedGeometry:
        if len(mesh.vertices) == 0:
            return AnalyzedGeometry(bounding_box=(0.0, 0.0, 0.0), complexity="empty")

        vertices = np.array(mesh.vertices)
        bbox = cls._compute_bounding_box(vertices)
        complexity = cls._classify_complexity(len(mesh.vertices))

        tmesh = trimesh.Trimesh(vertices=vertices, faces=mesh.triangles)
        cylinders = cls._detect_cylinders(tmesh)

        return AnalyzedGeometry(
            bounding_box=bbox,
            mesh=mesh,
            complexity=complexity,
            cylinders=cylinders,
        )

    @classmethod
    def _detect_cylinders(cls, tmesh: trimesh.Trimesh) -> list[CylinderFeature]:
        cylinders = []

        try:
            tmesh.fix_normals()

            for axis_idx, axis_name in enumerate(["x", "y", "z"]):
                axis_cylinders = cls._find_cylinders_along_axis(
                    tmesh, axis_idx, axis_name
                )
                cylinders.extend(axis_cylinders)

            cylinders = cls._deduplicate_cylinders(cylinders)

        except Exception:
            pass

        return cylinders

    @classmethod
    def _find_cylinders_along_axis(
        cls, tmesh: trimesh.Trimesh, axis_idx: int, axis_name: str
    ) -> list[CylinderFeature]:
        cylinders = []
        cross_axes = [i for i in range(3) if i != axis_idx]

        normals = tmesh.face_normals
        centers = tmesh.triangles_center

        radial_faces = []
        for face_idx, (normal, center) in enumerate(zip(normals, centers)):
            axial_component = abs(normal[axis_idx])
            radial_component = np.sqrt(
                normal[cross_axes[0]] ** 2 + normal[cross_axes[1]] ** 2
            )

            if radial_component > 0.7 and axial_component < 0.5:
                nx_2d = float(normal[cross_axes[0]])
                ny_2d = float(normal[cross_axes[1]])
                if abs(nx_2d) > 0.95 or abs(ny_2d) > 0.95:
                    continue

                radial_faces.append(
                    {
                        "idx": face_idx,
                        "center_2d": (
                            float(center[cross_axes[0]]),
                            float(center[cross_axes[1]]),
                        ),
                        "normal_2d": (nx_2d, ny_2d),
                        "z": float(center[axis_idx]),
                    }
                )

        if not radial_faces:
            return cylinders

        clusters = cls._cluster_radial_faces(radial_faces)

        for cluster in clusters:
            if len(cluster) < 3:
                continue

            cylinder = cls._fit_cylinder_from_cluster(
                cluster, axis_name, axis_idx, tmesh
            )
            if cylinder:
                cylinders.append(cylinder)

        return cylinders

    @classmethod
    def _cluster_radial_faces(cls, faces: list[dict]) -> list[list[dict]]:
        if not faces:
            return []

        clusters = []
        used = set()

        for i, face in enumerate(faces):
            if i in used:
                continue

            cluster = [face]
            used.add(i)

            cx, cy = face["center_2d"]
            nx, ny = face["normal_2d"]

            for j, other in enumerate(faces):
                if j in used:
                    continue

                ocx, ocy = other["center_2d"]
                onx, ony = other["normal_2d"]

                center_dist = np.sqrt((cx - ocx) ** 2 + (cy - ocy) ** 2)
                normal_dot = abs(nx * onx + ny * ony)

                if center_dist < 2.0 and normal_dot > 0.8:
                    cluster.append(other)
                    used.add(j)

            if len(cluster) >= 3:
                clusters.append(cluster)

        return clusters

    @classmethod
    def _fit_cylinder_from_cluster(
        cls, cluster: list[dict], axis_name: str, axis_idx: int, tmesh: trimesh.Trimesh
    ) -> CylinderFeature | None:
        if len(cluster) < 3:
            return None

        centers_2d = np.array([f["center_2d"] for f in cluster])
        normals_2d = np.array([f["normal_2d"] for f in cluster])

        center, radius = cls._fit_circle_least_squares(centers_2d)

        if radius < 0.5:
            return None

        offsets = centers_2d - center
        distances = np.sqrt(offsets[:, 0] ** 2 + offsets[:, 1] ** 2)
        directions = offsets / (distances[:, np.newaxis] + 1e-10)

        dot_products = np.sum(normals_2d * directions, axis=1)
        is_hole = np.mean(dot_products) < 0

        height = float(tmesh.bounds[1, axis_idx] - tmesh.bounds[0, axis_idx])

        return CylinderFeature(
            axis=axis_name,
            center=cls._round_tuple((float(center[0]), float(center[1])), 2),
            radius=round(float(radius), 2),
            height=round(height, 2),
            type="hole" if is_hole else "boss",
        )

    @classmethod
    def _fit_circle_least_squares(cls, points: np.ndarray) -> tuple[np.ndarray, float]:
        x = points[:, 0]
        y = points[:, 1]

        x_m = np.mean(x)
        y_m = np.mean(y)

        u = x - x_m
        v = y - y_m

        Suu = np.sum(u * u)
        Svv = np.sum(v * v)
        Suv = np.sum(u * v)
        Suuu = np.sum(u * u * u)
        Svvv = np.sum(v * v * v)
        Suvv = np.sum(u * v * v)
        Svuu = np.sum(v * u * u)

        A = np.array([[Suu, Suv], [Suv, Svv]])
        B = np.array([0.5 * (Suuu + Suvv), 0.5 * (Svvv + Svuu)])

        try:
            uc, vc = np.linalg.solve(A, B)
        except np.linalg.LinAlgError:
            return np.array([x_m, y_m]), 1.0

        xc = x_m + uc
        yc = y_m + vc

        radii = np.sqrt((x - xc) ** 2 + (y - yc) ** 2)
        radius = np.mean(radii)

        return np.array([xc, yc]), radius

    @classmethod
    def _deduplicate_cylinders(
        cls, cylinders: list[CylinderFeature]
    ) -> list[CylinderFeature]:
        if not cylinders:
            return cylinders

        unique = []
        for cyl in cylinders:
            is_duplicate = False
            for existing in unique:
                if (
                    cyl.axis == existing.axis
                    and abs(cyl.radius - existing.radius) < cls.RADIUS_TOLERANCE
                    and cls._distance_2d(cyl.center, existing.center)
                    < cls.RADIUS_TOLERANCE
                ):
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique.append(cyl)

        return unique

    @classmethod
    def _distance_2d(cls, p1: tuple[float, float], p2: tuple[float, float]) -> float:
        return np.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    @classmethod
    def _round_tuple(cls, t: tuple[float, float], decimals: int) -> tuple[float, float]:
        return (round(t[0], decimals), round(t[1], decimals))

    @classmethod
    def _compute_bounding_box(cls, vertices: np.ndarray) -> tuple[float, float, float]:
        if len(vertices) == 1:
            return (0.0, 0.0, 0.0)

        mins = vertices.min(axis=0)
        maxs = vertices.max(axis=0)
        dims = maxs - mins
        return (
            round(float(dims[0]), 2),
            round(float(dims[1]), 2),
            round(float(dims[2]), 2),
        )

    @classmethod
    def _classify_complexity(cls, vertex_count: int) -> str:
        if vertex_count == 0:
            return "empty"
        elif vertex_count < 1000:
            return "simple"
        else:
            return "moderate"
