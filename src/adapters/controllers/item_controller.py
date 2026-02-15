"""Item REST controller"""
from typing import Annotated
from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException, status

from src.containers import Container
from src.domain.models.exceptions import NotFoundException
from src.domain.models.item import Item, ItemCreate, ItemListResponse, ItemUpdate
from src.domain.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Item)
@inject
async def create_item(
    item_data: ItemCreate,
    service: Annotated[ItemService, Depends(Provide[Container.item_service])]
) -> Item:
    """Create a new item"""
    return service.create_item(item_data)


@router.get("/{item_id}", response_model=Item)
@inject
async def get_item(
    item_id: UUID,
    service: Annotated[ItemService, Depends(Provide[Container.item_service])]
) -> Item:
    """Get item by ID"""
    try:
        return service.get_item(item_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/", response_model=ItemListResponse)
@inject
async def list_items(
    offset: int = 0,
    limit: int = 10,
    is_active: bool | None = None,
    service: Annotated[ItemService, Depends(Provide[Container.item_service])]
) -> ItemListResponse:
    """List items with pagination"""
    items, total = service.list_items(offset=offset, limit=limit, is_active=is_active)
    return ItemListResponse(items=items, total=total, offset=offset, limit=limit)


@router.put("/{item_id}", response_model=Item)
@inject
async def update_item(
    item_id: UUID,
    item_data: ItemUpdate,
    service: Annotated[ItemService, Depends(Provide[Container.item_service])]
) -> Item:
    """Update an item"""
    try:
        return service.update_item(item_id, item_data)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_item(
    item_id: UUID,
    service: Annotated[ItemService, Depends(Provide[Container.item_service])]
) -> None:
    """Delete an item"""
    try:
        service.delete_item(item_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
