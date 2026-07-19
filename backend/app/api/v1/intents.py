from uuid import uuid4

from fastapi import APIRouter, Request

from app.api.dependencies import SessionDep
from app.core.responses import build_success_response
from app.intent.parser import parse_search_intent
from app.models import IntentParseRecord
from app.schemas.common import ApiResponse
from app.schemas.domain import IntentParseRequest, IntentParseResult

router = APIRouter(prefix="/intents", tags=["intents"])


@router.post(
    "/parse",
    response_model=ApiResponse[IntentParseResult],
    summary="解析自然语言查询意图",
)
async def parse_intent(
    payload: IntentParseRequest,
    request: Request,
    session: SessionDep,
) -> ApiResponse[IntentParseResult]:
    intent, warnings, ambiguous_fields, reference = parse_search_intent(payload)
    parse_id = str(uuid4())
    session.add(
        IntentParseRecord(
            id=parse_id,
            original_query=payload.original_query,
            intent=intent.model_dump(mode="json"),
            warnings=warnings,
            ambiguous_fields=ambiguous_fields,
            reference_time=reference,
        )
    )
    await session.commit()
    result = IntentParseResult(
        parse_id=parse_id,
        intent=intent,
        warnings=warnings,
        ambiguous_fields=ambiguous_fields,
        requires_confirmation=True,
        reference_time=reference,
    )
    return build_success_response(request, result)
