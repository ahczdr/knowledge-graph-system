"""知识图谱相关 Pydantic Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class EntityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    entity_type: str
    description: Optional[str] = None
    properties: Optional[Dict[str, Any]] = {}


class EntityCreate(EntityBase):
    pass


class EntityUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None


class EntityResponse(EntityBase):
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EntityListResponse(BaseModel):
    total: int
    items: List[EntityResponse]


class RelationBase(BaseModel):
    relation_type: str
    source_entity_id: int
    target_entity_id: int
    properties: Optional[Dict[str, Any]] = {}


class RelationCreate(RelationBase):
    pass


class RelationResponse(RelationBase):
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RelationListResponse(BaseModel):
    total: int
    items: List[RelationResponse]


class GraphNode(BaseModel):
    id: int
    name: str
    entity_type: str
    properties: Optional[Dict[str, Any]] = {}


class GraphEdge(BaseModel):
    id: int
    source: int
    target: int
    relation_type: str
    properties: Optional[Dict[str, Any]] = {}


class GraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]