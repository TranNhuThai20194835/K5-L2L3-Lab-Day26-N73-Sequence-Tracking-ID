# Báo cáo nhóm — Day 26

## 1. Thông tin nhóm

- Tên nhóm: Nhóm 73
- Số thành viên: 3
- Thành viên, MSSV, khúc frame và vai trò: xem [TEAM.md](../../TEAM.md)

## 2. Quy trình phối hợp và hiệu chỉnh

Nhóm lọc các khối 3D do mô hình đề xuất trên 25 đám mây điểm theo bốn tiêu chí. Mỗi khối phải có độ tin cậy từ 0,3, cách xe ghi hình tối đa 40 m, chứa ít nhất 10 điểm LiDAR và nằm trong vùng ảnh camera.

Nhóm mở task `d26v2-nhom-25` trên CVAT để kiểm tra từng frame từ 0 đến 24 theo [hướng dẫn gán nhãn](../../GUIDELINE.md). [Sổ quyết định](../../QUYET_DINH.md) ghi lại nguồn nhãn ban đầu và cách nhóm thống nhất phân loại xe buýt.

## 3. Số liệu bất đồng trước và sau xử lý

| Phase | Số dòng bất đồng ban đầu | Số dòng sau khi xử lý | Loại lỗi gặp nhiều nhất |
|---|---:|---:|---|
| Phase 1 (`khac_biet_p1.csv`) | 0 | 0 | Không phát sinh |
| Phase 2 (`khac_biet_p2.csv`) | 0 | 0 | Không phát sinh |

| Phạm vi | Frame | Cuboid (Phase 1) | Track (Phase 2) |
|---|---|---:|---:|
| Thái | 0–6 | 40 | 9 |
| Tùng | 6–12 | 44 | 12 |
| Học | 12–24 | 42 | 19 |
| **Bản ghép nhóm** | **0–24** | **113** | **25** |

Hai thành viên liền kề cùng gán 5 khối tại frame 6 và 8 khối tại frame 12. Bản ghép chỉ tính mỗi khối một lần. Các Track qua chỗ nối dùng chung `gid` theo [sổ ID](../../SO_ID.csv).

Khi xuất dữ liệu Phase 2, bản ghép dùng `frame_cuoi` trong sổ ID làm frame cuối cùng của từng Track. Với 24 Track kết thúc trước frame 24, mốc `Outside` nằm ngay sau frame cuối đã ghi.

## 4. Ba ca khó nhất

1. **Frame 0.** Mô hình đề xuất nhiều khối `Pedestrian` sát nhau. Nhóm giữ các khối có ít nhất 10 điểm LiDAR và khớp vùng ảnh camera.
2. **Frame 12.** Nhiều người đi bộ ở sát nhau. Nhóm chỉ giữ các khối có đủ điểm LiDAR và khớp ảnh camera.
3. **Frame 24.** Với vật thể ở mép ảnh, nhóm giữ kích thước do mô hình đề xuất và kiểm tra lại trên cả ba hình chiếu của CVAT.

## 5. Tổng hợp đóng góp

Xem [bảng phân công](../../TEAM.md) và báo cáo cá nhân của [Thái](2A202603184_Thai.md), [Tùng](2A202603080_Tung.md) và [Học](2A202603175_Hoc.md).

## 6. Nếu làm lại (đề xuất bổ sung guideline)

Nên bổ sung quy ước cách xử lý bus/minibus trong 5 nhãn hiện có và cách ghi nhận vật chỉ hiện 1 frame để giảm sai lệch khi kiểm chéo.
