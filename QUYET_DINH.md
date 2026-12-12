# Sổ quyết định

| # | Frame, vật | Câu hỏi | Đã chốt | Người ghi |
|---|---|---|---|---|
| 1 | Xe buýt (hiệu chỉnh frame 0 & 12) | Không rõ lớp phù hợp trong 5 nhãn (`Van` hay `Truck`) | Thống nhất gán lớp `Van` và đánh dấu không rõ class (`uncertain = có`) | Tùng |
| 2 | Frame 0-24, toàn bộ cuboid | Có dùng model prelabel hay không? | Dùng OpenPCDet SECOND (pretrained KITTI) để tạo prelabel 3D trên PCD, lọc confidence >= 0.3, >=10 điểm LiDAR và vùng camera; kiểm lại toàn bộ 25 frame trên CVAT trước khi lưu | Thái |
