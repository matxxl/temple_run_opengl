import numpy as np

def create_plan():
    p0 = (0, 0, 0)
    p1 = (1, 0, 0)
    p2 = (1, 1, 0)
    p3 = (0, 1, 0)

    n0 = (0, 0, 1)
    n1 = (0, 0, 1)
    n2 = (0, 0, 1)
    n3 = (0, 0, 1)

    c0 = (1, 0, 0)
    c1 = (0, 1, 0)
    c2 = (0, 0, 1)
    c3 = (1, 1, 0)

    uv0 = (0, 0)
    uv1 = (1, 0)
    uv2 = (1, 1)
    uv3 = (0, 1)

    sommets = np.concatenate([
        p0, n0, c0, uv0,
        p1, n1, c1, uv1,
        p2, n2, c2, uv2, 
        p3, n3, c3, uv3]).astype(np.float32)
    
    # fait une translation de 0.5 pour que le plan soit centré autour de l'origine
    sommets = sommets.reshape(-1, 11)
    sommets[:, 0:2] -= 0.5  # x, y, z

    f0 = (0, 1, 2)
    f1 = (0, 2, 3)
    index = np.array((f0, f1), np.uint32)    
    return sommets, index

def create_cube():
    p0 = (0, 0, 1)
    p1 = (1, 0, 1)
    p2 = (1, 1, 1)
    p3 = (0, 1, 1)
    n0 = (0, 0, 1)
    n1 = (0, 0, 1)
    n2 = (0, 0, 1)
    n3 = (0, 0, 1)
    c0 = (1, 0, 0)
    c1 = (1, 0, 0)
    c2 = (1, 0, 0)
    c3 = (1, 0, 0)
    uv0 = (0, 0)
    uv1 = (1, 0)
    uv2 = (1, 1)
    uv3 = (0, 1)
    p4 = (1, 0, 0)
    p5 = (0, 0, 0)
    p6 = (0, 1, 0)
    p7 = (1, 1, 0)
    n4 = (0, 0, -1)
    n5 = (0, 0, -1)
    n6 = (0, 0, -1)
    n7 = (0, 0, -1)
    c4 = (0, 1, 0)
    c5 = (0, 1, 0)
    c6 = (0, 1, 0)
    c7 = (0, 1, 0)
    uv4 = (0, 0)
    uv5 = (1, 0)
    uv6 = (1, 1)
    uv7 = (0, 1)
    p8 = (1, 0, 1)
    p9 = (1, 0, 0)
    p10 = (1, 1, 0)
    p11 = (1, 1, 1)
    n8 = (1, 0, 0)
    n9 = (1, 0, 0)
    n10 = (1, 0, 0)
    n11 = (1, 0, 0)
    c8 = (0, 0, 1)
    c9 = (0, 0, 1)
    c10 = (0, 0, 1)
    c11 = (0, 0, 1)
    uv8 = (0, 0)
    uv9 = (1, 0)
    uv10 = (1, 1)
    uv11 = (0, 1)
    p12 = (0, 0, 0)
    p13 = (0, 0, 1)
    p14 = (0, 1, 1)
    p15 = (0, 1, 0)
    n12 = (-1, 0, 0)
    n13 = (-1, 0, 0)
    n14 = (-1, 0, 0)
    n15 = (-1, 0, 0)
    c12 = (1, 1, 0)
    c13 = (1, 1, 0)
    c14 = (1, 1, 0)
    c15 = (1, 1, 0)
    uv12 = (0, 0)
    uv13 = (1, 0)
    uv14 = (1, 1)
    uv15 = (0, 1)
    p16 = (0, 1, 1)
    p17 = (1, 1, 1)
    p18 = (1, 1, 0)
    p19 = (0, 1, 0)
    n16 = (0, 1, 0)
    n17 = (0, 1, 0)
    n18 = (0, 1, 0)
    n19 = (0, 1, 0)
    c16 = (0, 1, 1)
    c17 = (0, 1, 1)
    c18 = (0, 1, 1)
    c19 = (0, 1, 1)
    uv16 = (0, 0)
    uv17 = (1, 0)
    uv18 = (1, 1)
    uv19 = (0, 1)
    p20 = (0, 0, 0)
    p21 = (1, 0, 0)
    p22 = (1, 0, 1)
    p23 = (0, 0, 1)
    n20 = (0, -1, 0)
    n21 = (0, -1, 0)
    n22 = (0, -1, 0)
    n23 = (0, -1, 0)
    c20 = (1, 0, 1)
    c21 = (1, 0, 1)
    c22 = (1, 0, 1)
    c23 = (1, 0, 1)
    uv20 = (0, 0)
    uv21 = (1, 0)
    uv22 = (1, 1)
    uv23 = (0, 1)
    sommets = np.concatenate([
        p0, n0, c0, uv0,
        p1, n1, c1, uv1,
        p2, n2, c2, uv2,
        p3, n3, c3, uv3,
        p4, n4, c4, uv4,
        p5, n5, c5, uv5,
        p6, n6, c6, uv6,
        p7, n7, c7, uv7,
        p8, n8, c8, uv8,
        p9, n9, c9, uv9,
        p10, n10, c10, uv10,
        p11, n11, c11, uv11,
        p12, n12, c12, uv12,
        p13, n13, c13, uv13,
        p14, n14, c14, uv14,
        p15, n15, c15, uv15,
        p16, n16, c16, uv16,
        p17, n17, c17, uv17,
        p18, n18, c18, uv18,
        p19, n19, c19, uv19,
        p20, n20, c20, uv20,
        p21, n21, c21, uv21,
        p22, n22, c22, uv22,
        p23, n23, c23, uv23]).astype(np.float32)

    # fait une translation de 0.5 pour que le cube soit centré autour de l'origine
    sommets = sommets.reshape(-1, 11)
    sommets[:, 0:3] -= 0.5  # x, y, z

    f0 = (0, 1, 2)
    f1 = (0, 2, 3)
    f2 = (4, 5, 6)
    f3 = (4, 6, 7)
    f4 = (8, 9, 10)
    f5 = (8, 10, 11)
    f6 = (12, 13, 14)
    f7 = (12, 14, 15)
    f8 = (16, 17, 18)
    f9 = (16, 18, 19)
    f10 = (20, 21, 22)
    f11 = (20, 22, 23)
    index = np.array((f0, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11), np.uint32)
    return sommets, index

def create_sphere(radius=1.0, lat_segments=16, lon_segments=32):
    vertices = []
    indices = []
    for i in range(lat_segments + 1):
        theta = np.pi * i / lat_segments
        sin_theta = np.sin(theta)
        cos_theta = np.cos(theta)
        for j in range(lon_segments + 1):
            phi = 2 * np.pi * j / lon_segments
            sin_phi = np.sin(phi)
            cos_phi = np.cos(phi)
            # Position (x, y, z)
            x = radius * sin_theta * cos_phi
            y = radius * cos_theta
            z = radius * sin_theta * sin_phi
            # Normale (normée car sphère unitaire)
            nx = sin_theta * cos_phi
            ny = cos_theta
            nz = sin_theta * sin_phi
            # Texture coordinates (u, v)
            u = j / lon_segments
            v = i / lat_segments
            r, g, b = 1.0, 1.0, 1.0
            # Interlaced vertex: position, normal, color, uv
            vertex = [x, y, z, nx, ny, nz, r, g, b, u, v]
            vertices.append(vertex)
    # Faces
    for i in range(lat_segments):
        for j in range(lon_segments):
            a = i * (lon_segments + 1) + j
            b = a + lon_segments + 1
            indices.append((a, b, a + 1))
            indices.append((a + 1, b, b + 1))
    return np.array(vertices, dtype=np.float32), np.array(indices, dtype=np.uint32)