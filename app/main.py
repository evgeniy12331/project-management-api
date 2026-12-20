from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from app.routers.comment import router as comment_router
from app.routers.change_history import router as change_history_router
from app.routers.auth import router as auth_router
from app.routers.user import router as user_router
from app.routers.task import router as task_router
from app.routers.subtask import router as subtask_router
from app.routers.task_assignee import router as task_assignee_router
from app.routers.project import router as project_router
from app.core.exceptions import (
NotFoundException,
ForbiddenException,
ConflictException
)

app = FastAPI()

@app.exception_handler(NotFoundException)
async def not_found_handler(
        request: Request,
        exc: NotFoundException
):
    return JSONResponse(status_code=404,content={'detail': exc.message})

@app.exception_handler(ForbiddenException)
async def forbidden_handler(
        request: Request,
        exc: ForbiddenException
):
    return JSONResponse(status_code=403, content={'detail': exc.message})

@app.exception_handler(ConflictException)
async def conflict_handler(
        request: Request,
        exc: ConflictException
):
    return JSONResponse(status_code=409, content={'detail': exc.message})

app.include_router(
    auth_router,
    prefix='/auth'
)
app.include_router(
    user_router,
    prefix='/users',
)
app.include_router(
    task_router,
    prefix='/task')

app.include_router(
    project_router,
    prefix='/project')

app.include_router(
    task_assignee_router,
    prefix='/tasks'
)

app.include_router(
    subtask_router,
    prefix="/tasks",
)

app.include_router(
    comment_router,
    prefix='/comment'
)

app.include_router(change_history_router,
                   prefix='/history')