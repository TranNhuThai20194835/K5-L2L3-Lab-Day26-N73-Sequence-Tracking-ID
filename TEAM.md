# Team

## Thông tin nhóm

- Tên nhóm: Nhóm 73
- Lớp / Level: L23
- Repo nhóm: https://github.com/TranNhuThai20194835/K5-L2L3-Lab-Day26-N73-Sequence-Tracking-ID

## Thành viên

Số thứ tự (`STT`) tương ứng với tên tệp cá nhân ở cả hai giai đoạn. Nhóm 73 chia 25 frame cho ba thành viên. Thái và Tùng cùng làm frame 6, Tùng và Học cùng làm frame 12 để đối chiếu tại chỗ nối.

| STT | Họ tên | MSSV | Email | Khúc (frame) | Vai trò |
| --: | ------ | ---- | ----- | ------------ | ------- |
|   1 | Thái   | 2A202603184 | sonhuongthai@gmail.com | 0–6          | Trưởng nhóm (kiêm giữ sổ ID) |
|   2 | Tùng   | 2A202603080  | nguyenquangtung753@gmail.com   | 6–12         | Giữ guideline |
|   3 | Học    | 2A202603175  | hocdo2003@gmail.com | 12–24        | QC (kiêm viết báo cáo & kiểm hướng/kích thước) |

## Cá nhân

Báo cáo cá nhân của [Thái](report/team/2A202603184_Thai.md), [Tùng](report/team/2A202603080_Tung.md) và [Học](report/team/2A202603175_Hoc.md) nằm trong thư mục `report/team/`.

### Thái-2A202603184

- **STT & khúc phụ trách:** 1 — frame 0–6
- **Vai trò & phần việc cụ thể:** Trưởng nhóm, quản lý repo và ghép tệp; kiêm giữ `SO_ID.csv`.
- **Bằng chứng:** `nop_bai/p1/goc/1.json`, `nop_bai/p2/goc/1.json`, các dòng đã ghi trong `SO_ID.csv`.

### Tùng-2A202603080

- **STT & khúc phụ trách:** 2 — frame 6–12
- **Vai trò & phần việc cụ thể:** Giữ `QUYET_DINH.md`; chốt các ca khó và quy ước nhóm.
- **Bằng chứng:** `nop_bai/p1/goc/2.json`, `nop_bai/p2/goc/2.json`, các dòng đã ghi trong `QUYET_DINH.md`.

### Học-2A202603175

- **STT & khúc phụ trách:** 3 — frame 12–24
- **Vai trò & phần việc cụ thể:** QC, giữ `KIEM_CHEO.md`; viết báo cáo nhóm và kiểm hướng/kích thước.
- **Bằng chứng:** `nop_bai/p1/goc/3.json`, `nop_bai/p2/goc/3.json`, các dòng đã ghi trong `KIEM_CHEO.md` / `report/team/group_report.md`.

## Hai phiên bản dữ liệu ban đầu

| Phiên bản ngày 12/12/2026 (GMT+7) | Phase 1 | Phase 2 |
|---|---|---|
| Lần đầu có dữ liệu · `b94e77a` | [Bản lúc 21:01](https://github.com/TranNhuThai20194835/K5-L2L3-Lab-Day26-N73-Sequence-Tracking-ID/tree/b94e77acd0594881bbe677774037c71873a05151/nop_bai/p1) | [Bản lúc 21:01](https://github.com/TranNhuThai20194835/K5-L2L3-Lab-Day26-N73-Sequence-Tracking-ID/tree/b94e77acd0594881bbe677774037c71873a05151/nop_bai/p2) |
| Cập nhật cả hai thư mục `goc/` · `bf7ac9f` | [Bản lúc 22:10](https://github.com/TranNhuThai20194835/K5-L2L3-Lab-Day26-N73-Sequence-Tracking-ID/tree/bf7ac9f57ef98b571a2ca42b98abc83c8ee75caa/nop_bai/p1) | [Bản lúc 22:10](https://github.com/TranNhuThai20194835/K5-L2L3-Lab-Day26-N73-Sequence-Tracking-ID/tree/bf7ac9f57ef98b571a2ca42b98abc83c8ee75caa/nop_bai/p2) |

## Công cụ nội bộ

Tùy chọn `--nhom-73` của [công cụ ghép](tools/ghep.py) và [công cụ rà tệp](tools/kiem_tra.py) dùng đúng ba phần việc trong bảng trên. [Quy định nộp bài](SUBMISSION.md) vẫn yêu cầu nhóm 4–6 người.

```powershell
python tools/kiem_tra.py --phase 1 --nhom-73
python tools/kiem_tra.py --phase 2 --nhom-73
```
