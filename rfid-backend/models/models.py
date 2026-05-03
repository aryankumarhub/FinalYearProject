from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True)
    rfid_uid   = Column(String(50),  unique=True, nullable=False)
    name       = Column(String(200), nullable=False)
    role       = Column(String(50),  nullable=False)
    email      = Column(String(200), unique=True,  nullable=True)
    is_active  = Column(Boolean,     default=True,  nullable=False)
    created_at = Column(DateTime,    nullable=True)


class Box(Base):
    __tablename__ = "boxes"

    id            = Column(Integer, primary_key=True)
    box_id        = Column(String(50), unique=True, nullable=False)
    current_stock = Column(Integer, default=0, nullable=False)
    is_active     = Column(Boolean, default=True, nullable=False)


class BoxPermission(Base):
    __tablename__ = "permissions"

    id           = Column(Integer, primary_key=True)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=False)
    box_id       = Column(Integer, ForeignKey("boxes.id"), nullable=False)
    allowed_days = Column(String(100), nullable=False)
    time_from    = Column(String(10),  nullable=False)
    time_to      = Column(String(10),  nullable=False)
    daily_limit  = Column(Integer, nullable=False)
    granted_by   = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active    = Column(Boolean, default=True, nullable=False)


class AccessLog(Base):
    __tablename__ = "access_logs"

    id         = Column(Integer, primary_key=True)
    rfid_uid   = Column(String(50),  nullable=True)
    box_id     = Column(Integer, ForeignKey("boxes.id"), nullable=True)
    user_id    = Column(Integer, ForeignKey("users.id"), nullable=True)
    decision   = Column(String(20),  nullable=False)
    reason     = Column(String(300), nullable=True)
    session_id = Column(String(100), nullable=True)
    timestamp  = Column(DateTime,    nullable=False)
    user = relationship("User", foreign_keys=[user_id])
    box  = relationship("Box",  foreign_keys=[box_id])

class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"

    id             = Column(Integer, primary_key=True)
    session_id     = Column(String(100), nullable=True)
    user_id        = Column(Integer, ForeignKey("users.id"), nullable=False)
    box_id         = Column(Integer, ForeignKey("boxes.id"), nullable=False)
    quantity_taken = Column(Integer, nullable=False)
    purpose        = Column(String(300), nullable=True)
    submitted_at   = Column(DateTime, nullable=False)


class ExceptionEvent(Base):
    __tablename__ = "exception_events"

    id          = Column(Integer, primary_key=True)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=True)
    box_id      = Column(Integer, ForeignKey("boxes.id"), nullable=True)
    event_type  = Column(String(50),  nullable=False)
    description = Column(String(500), nullable=True)
    timestamp   = Column(DateTime,    nullable=False)
