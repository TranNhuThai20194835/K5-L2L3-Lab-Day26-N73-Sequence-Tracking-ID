"""Tự kiểm tra cấu trúc và tệp bài nộp Day 26 trước khi commit/push.

Windows:
    python tools/kiem_tra.py --phase 1 --so-nguoi 4
    python tools/kiem_tra.py --phase 2 --so-nguoi 4

macOS / Linux:
    python3 tools/kiem_tra.py --phase 1 --so-nguoi 4
    python3 tools/kiem_tra.py --phase 2 --so-nguoi 4

Rà tệp nội bộ cho ba thành viên nhóm 73:
    python tools/kiem_tra.py --phase 2 --nhom-73
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SO_ID_COLS = ["gid", "lop", "mo_ta", "frame_dau", "frame_cuoi", "nguoi_cap"]
REPORT_RE = re.compile(r"^[A-Za-z0-9]+_[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*\.md$")


def doc_ann(path: Path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    doc = data[0] if isinstance(data, list) and data else data
    if not isinstance(doc, dict):
        raise ValueError("JSON không phải đối tượng CVAT annotations")
    return doc


def dem_dong_bang(path: Path, *, cot_dau: str = "") -> int:
    """Chỉ đếm các dòng dữ liệu của một bảng, bỏ qua các bảng khác trong tệp."""
    count = 0
    trong_bang = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            if trong_bang:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not trong_bang:
            # TEAM.md có thêm bảng lịch sử. Chọn bảng thành viên theo tiêu đề STT.
            if not cot_dau or cells[0].strip("*`").casefold() == cot_dau.casefold():
                trong_bang = True
            continue
        if all(re.fullmatch(r":?-+:?", c or "-") for c in cells):
            continue
        if any(c == "..." for c in cells):
            continue
        if any(c for c in cells):
            count += 1
    return count


def con_placeholder_md(txt: str) -> bool:
    for line in txt.splitlines():
        s = line.strip()
        if s == "..." or re.search(r":\s*\.\.\.\s*$", s) or re.match(r"^\d+\.\s*\.\.\.\s*$", s):
            return True
        if s.startswith("|") and any(c.strip() == "..." for c in s.strip("|").split("|")):
            return True
    return False


def kiem_tra(phase: int, so_nguoi: int):
    # Giữ nguyên điều kiện về số thành viên của đề bài.
    if so_nguoi not in (4, 5, 6):
        return [f"--so-nguoi phải là 4, 5 hoặc 6 (đang nhận {so_nguoi})"], []
    return _kiem_tra_tep(phase, so_nguoi)


def _kiem_tra_tep(phase: int, so_nguoi: int):
    """Dùng chung các bước rà tệp cho chế độ chuẩn và chế độ nội bộ."""
    fails = []
    warns = []

    def fail(msg):
        fails.append(msg)

    def warn(msg):
        warns.append(msg)

    # 0. Giữ nguyên tệp đề gốc bắt buộc
    for req_file in ("cvat/d26_nhom_backup.zip", "data/NOTICE.md"):
        if not (ROOT / req_file).exists():
            fail(f"Thiếu tệp gốc bắt buộc {req_file} (không được xóa)")

    # 1. TEAM.md
    team_md = ROOT / "TEAM.md"
    if not team_md.exists():
        fail("Thiếu TEAM.md ở thư mục gốc")
    else:
        txt = team_md.read_text(encoding="utf-8-sig")
        if any(tok in txt for tok in ("<TenNhom>", "<HoVaTen>", "<Level>", "<MSSV>", "<số>", "Kn-L")):
            fail("TEAM.md vẫn còn placeholder mẫu (<Level>, <TenNhom>, <HoVaTen>...); hãy điền đủ thông tin nhóm và thành viên")
        rows = dem_dong_bang(team_md, cot_dau="STT")
        if rows < so_nguoi:
            fail(f"TEAM.md mới có {rows} dòng thành viên đã điền đủ, cần đủ {so_nguoi} người")

    # 2. QUYET_DINH.md
    qd = ROOT / "QUYET_DINH.md"
    if not qd.exists():
        fail("Thiếu QUYET_DINH.md ở thư mục gốc (chép từ mau/QUYET_DINH.md ra gốc rồi điền)")
    elif dem_dong_bang(qd) < 1:
        warn("QUYET_DINH.md chưa có dòng quyết định nào")

    # 3. Phase 1 files
    for idx in range(1, so_nguoi + 1):
        for rel in (f"nop_bai/p1/{idx}.json", f"nop_bai/p1/goc/{idx}.json"):
            p = ROOT / rel
            if not p.exists():
                fail(f"Thiếu {rel}")
            else:
                try:
                    d = doc_ann(p)
                    if not d.get("shapes") and not d.get("tracks"):
                        fail(f"{rel} chưa có cuboid nào (tệp rỗng sẽ mất điểm phần này)")
                except Exception as e:
                    fail(f"{rel} không đọc được JSON: {e}")

    if (ROOT / "nop_bai/p1/nhom_p1.json").exists():
        fail("Thấy nop_bai/p1/nhom_p1.json — hãy đổi tên thành nop_bai/p1/nhom.json")
    p1_nhom = ROOT / "nop_bai/p1/nhom.json"
    if not p1_nhom.exists():
        fail("Thiếu nop_bai/p1/nhom.json (chép từ nhom_p1.json sau khi ghép)")
    else:
        try:
            d = doc_ann(p1_nhom)
            if not d.get("shapes"):
                fail("nop_bai/p1/nhom.json chưa có cuboid nào trong 'shapes'")
        except Exception as e:
            fail(f"nop_bai/p1/nhom.json không đọc được JSON: {e}")

    # 4. Phase 2 files
    if phase == 2:
        for idx in range(1, so_nguoi + 1):
            for rel in (f"nop_bai/p2/{idx}.json", f"nop_bai/p2/goc/{idx}.json"):
                p = ROOT / rel
                if not p.exists():
                    fail(f"Thiếu {rel}")
                else:
                    try:
                        d = doc_ann(p)
                        if not d.get("tracks") and not d.get("shapes"):
                            fail(f"{rel} chưa có Track hoặc cuboid nào (tệp rỗng sẽ mất điểm phần này)")
                    except Exception as e:
                        fail(f"{rel} không đọc được JSON: {e}")

        if (ROOT / "nop_bai/p2/nhom_p2.json").exists():
            fail("Thấy nop_bai/p2/nhom_p2.json — hãy đổi tên thành nop_bai/p2/nhom.json")
        p2_nhom = ROOT / "nop_bai/p2/nhom.json"
        if not p2_nhom.exists():
            fail("Thiếu nop_bai/p2/nhom.json (chép từ nhom_p2.json sau khi ghép --track)")
        else:
            try:
                d = doc_ann(p2_nhom)
                tracks = d.get("tracks", [])
                if not tracks:
                    fail("nop_bai/p2/nhom.json chưa có Track nào")
                else:
                    missing_gid = sum(
                        1 for tr in tracks
                        if not any(a.get("name") == "gid" and str(a.get("value", "")).strip() for a in tr.get("attributes", []))
                    )
                    if missing_gid:
                        fail(f"nop_bai/p2/nhom.json còn {missing_gid} Track chưa có gid")
            except Exception as e:
                fail(f"nop_bai/p2/nhom.json không đọc được JSON: {e}")

        # SO_ID.csv
        so_id = ROOT / "SO_ID.csv"
        if not so_id.exists():
            fail("Thiếu SO_ID.csv ở thư mục gốc (chép từ mau/SO_ID.csv ra gốc rồi điền)")
        else:
            with open(so_id, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames != SO_ID_COLS:
                    fail(f"SO_ID.csv sai cột tiêu đề: cần {SO_ID_COLS}, đang có {reader.fieldnames}")
                else:
                    data_rows = [r for r in reader if any((v or "").strip() for v in r.values())]
                    if not data_rows:
                        fail("SO_ID.csv chưa có dòng dữ liệu nào")

        # KIEM_CHEO.md
        kc = ROOT / "KIEM_CHEO.md"
        if not kc.exists():
            fail("Thiếu KIEM_CHEO.md ở thư mục gốc (chép từ mau/KIEM_CHEO.md ra gốc rồi điền)")
        elif dem_dong_bang(kc) < 1:
            warn("KIEM_CHEO.md chưa có dòng ghi nhận kiểm chéo nào")

        # report/team/group_report.md
        gr = ROOT / "report/team/group_report.md"
        if not gr.exists():
            fail("Thiếu report/team/group_report.md")
        else:
            txt = gr.read_text(encoding="utf-8-sig")
            if con_placeholder_md(txt):
                fail("report/team/group_report.md vẫn còn chỗ đánh dấu '...' chưa điền")

        # Individual reports in report/team/<MSSV>_<HoTen>.md
        team_dir = ROOT / "report/team"
        ind_files = []
        if team_dir.exists():
            for p in sorted(team_dir.glob("*.md")):
                if p.name in ("group_report.md", "README.md", "MSSV_HoTen.md"):
                    continue
                if REPORT_RE.match(p.name):
                    ind_files.append(p)
                    ind_txt = p.read_text(encoding="utf-8-sig")
                    if "HoVaTen-MSSV" in ind_txt or con_placeholder_md(ind_txt):
                        fail(f"{p.relative_to(ROOT).as_posix()} vẫn còn placeholder mẫu chưa điền")
                else:
                    warn(f"Tệp {p.relative_to(ROOT)} chưa đúng mẫu report/team/<MSSV>_<HoTen>.md")
        if len(ind_files) < so_nguoi:
            fail(f"Mới có {len(ind_files)} báo cáo cá nhân đúng mẫu trong report/team/, cần đủ {so_nguoi} tệp <MSSV>_<HoTen>.md")

    # 5. Hygiene check: stray extracted CVAT files or extra zips
    for p in ROOT.rglob("*.zip"):
        rel = p.relative_to(ROOT).as_posix()
        if rel not in ("cvat/d26_nhom_backup.zip", "nhom_p1.zip", "nhom_p2.zip"):
            warn(f"Có tệp .zip ngoài cvat/ ({rel}) — đảm bảo không commit tệp này lên Git")
    if (ROOT / "data/pointcloud").exists() or (ROOT / "annotations.json").exists():
        warn("Phát hiện tệp giải nén từ CVAT Backup trong thư mục repo — không commit các tệp này")

    return fails, warns


def main():
    # Khi đầu ra được chuyển qua pipe trên Windows, cp1252 không in đủ tiếng Việt.
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phase", type=int, choices=(1, 2), required=True, help="1: trước push Phase 1; 2: trước nộp cuối")
    nhom = ap.add_mutually_exclusive_group(required=True)
    nhom.add_argument("--so-nguoi", type=int, choices=(4, 5, 6), help="số thành viên trong nhóm (4, 5 hoặc 6)")
    nhom.add_argument("--nhom-73", action="store_true", help="chỉ rà tệp nội bộ của 3 thành viên nhóm 73")
    a = ap.parse_args()
    if a.nhom_73:
        print("[NỘI BỘ] Chỉ kiểm tra tệp của 3 thành viên. Đề quy định nhóm 4–6 người.")
        fails, warns = _kiem_tra_tep(a.phase, 3)
    else:
        fails, warns = kiem_tra(a.phase, a.so_nguoi)
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    if a.nhom_73:
        print(f"[NỘI BỘ] Phase {a.phase}: {len(fails)} lỗi tệp, {len(warns)} cảnh báo.")
        sys.exit(1 if fails else 0)
    if fails:
        print(f"CHƯA ĐẠT Phase {a.phase}: {len(fails)} lỗi, {len(warns)} cảnh báo.")
        sys.exit(1)
    print(f"ĐẠT Phase {a.phase}: 0 lỗi, {len(warns)} cảnh báo.")


if __name__ == "__main__":
    main()
