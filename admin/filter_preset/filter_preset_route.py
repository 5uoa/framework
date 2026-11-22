"""筛选方案共享接口。"""

from fastapi import APIRouter, Request

from .filter_preset_controller import FilterPresetController


router = APIRouter(prefix="/admin/filter-preset", tags=["筛选方案"])


@router.post("/list")
async def list_presets(request: Request):
    return await FilterPresetController(request).list_presets()


@router.post("/save")
async def save_preset(request: Request):
    return await FilterPresetController(request).save_preset()


@router.post("/update")
async def update_preset(request: Request):
    return await FilterPresetController(request).update_preset()


@router.post("/delete")
async def delete_preset(request: Request):
    return await FilterPresetController(request).delete_preset()
