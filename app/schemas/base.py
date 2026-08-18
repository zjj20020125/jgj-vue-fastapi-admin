from typing import Any, Optional
from decimal import Decimal

from fastapi.responses import JSONResponse


def serialize_data(data: Any) -> Any:
    if data is None:
        return None
    if isinstance(data, Decimal):
        return float(data)
    if hasattr(data, 'model_dump'):
        return serialize_data(data.model_dump())
    if hasattr(data, 'dict'):
        return serialize_data(data.dict())
    if hasattr(data, '__dict__'):
        result = {}
        for key, value in data.__dict__.items():
            if not key.startswith('_'):
                result[key] = serialize_data(value)
        return result
    if hasattr(data, 'isoformat'):
        return data.isoformat()
    if isinstance(data, list):
        return [serialize_data(item) for item in data]
    if isinstance(data, dict):
        return {key: serialize_data(value) for key, value in data.items()}
    return data


class Success(JSONResponse):
    def __init__(
        self,
        code: int = 200,
        msg: Optional[str] = "OK",
        data: Optional[Any] = None,
        **kwargs,
    ):
        serialized_data = serialize_data(data)
        content = {"code": code, "msg": msg, "data": serialized_data}
        content.update(kwargs)
        super().__init__(content=content, status_code=code)


class Fail(JSONResponse):
    def __init__(
        self,
        code: int = 400,
        msg: Optional[str] = None,
        data: Optional[Any] = None,
        **kwargs,
    ):
        serialized_data = serialize_data(data)
        content = {"code": code, "msg": msg, "data": serialized_data}
        content.update(kwargs)
        super().__init__(content=content, status_code=code)


class SuccessExtra(JSONResponse):
    def __init__(
        self,
        code: int = 200,
        msg: Optional[str] = None,
        data: Optional[Any] = None,
        total: int = 0,
        page: int = 1,
        page_size: int = 20,
        **kwargs,
    ):
        content = {
            "code": code,
            "msg": msg,
            "data": data,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
        content.update(kwargs)
        super().__init__(content=content, status_code=code)
