from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime
from sqlalchemy.orm import Session, relationship
from sqlalchemy.sql import func
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os

from database import engine, Base, get_db

# ----------------- 数据模型 (SQLAlchemy) -----------------
class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True)
    manager = Column(String(50))
    headcount = Column(Integer, default=0)
    description = Column(Text)
    
    employees = relationship("Employee", back_populates="department")

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), index=True)
    emp_no = Column(String(20), unique=True)
    department_id = Column(Integer, ForeignKey("departments.id"))
    position = Column(String(50))
    phone = Column(String(20))
    join_date = Column(String(20))
    
    department = relationship("Department", back_populates="employees")

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    code = Column(String(50), unique=True)
    model = Column(String(50))
    location = Column(String(100))
    status = Column(String(20), default="正常") # 正常, 故障, 维保中, 报废
    manager = Column(String(50))
    install_date = Column(String(20))

    repairs = relationship("Repair", back_populates="equipment")
    maintenance_logs = relationship("MaintenanceLog", back_populates="equipment")
    alerts = relationship("Alert", back_populates="equipment")

class Repair(Base):
    __tablename__ = "repairs"
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    description = Column(Text)
    reporter = Column(String(50))
    status = Column(String(20), default="待处理") # 待处理, 处理中, 已完成
    priority = Column(String(20), default="中") # 高, 中, 低
    handler = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    equipment = relationship("Equipment", back_populates="repairs")

class EnergyRecord(Base):
    __tablename__ = "energy_records"
    id = Column(Integer, primary_key=True, index=True)
    area = Column(String(50))
    date = Column(String(20))
    electricity_kwh = Column(Float, default=0.0)
    water_ton = Column(Float, default=0.0)
    gas_m3 = Column(Float, default=0.0)

class MaintenanceLog(Base):
    __tablename__ = "maintenance_logs"
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    m_type = Column(String(50)) # 例行保养, 突发维修, 大修
    executor = Column(String(50))
    cost = Column(Float, default=0.0)
    note = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    equipment = relationship("Equipment", back_populates="maintenance_logs")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    alert_type = Column(String(50)) # 温度过高, 电压异常, 离线
    level = Column(String(20)) # 严重, 警告, 提示
    status = Column(String(20), default="未解除") # 未解除, 已解除
    result = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    equipment = relationship("Equipment", back_populates="alerts")

class InspectionRecord(Base):
    __tablename__ = "inspection_records"
    id = Column(Integer, primary_key=True, index=True)
    inspector = Column(String(50))
    area = Column(String(50))
    result = Column(String(20), default="正常") # 正常, 异常
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# 建表
Base.metadata.create_all(bind=engine)

# ----------------- FastAPI 初始化 -----------------
app = FastAPI(title="工厂设备与能耗管理系统 (Mini-EMS) API")

# 确保静态目录存在
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

# ----------------- Schema 模型 (Pydantic) -----------------
class EmpCreate(BaseModel):
    name: str
    emp_no: str
    department_id: int
    position: str = "普通员工"
    phone: str = ""
    join_date: str = ""

class EquipCreate(BaseModel):
    name: str
    code: str
    model: str = ""
    location: str = ""
    status: str = "正常"
    manager: str = ""
    install_date: str = ""

class RepairCreate(BaseModel):
    equipment_id: int
    description: str
    reporter: str
    priority: str = "中"

class StatusUpdate(BaseModel):
    status: str

class EnergyCreate(BaseModel):
    area: str
    date: str
    electricity_kwh: float
    water_ton: float
    gas_m3: float

# ----------------- API 路由 -----------------

@app.get("/api/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    return {
        "total_employees": db.query(Employee).count(),
        "total_equipment": db.query(Equipment).count(),
        "pending_repairs": db.query(Repair).filter(Repair.status == "待处理").count(),
        "active_alerts": db.query(Alert).filter(Alert.status == "未解除").count()
    }

@app.get("/api/employees")
def get_employees(db: Session = Depends(get_db)):
    emps = db.query(Employee).all()
    res = []
    for e in emps:
        res.append({
            "id": e.id, "name": e.name, "emp_no": e.emp_no, 
            "dept_name": e.department.name if e.department else "未知",
            "position": e.position, "phone": e.phone
        })
    return res

@app.post("/api/employees")
def add_employee(emp: EmpCreate, db: Session = Depends(get_db)):
    db_emp = Employee(**emp.dict())
    db.add(db_emp)
    db.commit()
    db.refresh(db_emp)
    return {"message": "新增员工成功", "id": db_emp.id}

class PositionUpdate(BaseModel):
    position: str

@app.patch("/api/employees/{emp_id}")
def update_employee(emp_id: int, pos_update: PositionUpdate, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="未找到该员工")
    emp.position = pos_update.position
    db.commit()
    return {"message": "岗位已更新"}

@app.delete("/api/employees/{emp_id}")
def delete_employee(emp_id: int, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="未找到该员工")
    db.delete(emp)
    db.commit()
    return {"message": "员工已删除"}

@app.get("/api/equipment")
def get_equipment(db: Session = Depends(get_db)):
    eqs = db.query(Equipment).all()
    return [{"id": e.id, "name": e.name, "code": e.code, "location": e.location, "status": e.status} for e in eqs]

@app.post("/api/equipment")
def add_equipment(eq: EquipCreate, db: Session = Depends(get_db)):
    db_eq = Equipment(**eq.dict())
    db.add(db_eq)
    db.commit()
    return {"message": "新增设备成功", "id": db_eq.id}

@app.patch("/api/equipment/{eq_id}")
def update_equipment_status(eq_id: int, status_update: StatusUpdate, db: Session = Depends(get_db)):
    eq = db.query(Equipment).filter(Equipment.id == eq_id).first()
    if not eq:
        raise HTTPException(status_code=404, detail="设备未找到")
    eq.status = status_update.status
    db.commit()
    return {"message": "设备状态已更新"}

@app.delete("/api/equipment/{eq_id}")
def delete_equipment(eq_id: int, db: Session = Depends(get_db)):
    eq = db.query(Equipment).filter(Equipment.id == eq_id).first()
    if not eq:
        raise HTTPException(status_code=404, detail="设备未找到")
    db.delete(eq)
    db.commit()
    return {"message": "设备已删除"}

@app.get("/api/repairs")
def get_repairs(db: Session = Depends(get_db)):
    repairs = db.query(Repair).order_by(Repair.created_at.desc()).all()
    res = []
    for r in repairs:
        res.append({
            "id": r.id, 
            "equipment_name": r.equipment.name if r.equipment else "未知", 
            "description": r.description,
            "reporter": r.reporter, 
            "status": r.status, 
            "priority": r.priority,
            "time": r.created_at.strftime("%Y-%m-%d %H:%M") if r.created_at else ""
        })
    return res

@app.post("/api/repairs")
def add_repair(repair: RepairCreate, db: Session = Depends(get_db)):
    db_repair = Repair(**repair.dict())
    db.add(db_repair)
    db.commit()
    return {"message": "报修提交成功", "id": db_repair.id}

@app.patch("/api/repairs/{rep_id}")
def update_repair(rep_id: int, status_update: StatusUpdate, db: Session = Depends(get_db)):
    r = db.query(Repair).filter(Repair.id == rep_id).first()
    if not r:
         raise HTTPException(status_code=404, detail="工单未找到")
    r.status = status_update.status
    db.commit()
    return {"message": "工单状态已更新"}

@app.delete("/api/repairs/{rep_id}")
def delete_repair(rep_id: int, db: Session = Depends(get_db)):
    r = db.query(Repair).filter(Repair.id == rep_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="工单未找到")
    db.delete(r)
    db.commit()
    return {"message": "工单已删除"}

@app.get("/api/energy")
def get_energy(db: Session = Depends(get_db)):
    records = db.query(EnergyRecord).order_by(EnergyRecord.date.desc()).all()
    return [
        {
            "id": r.id, "area": r.area, "date": r.date,
            "electricity_kwh": r.electricity_kwh, "water_ton": r.water_ton, "gas_m3": r.gas_m3
        } for r in records
    ]

@app.post("/api/energy")
def add_energy(record: EnergyCreate, db: Session = Depends(get_db)):
    db_record = EnergyRecord(**record.dict())
    db.add(db_record)
    db.commit()
    return {"message": "能耗数据记录成功", "id": db_record.id}

@app.delete("/api/energy/{e_id}")
def delete_energy(e_id: int, db: Session = Depends(get_db)):
    e = db.query(EnergyRecord).filter(EnergyRecord.id == e_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="能耗数据未找到")
    db.delete(e)
    db.commit()
    return {"message": "能耗数据已删除"}

if __name__ == "__main__":
    print("启动 Mini-EMS 演示系统...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
