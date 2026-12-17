
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Task(Base):
    __tablename__ = "tasks"

    __table_args__ = (
        CheckConstraint(
            "status IN ('todo', 'in_progress', 'done')",
            name="valid_status",
        ),
        CheckConstraint(
            "priority IN ('low', 'medium', 'high', 'urgent')",
            name="valid_priority",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    created_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="todo",
        server_default="todo",
        nullable=False,
        index=True,
    )

    priority: Mapped[str] = mapped_column(
        String(20),
        default="medium",
        server_default="medium",
        nullable=False,
    )

    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships

    project: Mapped["Project"] = relationship(
        back_populates="tasks",
        foreign_keys=[project_id],
    )

    created_by: Mapped["User"] = relationship(
        back_populates="created_tasks",
        foreign_keys=[created_by_id],
    )

    subtasks: Mapped[list["Subtask"]] = relationship(
        back_populates="task",
        foreign_keys="Subtask.task_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    assignees: Mapped[list["TaskAssignee"]] = relationship(
        back_populates="task",
        foreign_keys="TaskAssignee.task_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    comments: Mapped[list["Comment"]] = relationship(
        back_populates="task",
        foreign_keys="Comment.task_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    change_history: Mapped[list["ChangeHistory"]] = relationship(
        back_populates="task",
        foreign_keys="ChangeHistory.task_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
