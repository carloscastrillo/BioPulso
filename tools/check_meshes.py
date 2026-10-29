"""Basic exported STL QA: nonzero volume and exactly two faces per mesh edge."""
import re
import struct
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def triangles(path):
    data = path.read_bytes()
    if len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if 84 + count * 50 == len(data):
            for i in range(count):
                values = struct.unpack_from("<12fH", data, 84 + i * 50)
                yield tuple(tuple(round(x, 5) for x in values[j:j + 3]) for j in (3, 6, 9))
            return
    points = [tuple(round(float(x), 5) for x in row) for row in
              re.findall(r"vertex\s+([-+\deE.]+)\s+([-+\deE.]+)\s+([-+\deE.]+)", data.decode("ascii"))]
    if len(points) % 3:
        raise ValueError(f"STL incompleto: {path}")
    for i in range(0, len(points), 3):
        yield tuple(points[i:i + 3])


def main():
    files = sorted((ROOT / "hardware" / "stl").glob("*.stl"))
    if len(files) != 8:
        raise ValueError(f"Se esperaban 8 piezas; hay {len(files)}")
    for path in files:
        edges = Counter()
        vertices = []
        volume = 0
        count = 0
        for a, b, c in triangles(path):
            if len({a, b, c}) != 3:
                raise ValueError(f"Triángulo degenerado: {path.name}")
            count += 1
            vertices.extend((a, b, c))
            for edge in ((a, b), (b, c), (c, a)):
                edges[tuple(sorted(edge))] += 1
            volume += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        if not count or abs(volume) < 1 or any(n != 2 for n in edges.values()):
            raise ValueError(f"Malla abierta/no manifold/vacía: {path.name}")
        bounds = [round(max(v[i] for v in vertices) - min(v[i] for v in vertices), 2) for i in range(3)]
        print(f"{path.name}: {count} caras, volumen {abs(volume):.1f} mm3, envolvente {bounds} mm, aristas cerradas")


if __name__ == "__main__":
    main()
