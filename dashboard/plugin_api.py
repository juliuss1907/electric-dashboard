from contextlib import closing
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
from fastapi import APIRouter
from pydantic import BaseModel, Field

spec = spec_from_file_location('electric_store', Path(__file__).with_name('store.py'))
if spec is None or spec.loader is None:
    raise ImportError('Không tìm thấy mô-đun lưu điện năng')
store = module_from_spec(spec)
spec.loader.exec_module(store)
DB = store.DB
router = APIRouter()


class Price(BaseModel):
    rate: int = Field(strict=True, ge=1, le=1_000_000)


@router.get('/summary')
def summary():
    with closing(store.open_db(DB)) as db:
        db.execute('BEGIN')
        return store.report(db)


@router.post('/rate')
def change(price: Price):
    with closing(store.open_db(DB)) as db, db:
        db.execute('REPLACE INTO price VALUES(1,?)', (price.rate,))
        return {'rate': price.rate}
