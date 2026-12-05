from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="District Ideas API",
    description="API для сбора и голосования за идеи по улучшению района",
    version="1.0.0",
)

# Разрешаем запросы с любых доменов (необходимо для фронтенда на GitHub Pages)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class IdeaStatus(str, Enum):
    NEW = "Новая"
    IN_REVIEW = "На рассмотрении"
    APPROVED = "Одобрена"
    IMPLEMENTED = "Реализована"


class IdeaCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100, description="Заголовок идеи")
    description: str = Field(..., min_length=5, max_length=1000, description="Подробное описание")
    category: str = Field(..., min_length=2, max_length=50, description="Категория (Благоустройство, Транспорт и т.д.)")
    author: str = Field(..., min_length=2, max_length=50, description="Имя автора")


class StatusUpdate(BaseModel):
    status: IdeaStatus


class Idea(IdeaCreate):
    id: int
    votes: int = 0
    status: IdeaStatus = IdeaStatus.NEW


# Хранилище в памяти с начальными данными
ideas_db: List[Idea] = [
    Idea(
        id=1,
        title="Велопарковка у входа в парк",
        description="Установить крытую парковку на 15 велосипедов возле центрального входа.",
        category="Транспорт",
        author="Алексей",
        votes=12,
        status=IdeaStatus.IN_REVIEW,
    ),
    Idea(
        id=2,
        title="Освещение детской площадки",
        description="Добавить два светодиодных фонаря во дворе дома №14.",
        category="Благоустройство",
        author="Мария",
        votes=25,
        status=IdeaStatus.APPROVED,
    ),
]
next_id = 3


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}


@app.get("/ideas", response_model=List[Idea], tags=["Ideas"])
def get_ideas(category: Optional[str] = None, status: Optional[IdeaStatus] = None):
    result = ideas_db
    if category:
        result = [i for i in result if i.category.lower() == category.lower()]
    if status:
        result = [i for i in result if i.status == status]
    return result


@app.post("/ideas", response_model=Idea, status_code=201, tags=["Ideas"])
def create_idea(idea_in: IdeaCreate):
    global next_id
    new_idea = Idea(
        id=next_id,
        title=idea_in.title,
        description=idea_in.description,
        category=idea_in.category,
        author=idea_in.author,
        votes=0,
        status=IdeaStatus.NEW,
    )
    ideas_db.append(new_idea)
    next_id += 1
    return new_idea


@app.post("/ideas/{idea_id}/vote", response_model=Idea, tags=["Ideas"])
def vote_for_idea(idea_id: int):
    for idea in ideas_db:
        if idea.id == idea_id:
            idea.votes += 1
            return idea
    raise HTTPException(status_code=404, detail="Идея не найдена")


@app.patch("/ideas/{idea_id}/status", response_model=Idea, tags=["Ideas"])
def update_idea_status(idea_id: int, status_in: StatusUpdate):
    for idea in ideas_db:
        if idea.id == idea_id:
            idea.status = status_in.status
            return idea
    raise HTTPException(status_code=404, detail="Идея не найдена")

