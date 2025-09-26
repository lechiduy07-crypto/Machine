from database import db
from datetime import datetime


class Equipment(db.Model):
    """Bảng máy móc thiết bị"""
    __tablename__ = 'equipment'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    inspection_records = db.relationship('InspectionRecord', backref='equipment', lazy=True)


class InspectionCategory(db.Model):
    """Bảng hạng mục kiểm tra - giữ lại để tương thích với dữ liệu cũ"""
    __tablename__ = 'inspection_category'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class InspectionCriteria(db.Model):
    """Bảng tiêu chuẩn đánh giá"""
    __tablename__ = 'inspection_criteria'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    evaluation_standard = db.Column(db.Text, nullable=False)
    evaluation_method = db.Column(db.Text, nullable=False)
    order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    results = db.relationship('InspectionResult', backref='criteria', lazy=True)


class InspectionRecord(db.Model):
    """Bảng bản ghi kiểm tra"""
    __tablename__ = 'inspection_record'
    
    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipment.id'), nullable=False)
    inspection_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    inspector_name = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    results = db.relationship('InspectionResult', backref='record', lazy=True)


class InspectionResult(db.Model):
    """Bảng kết quả đánh giá từng tiêu chí"""
    __tablename__ = 'inspection_result'
    
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('inspection_record.id'), nullable=False)
    criteria_id = db.Column(db.Integer, db.ForeignKey('inspection_criteria.id'), nullable=False)
    actual_issue = db.Column(db.Text)  # Ghi chép thực tế vấn đề
    root_cause = db.Column(db.Text)    # Nguyên nhân
    countermeasure = db.Column(db.Text)  # Đối sách
    responsible_person = db.Column(db.String(100))  # Bộ người thực hiện
    countermeasure_deadline = db.Column(db.Date)  # Thời gian thực hiện đối sách
    evaluation_before = db.Column(db.Boolean)  # Đánh giá trước khi thực hiện đối sách
    evaluation_after = db.Column(db.Boolean)   # Đánh giá sau khi thực hiện đối sách
    created_at = db.Column(db.DateTime, default=datetime.utcnow)