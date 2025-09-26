import os
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
from database import db

# create the app
app = Flask(__name__)
# setup a secret key, required by sessions
app.secret_key = os.environ.get("SESSION_SECRET") or "a secret key"
# configure the database for SQL Server
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL") or "mssql+pyodbc://localhost/maintenance_db?driver=ODBC+Driver+17+for+SQL+Server"
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
# initialize the app with the extension
db.init_app(app)

# Import models after app initialization but before routes
import models  # noqa: F401

with app.app_context():
    db.create_all()


@app.route('/')
def index():
    """Trang chủ - Chọn máy móc thiết bị"""
    search_code = request.args.get('search_code', '').strip()
    
    if search_code:
        # Tìm kiếm theo mã thiết bị
        equipment = models.Equipment.query.filter(models.Equipment.code.ilike(f'%{search_code}%')).first()
        if equipment:
            return redirect(url_for('inspection_form', equipment_id=equipment.id))
        else:
            flash(f'Không tìm thấy thiết bị có mã: {search_code}', 'error')
    
    equipments = models.Equipment.query.all()
    return render_template('index.html', equipments=equipments, search_code=search_code)


@app.route('/inspection/<int:equipment_id>')
def inspection_form(equipment_id):
    """Form kiểm tra bảo dưỡng cho thiết bị được chọn"""
    equipment = models.Equipment.query.get_or_404(equipment_id)
    criteria = models.InspectionCriteria.query.order_by(models.InspectionCriteria.order).all()
    
    return render_template('inspection.html', equipment=equipment, criteria=criteria)


@app.route('/submit_inspection', methods=['POST'])
def submit_inspection():
    """Xử lý submit form kiểm tra"""
    equipment_id = request.form.get('equipment_id')
    
    if not equipment_id:
        flash('Lỗi: Không tìm thấy thông tin thiết bị', 'error')
        return redirect(url_for('index'))
    
    try:
        equipment_id = int(equipment_id)
        # Verify equipment exists
        equipment = models.Equipment.query.get(equipment_id)
        if not equipment:
            flash('Lỗi: Thiết bị không tồn tại', 'error')
            return redirect(url_for('index'))
    except ValueError:
        flash('Lỗi: ID thiết bị không hợp lệ', 'error')
        return redirect(url_for('index'))
    
    # Tạo record kiểm tra mới
    inspection_record = models.InspectionRecord()
    inspection_record.equipment_id = equipment_id
    inspection_record.inspection_date = datetime.now()
    inspection_record.inspector_name = request.form.get('inspector_name', '')
    db.session.add(inspection_record)
    db.session.flush()  # To get the ID
    
    # Lưu từng tiêu chí đánh giá - lấy từ evaluation_before hoặc evaluation_after
    criteria_ids = [key.split('_', 2)[2] for key in request.form.keys() if key.startswith('evaluation_before_')]
    
    for criteria_id in criteria_ids:
        try:
            criteria_id = int(criteria_id)
        except ValueError:
            continue
        result = models.InspectionResult()
        result.record_id = inspection_record.id
        result.criteria_id = criteria_id
        result.actual_issue = request.form.get(f'actual_issue_{criteria_id}', '')
        result.root_cause = request.form.get(f'root_cause_{criteria_id}', '')
        result.countermeasure = request.form.get(f'countermeasure_{criteria_id}', '')
        result.responsible_person = request.form.get(f'responsible_person_{criteria_id}', '')
        deadline_str = request.form.get(f'countermeasure_deadline_{criteria_id}')
        result.countermeasure_deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date() if deadline_str else None
        result.evaluation_before = request.form.get(f'evaluation_before_{criteria_id}') == 'ok'
        result.evaluation_after = request.form.get(f'evaluation_after_{criteria_id}') == 'ok'
        db.session.add(result)
    
    try:
        db.session.commit()
        flash('Đã lưu kết quả kiểm tra thành công!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Lỗi khi lưu dữ liệu. Vui lòng thử lại!', 'error')
        print(f"Database error: {e}")  # For debugging
    
    return redirect(url_for('index'))


@app.route('/history')
def inspection_history():
    """Lịch sử kiểm tra"""
    records = models.InspectionRecord.query.order_by(models.InspectionRecord.inspection_date.desc()).all()
    return render_template('history.html', records=records)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)