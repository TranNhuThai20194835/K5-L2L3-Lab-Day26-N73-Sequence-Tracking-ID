"""Ghép tệp của các thành viên và liệt kê chỗ chưa thống nhất.

Windows:
    python tools/ghep.py nop_bai/p1/1.json nop_bai/p1/2.json nop_bai/p1/3.json nop_bai/p1/4.json --goc cvat/d26_nhom_backup.zip --ra nhom_p1.zip --bao-cao khac_biet_p1.csv

macOS / Linux:
    python3 tools/ghep.py nop_bai/p1/1.json nop_bai/p1/2.json nop_bai/p1/3.json nop_bai/p1/4.json --goc cvat/d26_nhom_backup.zip --ra nhom_p1.zip --bao-cao khac_biet_p1.csv

Thứ tự tệp là thứ tự người 1, 2, ... trong bảng chia khúc. Mỗi tệp là annotations.json lấy từ
Backup Task (hoặc chính tệp .zip backup). Kết quả là một tệp backup mới (.zip) kèm tệp .json cùng tên:
Create from backup là mở được. Thêm --track ở Phase 2 để ghép theo gid.

Ghép nội bộ nhóm 73 theo TEAM.md (giữ thứ tự Thái, Tùng, Học):
    python tools/ghep.py nop_bai/p2/1.json nop_bai/p2/2.json nop_bai/p2/3.json --nhom-73 --track --goc cvat/d26_nhom_backup.zip --ra nhom_p2.zip --bao-cao khac_biet_p2.csv
"""
import argparse
import csv
import json
import math
import sys
import zipfile
from pathlib import Path

# Chia theo số khối (không theo số frame) để mỗi người gán lượng gần bằng nhau; khúc kề nhau gối 1 frame.
CHIA = {4: [(0, 4), (4, 9), (9, 15), (15, 24)],
        5: [(0, 3), (3, 7), (7, 11), (11, 16), (16, 24)],
        6: [(0, 3), (3, 6), (6, 9), (9, 12), (12, 17), (17, 24)]}

# Hai frame gối 6 và 12 chỉ áp dụng cho phân công của nhóm 73.
CHIA_NHOM_73 = [(0, 6), (6, 12), (12, 24)]


def doc(path):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            if "annotations.json" not in z.namelist():
                raise ValueError(f"{path}: tệp .zip không có annotations.json")
            data = json.loads(z.read("annotations.json"))
    else:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if isinstance(data, list):
        if not data:
            raise ValueError(f"{path}: tệp annotations.json rỗng ([])")
        data = data[0]
    if not isinstance(data, dict):
        raise ValueError(f"{path}: không đúng định dạng đối tượng CVAT annotations.json")
    return data


def thuoc_tinh(*rows):
    return {a.get("name", str(a.get("spec_id"))): str(a.get("value", "")) for row in rows for a in row.get("attributes", [])}


def khoi(document, stop_frame=24, *, giu_keyframe=False):
    """Mặc định nội suy các khối đang hiện. Chế độ giữ keyframe đọc cả mốc Outside."""
    out = []
    for s in document.get("shapes", []):
        if s["type"] == "cuboid":
            out.append(dict(frame=s["frame"], label=s["label"], p=s["points"], gid=thuoc_tinh(s).get("gid", "").strip(),
                            track=None, shape=s))
    for t, track in enumerate(document.get("tracks", [])):
        keys = sorted(track["shapes"], key=lambda s: s["frame"])
        for i, s in enumerate(keys):
            # Giữ dữ liệu gốc khi một Track có keyframe ở hai khúc khác nhau.
            # Nội suy từng khúc riêng có thể kéo vị trí cũ đến tận frame nối.
            if giu_keyframe:
                out.append(dict(frame=s["frame"], label=track["label"], p=s["points"],
                                gid=thuoc_tinh(track, s).get("gid", "").strip(), track=t, shape=s))
                continue
            if s.get("outside"):
                continue
            has_next = i + 1 < len(keys)
            end = keys[i + 1]["frame"] if has_next else stop_frame + 1
            interp = has_next and not keys[i + 1].get("outside")
            for frame in range(s["frame"], end):
                p = s["points"]
                if interp:
                    k = (frame - s["frame"]) / (end - s["frame"])
                    q = keys[i + 1]["points"]
                    p = [a + k * (b - a) for a, b in zip(p, q)]
                    p[5] = s["points"][5] + k * math.remainder(q[5] - s["points"][5], 2 * math.pi)
                out.append(dict(frame=frame, label=track["label"], p=p,
                                gid=thuoc_tinh(track, s).get("gid", "").strip(), track=t, shape=s))
    return out


def ghep_cap(a, b):
    """Ghép một-một các khối cùng frame, gần nhau trước, tâm lệch tối đa 2 m."""
    pairs = sorted((math.dist(x["p"][:2], y["p"][:2]), i, j) for i, x in enumerate(a) for j, y in enumerate(b))
    ua, ub, out = set(), set(), []
    for d, i, j in pairs:
        if d <= 2 and i not in ua and j not in ub:
            ua.add(i); ub.add(j); out.append((a[i], b[j]))
    return out, [x for i, x in enumerate(a) if i not in ua], [y for j, y in enumerate(b) if j not in ub]


def so_sanh(rows, chia, track):
    loi = []
    def them(frame, nguoi, van_de, o):
        loi.append(dict(frame=frame, nguoi=nguoi, van_de=van_de, lop=o["label"], gid=o["gid"],
                        x=round(o["p"][0], 1), y=round(o["p"][1], 1)))
    for k in range(len(chia) - 1):
        for frame in range(chia[k + 1][0], chia[k][1] + 1):
            cap, chi_a, chi_b = ghep_cap([r for r in rows[k] if r["frame"] == frame],
                                         [r for r in rows[k + 1] if r["frame"] == frame])
            ten = f"{k + 1}-{k + 2}"
            for o in chi_a:
                them(frame, ten, f"chỉ người {k + 1} gán", o)
            for o in chi_b:
                them(frame, ten, f"chỉ người {k + 2} gán", o)
            for x, y in cap:
                if x["label"] != y["label"]:
                    them(frame, ten, f"khác lớp: {x['label']} / {y['label']}", x)
                if any(abs(x["p"][i] - y["p"][i]) > 0.15 * max(min(abs(x["p"][i]), abs(y["p"][i])), 0.1) for i in (6, 7, 8)):
                    them(frame, ten, "kích thước lệch quá 15%", x)
                if abs(math.remainder(x["p"][5] - y["p"][5], 2 * math.pi)) > math.radians(15):
                    them(frame, ten, "hướng lệch quá 15 độ", x)
                if track and x["gid"] != y["gid"]:
                    them(frame, ten, f"khác gid: {x['gid'] or '?'} / {y['gid'] or '?'}", x)
    return loi


def chu(chia, k):
    """Frame mà người k đóng góp vào bản ghép: frame gối nhau thuộc người trước."""
    return range(chia[k][0] if k == 0 else chia[k - 1][1] + 1, chia[k][1] + 1)


def _tao_track_shapes(frames, stop_frame, *, giu_keyframe=False):
    shapes = []
    def them(frame, r, outside):
        s = dict(r["shape"], frame=frame, points=r["p"], outside=outside, type="cuboid")
        s.pop("label", None); s.pop("group", None); s.pop("source", None)
        s["attributes"] = [a for a in s.get("attributes", []) if a.get("name") != "gid"]
        shapes.append(s)
    for frame in sorted(frames):
        if giu_keyframe:
            # Khoảng trống giữa hai keyframe không đồng nghĩa với việc vật ra khỏi vùng.
            them(frame, frames[frame], frames[frame]["shape"].get("outside", False))
            continue
        them(frame, frames[frame], False)
        if frame + 1 not in frames and frame < stop_frame:
            them(frame + 1, frames[frame], True)
    return shapes


def ghep(docs, chia, track, *, giu_keyframe=False):
    stop_frame = chia[-1][1]
    rows = [[dict(r, nguoi=k + 1) for r in khoi(d, stop_frame, giu_keyframe=giu_keyframe)
             if chia[k][0] <= r["frame"] <= chia[k][1]]
            for k, d in enumerate(docs)]
    # Mốc Outside cần được giữ khi ghép nhưng không phải vật đang hiện để kiểm chéo.
    hien = [[r for r in rs if not r["shape"].get("outside")] for rs in rows] if giu_keyframe else rows
    loi = so_sanh(hien, chia, track)
    giu = [r for k, rs in enumerate(rows) for r in rs if r["frame"] in chu(chia, k)]
    ket = {"version": 0, "tags": [], "shapes": [], "tracks": [], "intervals": []}
    if not track:
        ket["shapes"] = [dict(r["shape"], frame=r["frame"], points=r["p"]) for r in giu]
        for s, r in zip(ket["shapes"], giu):
            s.setdefault("label", r["label"])
            s.setdefault("group", 0)
            s.setdefault("source", "manual")
            s.pop("outside", None)
        return ket, loi
    nhom = {}
    for r in giu:
        if r["gid"]:
            key = ("gid", r["gid"])
        elif r["track"] is not None:
            key = ("missing_track", r["nguoi"], r["track"])
        else:
            key = ("missing_shape", r["nguoi"], id(r["shape"]))
        nhom.setdefault(key, []).append(r)
    for key, rs in sorted(nhom.items(), key=lambda kv: (kv[0][0], str(kv[0][1:]))):
        has_gid = key[0] == "gid"
        gid = key[1] if has_gid else ""
        if not has_gid:
            dau = min(rs, key=lambda r: r["frame"])
            loi.append(dict(frame=dau["frame"], nguoi=str(dau["nguoi"]), van_de="thiếu gid",
                            lop=dau["label"], gid="", x=round(dau["p"][0], 1), y=round(dau["p"][1], 1)))
        frames = {}
        dups = []
        for r in rs:
            if r["frame"] in frames:
                loi.append(dict(frame=r["frame"], nguoi=str(r["nguoi"]), van_de="một gid cho hai khối",
                                lop=r["label"], gid=gid, x=round(r["p"][0], 1), y=round(r["p"][1], 1)))
                dups.append(r)
            else:
                frames[r["frame"]] = r
        if len({r["label"] for r in rs}) > 1:
            nguoi_lq = ",".join(sorted({str(r["nguoi"]) for r in rs}))
            loi.append(dict(frame=min(frames), nguoi=nguoi_lq, van_de="một gid có nhiều lớp",
                            lop=rs[0]["label"], gid=gid, x="", y=""))
        attrs = [{"name": "gid", "value": gid}] if has_gid else []
        first = frames[min(frames)]
        giu_moc = giu_keyframe and any(r["track"] is not None for r in frames.values())
        ket["tracks"].append(dict(label=first["label"], frame=min(frames), group=0, source="manual",
                                  shapes=_tao_track_shapes(frames, stop_frame, giu_keyframe=giu_moc),
                                  elements=[], attributes=attrs))
        for dup in dups:
            ket["tracks"].append(dict(label=dup["label"], frame=dup["frame"], group=0, source="manual",
                                      shapes=_tao_track_shapes({dup["frame"]: dup}, stop_frame),
                                      elements=[], attributes=attrs))
    return ket, loi


def main():
    # Khi đầu ra được chuyển qua pipe trên Windows, cp1252 không in đủ tiếng Việt.
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tep", nargs="+")
    ap.add_argument("--goc", required=True, help="tệp backup gốc của nhóm (chưa có khối)")
    ap.add_argument("--ra", default="nhom_backup.zip")
    ap.add_argument("--bao-cao", default="khac_biet.csv")
    ap.add_argument("--track", action="store_true")
    ap.add_argument("--nhom-73", action="store_true", help="ghép nội bộ ba khúc của nhóm 73 theo TEAM.md")
    a = ap.parse_args()
    if a.nhom_73:
        if len(a.tep) != len(CHIA_NHOM_73):
            ap.error("--nhom-73 cần đúng 3 tệp theo thứ tự Thái, Tùng, Học")
        chia = CHIA_NHOM_73
        print("[NỘI BỘ] Nhóm 73 ghép ba khúc 0–6, 6–12 và 12–24. Đề quy định nhóm 4–6 người.")
    elif len(a.tep) in CHIA:
        chia = CHIA[len(a.tep)]
    else:
        ap.error("cần đúng 4, 5 hoặc 6 tệp, theo thứ tự người 1..n")
    if Path(a.ra).suffix.lower() != ".zip":
        ap.error("--ra phải có đuôi .zip")
    if Path(a.ra).resolve() == Path(a.goc).resolve():
        ap.error("--ra phải khác tệp gốc")
    try:
        docs = [doc(p) for p in a.tep]
    except (OSError, ValueError, json.JSONDecodeError) as e:
        ap.error(f"không đọc được tệp đầu vào: {e}")
    ket, loi = ghep(docs, chia, a.track, giu_keyframe=a.nhom_73 and a.track)
    with zipfile.ZipFile(a.goc) as src, zipfile.ZipFile(a.ra, "w", zipfile.ZIP_DEFLATED) as dst:
        for name in src.namelist():
            dst.writestr(name, json.dumps([ket]) if name == "annotations.json" else src.read(name))
    Path(a.ra).with_suffix(".json").write_text(json.dumps([ket]), encoding="utf-8")
    with open(a.bao_cao, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["frame", "nguoi", "van_de", "lop", "gid", "x", "y"])
        w.writeheader(); w.writerows(sorted(loi, key=lambda r: r["frame"]))
    print(f"Đã ghép {len(ket['shapes'])} khối, {len(ket['tracks'])} Track vào {a.ra}; {len(loi)} chỗ cần xem trong {a.bao_cao}")


if __name__ == "__main__":
    main()
