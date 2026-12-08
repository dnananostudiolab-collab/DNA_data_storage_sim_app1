# Đồng bộ rule-based DNA encoding (reference_v2)

## Nguồn và thay đổi
- Sequence design-Standard Base(ALL)(2).docx: Figure 2(a) (B4 A–D), Tables S1–S4 (B16, B15, B12 V1/V2, B9).
- Randomization-Analysis(SI)(2nd)(Clean).docx: Tables S1–S3 trùng từng ô với B9, B16, B12 V1.
- Denoising(SI)(3).docx: Tables S1–S2 (P8); giữ nguyên 256 ô mapping, sử dụng vị trí 1–8 đúng định nghĩa. Table S2 có tiêu đề vị trí bị lặp trong tài liệu.
- `reference_rules.py` chứa bảng gốc B, bảng hiệu chỉnh, B4, P8 và danh sách 19 thay đổi (4 B15, 15 B9). Các hiệu chỉnh là suy luận từ constraint, chưa được tác giả xác nhận. Không sắp xếp lại các ô hợp lệ.

## Quy ước triển khai
- B16, B15, B12, B9 giữ framing cũ của app: state ban đầu TA (không ghi vào DNA), thêm bit 1 trước chuyển cơ số; tắt whitening trong pipeline. B16 fast encoder/decoder sử dụng previous dimer đúng bảng. Đây là đồng bộ permutation, không phải tuyên bố tái lập mọi chi tiết framing của paper.
- B4: initiator A được ghi vào DNA, bit 1 trước khi đổi cơ số 4. B4 A–D theo Figure 2(a).
- P8: nhóm 4 bit cố định, vị trí 1–8 tuần hoàn trên toàn payload, không thêm marker. P8 không reset theo từng fragment; phải ghép đúng thứ tự trước khi decode.
- R1-P8: mapping suy biến có chủ đích, không thể khôi phục file tùy ý một cách chắc chắn. API cấp thấp từ chối ambiguity mặc định; app cho phép giải mã thử nghiệm bằng random seed 0 để chọn candidate và sửa homodimer không hợp lệ theo mô tả SI. Không thêm side information hoặc giả định có DnCNN; không dùng rule này trong blind detection. GUI cảnh báo và hiển thị số dimer ambiguous/repaired. Seed 0 là quyết định triển khai để tái lập, không phải seed đã xác nhận của tác giả.
- B12 V1 cấm homodimer; V2 cấm lặp qua ranh giới. B15 tối đa 3 nt, B12 tối đa 2 nt, B9 tối đa 1 nt trên payload DNA; không bảo đảm constraint ở primer/strand header.
- Legacy: bốn rule `_LEGACY` giữ mapping của app cũ để đọc dữ liệu trước khi nâng cấp. Chọn đúng phiên bản khi encode/decode; TXT DNA không tự chứa version. Không giải mã dữ liệu cũ bằng rule mới.
- Simple Mapping giữ nguyên framing hiện tại.

## Kiểm thử
Chạy `python -m unittest -v test_reference_rules` tại thư mục app. Kiểm tra tập dimer từng hàng, đúng 19 ô thay đổi, P8 example trong SI, B16 example không có marker, fast B16 so với generic codec, và 260 mẫu cho mỗi 15 rule lossless (3.900 round trips). Không bao gồm mô phỏng sequencing hoặc kiểm thử trình duyệt Streamlit.

## Khởi động
`pip install -r requirements.txt` rồi `streamlit run app.py` (hoặc run_app.bat/run_app.sh).
