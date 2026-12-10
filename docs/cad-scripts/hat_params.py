"""Hat (mock-up 46) parameters: every number of the design, plain Python, no FreeCAD.

Robot frame, mm: x forward (body front face x 92.25), y across (body 0..45.5, centre line y 22.75),
z up (body top z 38). Plan: docs/handoff-2026-12-09/HAT-PLAN.md.

Use:  exec(open(path).read())   or   import hat_params as P
"""

# ---------------------------------------------------------------- frame
BODY_FRONT_X = 92.25        # body front face
BODY_TOP_Z = 38.0           # body top = base glue face
CL_Y = 22.75                # centre line
SEAT_Z = 52.0               # base rim top = shell seat

# ---------------------------------------------------------------- base (Hat_Base)
BASE_X = (62.80, 92.25)     # outer box
BASE_Y = (0.25, 45.25)
BASE_Z = (38.0, 52.0)
BASE_WALL = 1.8             # rear and side walls
BASE_FRONT_WALL = 2.4       # front wall (eye holes)
BASE_FLOOR = 1.6
CAV_X = (BASE_X[0] + BASE_WALL, BASE_X[1] - BASE_FRONT_WALL)   # 64.60 .. 89.85
CAV_Y = (BASE_Y[0] + BASE_WALL, BASE_Y[1] - BASE_WALL)         # 2.05 .. 43.45
CAV_Z = (BASE_Z[0] + BASE_FLOOR, BASE_Z[1])                    # 39.6 .. 52 (open top)

RIB_XS = [(69.05, 71.05), (87.05, 89.05)]   # board ribs (rear, front)
RIB_Y = (13.35, 32.15)
RIB_Z = (CAV_Z[0], 42.1)                     # 2.5 tall, board underside sits at 42.1

WINDOW_X = (BASE_X[0], CAV_X[0])             # rear window through the rear wall (cut generously)
WINDOW_Y = (16.25, 29.25)
WINDOW_Z = (41.0, 51.0)

EYE_D = 5.0                                  # LED holes, axis x, through the front wall
EYE_CENTRES = [(10.25, 44.5), (35.25, 44.5)] # (y, z)

CABLE_D = 6.0                                # vertical cable hole, through floor and rear rib
CABLE_XY = (71.0, CL_Y)
CABLE_CUT_Z = (37.0, 43.0)

# lips: upstands on the rim that locate the shell
LIP_Y = (11.65, 33.85)
LIP_Z = (SEAT_Z, 53.5)                       # 1.5 tall
LIP_REAR_X = (63.60, CAV_X[0])               # 63.60 .. 64.60 (inner 1.0 of the rear wall)
LIP_FRONT_X = (CAV_X[1], 90.85)              # 89.85 .. 90.85 (inner 1.0 of the front wall)
LIP_CHAMFER = 0.6                            # 0.6 x 0.6 on the top outer edge
CRUSH_Y = [14.0, CL_Y, 31.5]                 # crush rib centres
CRUSH_W = 0.8                                # in y
CRUSH_PROUD = 0.2                            # out of the lip's outer face
CRUSH_Z = (SEAT_Z, 52.9)

# ---------------------------------------------------------------- shell (Hat_Shell)
# brim: elliptic plan, underside z = SEAT_Z + 6 u^4, u = (y - CL_Y)/26, same for every x
BRIM_C = (77.525, CL_Y)                      # ellipse centre (x, y)
BRIM_A = 27.0                                # semi-axis along x  -> x 50.525 .. 104.525
BRIM_B = 26.0                                # semi-axis along y  -> y -3.25 .. 48.75
BRIM_CURL = 6.0                              # lift at u = 1
BRIM_T = 1.8                                 # thickness, measured vertically
BRIM_U_RANGE = 1.02                          # profile built from u = -1.02 .. 1.02
BRIM_NPTS = 161                              # BSpline points per curve
BRIM_EXTRUDE_X = (45.0, 110.0)
BRIM_CYL_Z = (40.0, 75.0)                    # elliptic cylinder height


def brim_lift(y):
    """Lift of the brim underside above SEAT_Z at y (same for every x)."""
    u = (y - CL_Y) / BRIM_B
    return BRIM_CURL * u ** 4


def brim_under_z(y):
    return SEAT_Z + brim_lift(y)


# crown outer: common of two prisms
CROWN_SIDE = [  # (x, z), x-z plane, swept across y
    (62.8, 52.0), (62.8, 53.8), (64.8, 69.7), (71.6625, 70.5), (78.525, 68.0),
    (85.3875, 70.5), (92.25, 69.7), (92.25, 52.0)]
CROWN_FRONT = [  # (y, z), y-z plane, swept along x
    (9.75, 52.0), (9.75, 53.8), (11.75, 69.7), (17.25, 70.5), (22.75, 68.0),
    (28.25, 70.5), (33.75, 69.7), (35.75, 53.8), (35.75, 52.0)]
CROWN_SIDE_SWEEP_Y = (-10.0, 60.0)
CROWN_FRONT_SWEEP_X = (40.0, 115.0)
CROWN_T = 1.8                                # wall, normal offset
CAVITY_BOTTOM_Z = 45.0                       # inner polygons carried down to here (cuts through the brim)


def offset_polygon(points, t):
    """True parallel offset of an open polyline by t to the RIGHT of the direction of travel.

    For CROWN_SIDE and CROWN_FRONT (traversed bottom-left, over the top, down to bottom-right) right
    is inside. Every segment is moved by t along its normal and neighbours are intersected; the first
    and last points are the moved end points of the first and last segment.
    """
    lines = []
    for (a0, b0), (a1, b1) in zip(points[:-1], points[1:]):
        da, db = a1 - a0, b1 - b0
        L = (da * da + db * db) ** 0.5
        na, nb = db / L, -da / L                     # right-hand normal
        lines.append(((a0 + t * na, b0 + t * nb), (a1 + t * na, b1 + t * nb)))
    out = [lines[0][0]]
    for (p0, p1), (q0, q1) in zip(lines[:-1], lines[1:]):
        r = (p1[0] - p0[0], p1[1] - p0[1])
        s = (q1[0] - q0[0], q1[1] - q0[1])
        den = r[0] * s[1] - r[1] * s[0]
        if abs(den) < 1e-12:                         # collinear neighbours
            out.append(p1)
            continue
        k = ((q0[0] - p0[0]) * s[1] - (q0[1] - p0[1]) * s[0]) / den
        out.append((p0[0] + k * r[0], p0[1] + k * r[1]))
    out.append(lines[-1][1])
    return out


def cavity_polygon(points, t=CROWN_T, z_bottom=CAVITY_BOTTOM_Z):
    """Inner polygon: offset, with the two vertical end segments carried down to z_bottom."""
    p = offset_polygon(points, t)
    p[0] = (p[0][0], z_bottom)
    p[-1] = (p[-1][0], z_bottom)
    return p


CROWN_SIDE_IN = cavity_polygon(CROWN_SIDE)     # inner walls x 64.60 and 90.45 at the band
CROWN_FRONT_IN = cavity_polygon(CROWN_FRONT)   # inner walls y 11.55 and 33.95 at the band
CAV_IN_X = (CROWN_SIDE_IN[0][0], CROWN_SIDE_IN[-1][0])
CAV_IN_Y = (CROWN_FRONT_IN[0][0], CROWN_FRONT_IN[-1][0])

# fork: inner layer of the front wall, holds the camera collar from the front
FORK_X = (88.25, CAV_IN_X[1])               # 88.25 .. 90.45 (2.2)
SLOT_W = 6.6
SLOT_Y = (CL_Y - SLOT_W / 2, CL_Y + SLOT_W / 2)   # 19.45 .. 26.05
SLOT_TOP_C = (CL_Y, 60.0)                   # (y, z) round top centre = lens axis
SLOT_R = SLOT_W / 2                         # 3.3
SLOT_CUT_Z0 = 51.0                          # slot tool starts below the seat
LEADIN_H = 1.2                              # 45 deg lead-in, widens the slot to 9.0 at z 52
LEADIN_W_AT_SEAT = SLOT_W + 2 * LEADIN_H    # 9.0

# back plate: holds the camera from behind
CAM_COLLAR = 4.00                           # Seeed: back face to collar front face
PLAY = 0.20
POCKET = CAM_COLLAR + PLAY                  # 4.20 between plate and fork
PLATE_T = 1.5
PLATE_X = (FORK_X[0] - POCKET - PLATE_T, FORK_X[0] - POCKET)   # 82.55 .. 84.05
NOTCH_Y = (16.25, 29.25)                    # ribbon passes under the plate
NOTCH_TOP_Z = 57.5

# concho and lens hole
LENS_AXIS = (CL_Y, 60.0)                    # (y, z)
CONCHO_R = 6.5
CONCHO_X = (BODY_FRONT_X, 93.45)            # 1.2 proud of the front wall
CONCHO_CHAMFER = 0.4
LENS_CONE_X = (CAV_IN_X[1], CONCHO_X[1])    # 90.45 .. 93.45
LENS_CONE_R = (2.0, 4.75)                   # radius at those two x
LENS_CONE_EXT = 0.05                        # tool extended along the same slope past both ends

# rabbets in the crown's front and rear wall bottoms (take the base's lips), y across the cavity
RABBET_Y = CAV_IN_Y                         # 11.55 .. 33.95
RABBET_REAR = [(63.50, 51.9), (63.50, 53.0), (64.10, 53.6), (64.70, 53.6), (64.70, 51.9)]   # (x, z)
RABBET_FRONT = [(89.75, 51.9), (89.75, 53.6), (90.35, 53.6), (90.95, 53.0), (90.95, 51.9)]  # (x, z)

# ---------------------------------------------------------------- reference parts (not printed)
XIAO_FILE = "/tmp/hat/copies/xiao_esp32s3_sense.FCStd"     # read-only copy, never saved
XIAO_TOP = "XIAO_ESP32S3_Sense_v24"                         # App::Part
XIAO_EXCLUDE = ["Camer_Module", "CameraUpright"]
# Seeed global (X, Y, Z) -> robot; 3x4 rows [R | t]
BOARD_TF = [[-1, 0, 0, 80.55], [0, 0, 1, 28.85], [0, 1, 0, 42.35]]   # x = 80.55-X, y = 28.85+Z, z = 42.35+Y
CAMERA_TF = [[0, 1, 0, 76.30], [0, 0, 1, 29.50], [1, 0, 0, 51.25]]   # x = Y+76.30, y = Z+29.50, z = X+51.25
CAMERA_OBJS = ["Part__Feature101", "Part__Feature102"]              # body ("Camer Module002"), lens
TAIL_OBJ = "Part__Feature099"                                       # stiff flex tail, board transform
CAMERA_EXPECT = {"back_x": 84.25, "collar_front_x": 88.25, "tip_x": 90.01,
                 "axis_yz": (22.75, 60.0), "flex_edge_z": 56.0}

LED_D = 5.0
LED_TIP_X = 95.25                           # hemispherical tip, 3.0 proud of the front face
LED_LEN = 8.6                               # back at 86.65
LED_FLANGE_D = 5.8
LED_FLANGE_T = 1.0
LED_CENTRES = EYE_CENTRES                   # (y, z)

# ---------------------------------------------------------------- outputs
MESH_LIN = 0.03
MESH_ANG = 0.2
