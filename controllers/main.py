from odoo import http
from odoo.http import request

class LibraryPortal(http.Controller):

    # ==========================================
    # PHẦN 2: CONTROLLER HTTP
    # ==========================================

    # Yêu cầu 2.1 – Trang danh sách sách
    @http.route('/library/books', type='http', auth='public', methods=['GET'], website=True)
    def library_books(self, **kwargs):
        # Lấy danh sách sách đang có sẵn (available)
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        return request.render('library_portal.books_list_template', {'books': books})

    # Yêu cầu 2.2 – Trang chi tiết sách
    @http.route('/library/book/<int:id>', type='http', auth='public', methods=['GET'], website=True)
    def library_book_detail(self, id, **kwargs):
        book = request.env['library.book'].sudo().browse(id)
        if not book.exists():
            return request.not_found() # Trả về trang 404 chuẩn của Odoo
        return request.render('library_portal.book_detail_template', {'book': book})

    # Yêu cầu 2.3 – Form đăng ký mượn sách (Xử lý GET và POST)
    @http.route('/library/borrow/<int:book_id>', type='http', auth='public', methods=['GET'], website=True)
    def library_borrow_form(self, book_id, **kwargs):
        book = request.env['library.book'].sudo().browse(book_id)
        if not book.exists():
            return request.not_found()
        # Trả về form trống và thông tin sách
        return request.render('library_portal.borrow_form_template', {'book': book, 'error': None, 'values': {}})

    @http.route('/library/borrow/submit', type='http', auth='public', methods=['POST'], website=True, csrf=True)
    def library_borrow_submit(self, **post):
        book_id = int(post.get('book_id', 0))
        book = request.env['library.book'].sudo().browse(book_id)
        
        name = post.get('name', '').strip()
        email = post.get('email', '').strip()
        phone = post.get('phone', '').strip()

        # Validate dữ liệu
        error = []
        if not name:
            error.append("Tên người mượn không được để trống.")
        if not email or '@' not in email:
            error.append("Email không hợp lệ (phải chứa ký tự '@').")
        
        if error:
            # Nếu dữ liệu lỗi: render lại form kèm thông báo lỗi và giữ lại giá trị cũ
            return request.render('library_portal.borrow_form_template', {
                'book': book,
                'error': " | ".join(error),
                'values': post
            })

        # Nếu dữ liệu hợp lệ: tạo bản ghi mượn sách
        borrow_request = request.env['library.borrow.request'].sudo().create({
            'name': name,
            'email': email,
            'phone': phone,
            'book_id': book_id,
        })
        
        # Redirect sang trang cảm ơn kèm id của request
        return request.redirect(f'/library/borrow/thank-you?id={borrow_request.id}')

    @http.route('/library/borrow/thank-you', type='http', auth='public', methods=['GET'], website=True)
    def library_borrow_thank_you(self, **kwargs):
        request_id = kwargs.get('id')
        return request.render('library_portal.thank_you_template', {'request_id': request_id})


    # ==========================================
    # PHẦN 3: CONTROLLER JSON (API)
    # ==========================================

    # Yêu cầu 3.1 – API lấy danh sách sách
    @http.route('/api/library/books', type='json', auth='public', methods=['POST'])
    def api_library_books(self):
        books = request.env['library.book'].sudo().search([('state', '=', 'available')])
        result = []
        for book in books:
            result.append({
                'id': book.id,
                'name': book.name,
                'author': book.author,
                'quantity': book.quantity
            })
        return result

    # Yêu cầu 3.2 – API tạo borrow request
    @http.route('/api/library/borrow', type='json', auth='public', methods=['POST'])
    def api_create_borrow_request(self, **kwargs):
        name = kwargs.get('name')
        email = kwargs.get('email')
        phone = kwargs.get('phone')
        book_id = kwargs.get('book_id')

        if not book_id:
            return {"success": False, "error": "Thiếu dữ liệu book_id."}

        book = request.env['library.book'].sudo().browse(int(book_id))
        
        # Tự validate book_id tồn tại và sách còn quantity > 0
        if not book.exists():
            return {"success": False, "error": "Sách không tồn tại."}
        if book.quantity <= 0:
            return {"success": False, "error": "Sách đã hết số lượng để mượn."}

        try:
            borrow_request = request.env['library.borrow.request'].sudo().create({
                'name': name,
                'email': email,
                'phone': phone,
                'book_id': book.id,
            })
            return {"success": True, "request_id": borrow_request.id}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # Yêu cầu 3.3 – API yêu cầu đăng nhập
    @http.route('/api/library/my-requests', type='json', auth='user', methods=['POST'])
    def api_my_requests(self):
        # Lấy email của user đang đăng nhập qua context mã nguồn
        current_user_email = request.env.user.partner_id.email
        
        if not current_user_email:
            return {"success": False, "error": "Tài khoản của bạn chưa cấu hình Email."}

        # Lọc danh sách request theo email của user đang đăng nhập
        requests = request.env['library.borrow.request'].sudo().search([('email', '=', current_user_email)])
        
        result = []
        for req in requests:
            result.append({
                'id': req.id,
                'book_name': req.book_id.name,
                'request_date': req.request_date,
                'state': req.state
            })
        return result