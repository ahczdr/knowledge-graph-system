"""知识图谱 API 路由"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.core.database import get_db
from backend.app.api.users import get_current_user
from backend.app.models.user import User
from backend.app.models.knowledge_graph import Entity, Relation
from backend.app.schemas.knowledge_graph import EntityCreate, EntityResponse, EntityListResponse, RelationCreate, RelationResponse, RelationListResponse, GraphData, GraphNode, GraphEdge

router = APIRouter(prefix="/kg", tags=["知识图谱"])

ENTITY_TYPES = ["Person", "Organization", "Concept", "Event", "Document"]
RELATION_TYPES = ["contains", "authored_by", "related_to", "part_of", "depends_on", "follows"]


@router.post("/entities", response_model=EntityResponse, status_code=status.HTTP_201_CREATED)
async def create_entity(entity: EntityCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if entity.entity_type not in ENTITY_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"无效的实体类型: {', '.join(ENTITY_TYPES)}")
    
    db_entity = Entity(name=entity.name, entity_type=entity.entity_type, description=entity.description, properties=entity.properties or {}, created_by=current_user.id)
    db.add(db_entity)
    await db.commit()
    await db.refresh(db_entity)
    return db_entity


@router.get("/entities", response_model=EntityListResponse)
async def list_entities(skip: int = 0, limit: int = 100, entity_type: str = None, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Entity).where(Entity.created_by == current_user.id)
    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
    total_result = await db.execute(query)
    total = len(total_result.scalars().all())
    query = query.offset(skip).limit(limit).order_by(Entity.created_at.desc())
    result = await db.execute(query)
    return EntityListResponse(total=total, items=result.scalars().all())


@router.delete("/entities/{entity_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entity(entity_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Entity).where(Entity.id == entity_id, Entity.created_by == current_user.id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="实体不存在")
    
    rel_result = await db.execute(select(Relation).where((Relation.source_entity_id == entity_id) | (Relation.target_entity_id == entity_id)))
    for rel in rel_result.scalars().all():
        await db.delete(rel)
    
    await db.delete(entity)
    await db.commit()


@router.post("/relations", response_model=RelationResponse, status_code=status.HTTP_201_CREATED)
async def create_relation(relation: RelationCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if relation.relation_type not in RELATION_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"无效的关系类型: {', '.join(RELATION_TYPES)}")
    
    source_result = await db.execute(select(Entity).where(Entity.id == relation.source_entity_id, Entity.created_by == current_user.id))
    if not source_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="源实体不存在")
    
    target_result = await db.execute(select(Entity).where(Entity.id == relation.target_entity_id, Entity.created_by == current_user.id))
    if not target_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="目标实体不存在")
    
    db_relation = Relation(relation_type=relation.relation_type, source_entity_id=relation.source_entity_id, target_entity_id=relation.target_entity_id, properties=relation.properties or {}, created_by=current_user.id)
    db.add(db_relation)
    await db.commit()
    await db.refresh(db_relation)
    return db_relation


@router.get("/relations", response_model=RelationListResponse)
async def list_relations(skip: int = 0, limit: int = 100, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Relation).where(Relation.created_by == current_user.id)
    total_result = await db.execute(query)
    total = len(total_result.scalars().all())
    query = query.offset(skip).limit(limit).order_by(Relation.created_at.desc())
    result = await db.execute(query)
    return RelationListResponse(total=total, items=result.scalars().all())


@router.get("/graph", response_model=GraphData)
async def get_graph(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    entities_result = await db.execute(select(Entity).where(Entity.created_by == current_user.id))
    entities = entities_result.scalars().all()
    relations_result = await db.execute(select(Relation).where(Relation.created_by == current_user.id))
    relations = relations_result.scalars().all()
    
    nodes = [GraphNode(id=e.id, name=e.name, entity_type=e.entity_type, properties=e.properties) for e in entities]
    edges = [GraphEdge(id=r.id, source=r.source_entity_id, target=r.target_entity_id, relation_type=r.relation_type, properties=r.properties) for r in relations]
    return GraphData(nodes=nodes, edges=edges)


@router.get("/entity-types")
async def get_entity_types():
    return ENTITY_TYPES


@router.get("/relation-types")
async def get_relation_types():
    return RELATION_TYPES