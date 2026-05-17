VI. PHẦN 4 – CÂU HỎI LÝ THUYẾT 
7. Sự khác nhau giữa type='http' và type='json' trong Odoo controller?
type='http': Trả về phản hồi HTML truyền thống (giao diện trang web thông qua việc render QWeb template) hoặc điều hướng (redirect). Dữ liệu nhận từ frontend qua dạng Form data hoặc URL query parameters.  
type='json': Nhận dữ liệu dưới định dạng JSON-RPC từ các cuộc gọi API và trả về kết quả thuần dữ liệu JSON. Phù hợp cho việc kết nối ứng dụng Mobile, kết nối Frontend SPA (React, Vue) hoặc tương tác AJAX
8. Khi nào nên dùng auth='public', auth='user', auth='none'?
auth='public': Dùng khi muốn trang web/API ai cũng truy cập được (kể cả khách chưa đăng nhập). Nếu chưa đăng nhập, hệ thống gán phiên bằng tài khoản public của Odoo. 
auth='user': Dùng cho các tính năng/API nội bộ hoặc trang bảo mật yêu cầu người dùng phải thực hiện đăng nhập tài khoản Odoo trước. Nếu chưa đăng nhập, Odoo tự động chuyển hướng về trang Login.  
auth='none': Dùng cho các hàm kỹ thuật hệ thống rất đặc biệt (ví dụ như cổng thanh toán Callback, trang cấu hình ban đầu dữ liệu database) nơi mà context của request hoàn toàn không phụ thuộc hay tải bất kỳ cơ sở dữ liệu (Database) nào từ trước.
9. Tham số csrf trong route dùng để làm gì? Khi nào có thể tắt csrf một cách an toàn?
Ý nghĩa: csrf=True giúp ngăn chặn tấn công giả mạo yêu cầu từ trang web chéo (Cross-Site Request Forgery) bằng cách kiểm tra token hợp lệ sinh ra từ server trên mỗi biểu mẫu POST. 
 Khi nào tắt an toàn: Thường tắt (csrf=False) cho các cổng API Webhook nhận tín hiệu từ hệ thống bên thứ ba tin cậy (như cổng thanh toán Stripe/VNPAY gửi kết quả về), nơi mà bên thứ 3 không thể giữ token CSRF nội bộ của Odoo và hai bên định danh bằng cơ chế bảo mật thay thế như Chữ ký số (Signature/HMAC) hoặc Bearer Token.
10. Tại sao thường dùng .sudo() trong controller public? Việc dùng .sudo() có rủi ro gì?
Tại sao dùng: Người dùng vãng lai (public) không có quyền đọc/ghi (Access Rights) trực tiếp vào Database thông qua phân quyền Odoo thông thường. Sử dụng .sudo() giúp chuyển đổi quyền thực thi sang tài khoản Admin (Superuser) giúp thực hiện các câu lệnh ORM mượt mà.  
Rủi ro: Nếu không lọc tham số đầu vào (Validate) một cách cẩn thận, kẻ xấu có thể lợi dụng đặc quyền Superuser để sửa đổi, xem trộm hoặc xóa dữ liệu của các bản ghi bất kỳ trong hệ thống (gây rò rỉ hoặc phá hoại dữ liệu).
11. Phân biệt request.render(), request.redirect() và request.not_found().
request.render(): Dùng để dựng (compile) một QWeb Template kèm bộ dữ liệu biến truyền từ python thành giao diện mã nguồn HTML gửi về trình duyệt hiển thị. 
request.redirect(): Gửi mã điều hướng HTTP (301 hoặc 302) yêu cầu trình duyệt của người dùng lập tức chuyển hướng tải sang một địa chỉ URL mới.  
request.not_found(): Trả về phản hồi lỗi chuẩn HTTP 404 (Không tìm thấy trang) của hệ thống Odoo hiển thị trực quan cho người dùng.
12. Làm sao để truyền tham số động trong route Odoo? Phân biệt /book/<int:id> và /book/<model("library.book"):book>.
Cách truyền động: Sử dụng cú pháp đóng mở ngoặc nhọn <kieu_du_lieu:ten_bien> ngay trong chuỗi khai báo Router URL. 
Phân biệt:
/book/<int:id>: Tham số truyền vào hàm Python sẽ nhận giá trị là kiểu số nguyên nguyên bản (int). Bạn phải viết thêm lệnh request.env['...'].browse(id) để lấy bản ghi cụ thể. 
/book/<model("library.book"):book>: Odoo sẽ tự động chuyển đổi ID nhận được trên URL, tìm kiếm trong DB và truyền trực tiếp một thực thể đối tượng dạng Recordset (Model Object) của bản ghi đó thẳng vào tham số hàm xử lý Python. Nếu ID không tồn tại, Odoo sẽ tự động trả về lỗi 404.
