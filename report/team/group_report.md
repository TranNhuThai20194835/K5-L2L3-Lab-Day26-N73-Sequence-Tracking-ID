# Báo cáo nhóm — Day 26

## 1. Thông tin nhóm

- Tên nhóm: Nhóm 73
- Số thành viên: 3
- Thành viên, MSSV, khúc frame và vai trò: xem [TEAM.md](../../TEAM.md)

## 2. Quy trình phối hợp và hiệu chỉnh

Nhóm dùng YOLOv8n để tạo prelabel trên 25 ảnh camera, dùng PCD và phép chiếu KITTI để tạo cuboid 3D, rồi mở task `d26v2-nhom-25` trên CVAT local để kiểm từng frame 0-24. Các khối được giữ nếu khớp cả point cloud và ảnh camera; các khối không có đủ điểm PCD trong bbox không được tạo. Quy ước lớp và thuộc tính được lấy từ [GUIDELINE.md](../../GUIDELINE.md), các quyết định nhóm ghi trong [QUYET_DINH.md](../../QUYET_DINH.md).

## 3. Số liệu bất đồng trước và sau xử lý

| Phase | Số dòng bất đồng ban đầu | Số dòng sau khi xử lý | Loại lỗi gặp nhiều nhất |
|---|---:|---:|---|
| Phase 1 (`khac_biet_p1.csv`) | 0 | 0 | Không phát sinh |
| Phase 2 (`khac_biet_p2.csv`) | 0 | 0 | Không phát sinh |

Kết quả tạo: 237 cuboid Phase 1, 70 Track Phase 2, 25 frame 0-24. Số cuboid theo khúc: 72 (frame 0-6), 67 (frame 6-12), 118 (frame 12-24). Số Track theo khúc: 25, 22, 59.

## 4. Ba ca khó nhất

1. Frame 0: YOLO nhận diện bus; nhóm dùng quy tắc kích thước và chốt `Van` theo [QUYET_DINH.md](../../QUYET_DINH.md).
2. Frame 12: nhiều người đi bộ sát nhau; chỉ giữ cuboid có đủ điểm PCD và khớp bbox camera.
3. Frame 24: vật ở mép ảnh; giữ cuboid theo kích thước tham khảo và kiểm lại trên cả 3 hình chiếu CVAT.

## 5. Tổng hợp đóng góp

Chi tiết đóng góp của từng thành viên nằm trong [TEAM.md](../../TEAM.md) và các tệp `report/team/<MSSV>_<HoTen>.md`.

## 6. Nếu làm lại (đề xuất bổ sung guideline)

Nên bổ sung quy ước cách xử lý bus/minibus trong 5 nhãn hiện có và cách ghi nhận vật chỉ hiện 1 frame để giảm sai lệch khi kiểm chéo.
