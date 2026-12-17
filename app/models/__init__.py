from app.models.base import Base
import app.models.user
import app.models.project
import app.models.project_member
import app.models.task
import app.models.taskAssignee
import app.models.subtask
import app.models.comment
import app.models.change_history

print(sorted(Base.metadata.tables.keys()))