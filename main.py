from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ============ Bảng trung gian N-N (Patient <-> Medication) ============
patient_medication = Table(
    "patient_medication",
    Base.metadata,
    Column("patient_id", Integer, ForeignKey("patients.id"), primary_key=True),
    Column("medication_id", Integer, ForeignKey("medications.id"), primary_key=True),
)


# ============ Doctor (1) - Patient (N) ============
class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(100), nullable=False)

    # 1 bác sĩ - N bệnh nhân
    patients = relationship("Patient", back_populates="doctor")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True)
    patient_code = Column(String(50), unique=True, nullable=False)

    # FK đặt ở bảng "Nhiều" của quan hệ 1-N
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)

    # N bệnh nhân - 1 bác sĩ
    doctor = relationship("Doctor", back_populates="patients")

    # 1-1 với Insurance: Patient là bên "chính", không giữ FK
    insurance = relationship("Insurance", back_populates="patient", uselist=False)

    # N-N với Medication qua bảng trung gian patient_medication
    medications = relationship(
        "Medication", secondary=patient_medication, back_populates="patients"
    )


# ============ Insurance (1-1 với Patient) ============
class Insurance(Base):
    __tablename__ = "insurances"

    id = Column(Integer, primary_key=True)
    insurance_number = Column(String(50), nullable=False)
    expiry_date = Column(Date, nullable=False)

    # FK của quan hệ 1-1 nằm ở bảng "phụ", bắt buộc unique=True
    patient_id = Column(Integer, ForeignKey("patients.id"), unique=True, nullable=False)

    patient = relationship("Patient", back_populates="insurance")


# ============ Medication (N) - Patient (N) ============
class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)

    patients = relationship(
        "Patient", secondary=patient_medication, back_populates="medications"
    )


# ============ (Tùy chọn) Tạo bảng khi chạy trực tiếp ============
if __name__ == "__main__":
    # Đổi thông tin kết nối MySQL cho phù hợp
    engine = create_engine("mysql+pymysql://user:password@localhost:3306/hospital_db")
    Base.metadata.create_all(engine)
    print("Đã tạo xong các bảng: doctors, patients, insurances, medications, patient_medication")