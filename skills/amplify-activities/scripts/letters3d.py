# 3D 그래프의 보는 방향과, 선분으로 그린 점 이름(3D에는 점의 이름표가 안 나온다. component-recipes.md '3D 그래프')
#   rotation(-65, 30)  → graph의 worldRotation3D에 넣을 수 9개. 방위각과 올려본각(도)
#   letter('P', ('0','0','h'), (-65,30), (0,0.62)) → segment(…) 식 하나(LaTeX). 점의 좌표 식을 그대로 쓰므로 점을 따라 움직인다
#     off: 화면에서 오른쪽·위로 옮길 만큼, size: 글자 크기. lineWidth는 1.6쯤. 처음 방향에서만 바로 읽힌다
# 있는 글자: A B H O P Q (O는 활동에 쓴 것과 같고, 여섯 글자 모두 데스모스 3D 계산기에서 바로 읽힘을 봄). 다른 글자는 GLYPH에 선분의 목록으로 더한다(가로 -0.4~0.4, 세로 -0.5~0.5)
import math


def _axes(az, el):
    a, e = math.radians(az), math.radians(el)
    r = (-math.sin(a), math.cos(a), 0)                                              # 화면의 오른쪽
    f = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))         # 보는 사람 쪽
    u = (f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0])   # 화면의 위
    return r, f, u


def rotation(az, el):
    r, f, u = _axes(az, el)
    return [round(x, 6) for x in (-f[0], -r[0], u[0], -f[1], -r[1], u[1], -f[2], -r[2], u[2])]


def _path(*p):
    return list(zip(p, p[1:]))


_ring = [(0.36 * math.cos(2 * math.pi * i / 14), 0.5 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
_bowl = _path((-0.3, 0.5), (0.05, 0.5), (0.27, 0.4), (0.33, 0.23), (0.27, 0.06), (0.05, -0.04), (-0.3, -0.04))
_low = _path((0.05, -0.04), (0.3, -0.12), (0.36, -0.27), (0.3, -0.42), (0.05, -0.5), (-0.3, -0.5))
_stem = [((-0.3, -0.5), (-0.3, 0.5))]
GLYPH = {
    'O': _path(*_ring, _ring[0]),
    'P': _stem + _bowl,
    'B': _stem + _bowl + _low,
    'A': _path((-0.36, -0.5), (0, 0.5), (0.36, -0.5)) + [((-0.23, -0.14), (0.23, -0.14))],
    'H': _stem + [((0.3, -0.5), (0.3, 0.5)), ((-0.3, 0), (0.3, 0))],
}
GLYPH['Q'] = GLYPH['O'] + [((0.08, -0.18), (0.42, -0.58))]


def letter(ch, at, view, off=(0, 0.62), size=0.66):
    r, f, u = _axes(*view)

    def end(k):
        c = []
        for i in range(3):   # 0.5·f: 점에 가리지 않게 보는 쪽으로 조금 당김
            v = [round(r[i] * (off[0] + size * s[k][0]) + u[i] * (off[1] + size * s[k][1]) + 0.5 * f[i], 3) for s in GLYPH[ch]]
            c.append(at[i] + '+\\left[' + ','.join(map(str, v)) + '\\right]')
        return '\\left(' + ','.join(c) + '\\right)'
    return '\\operatorname{segment}\\left(' + end(0) + ',' + end(1) + '\\right)'


if __name__ == '__main__':
    print(rotation(-65, 30))
    print(letter('O', ('k', '0', '0'), (-65, 30), (-0.05, 0.74)))
