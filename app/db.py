import os
import uuid
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import DateTime, Index, Text, create_engine, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

load_dotenv()

# Hosts such as Neon give "postgresql://..."; SQLAlchemy needs the driver name too.
DATABASE_URL = os.environ["DATABASE_URL"].replace(
    "postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Research(Base):
    __tablename__ = "research"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    question: Mapped[str] = mapped_column(Text)
    report: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="running")  # running, done, failed
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())

    # The database itself allows only one running row, so your Groq and Tavily
    # quota cannot be used up by many requests at once.
    __table_args__ = (
        Index("one_running_research", "status", unique=True,
              postgresql_where=text("status = 'running'")),
    )
