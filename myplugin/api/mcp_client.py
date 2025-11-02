import asyncio
import json
from typing import Any
from django.http import JsonResponse
from fastmcp import FastMCP,Client
from anthropic import Anthropic
from django.views import generic
from openstack_dashboard import api as dashboard_api
from openstack_dashboard.api.rest import urls
from openstack_dashboard.api.rest import utils as rest_utils
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator


class MCPChatClient:
    def __init__(self):
        self.client = None
        self.connected = False
        self.mcp_tools = None
        self.anthropic = Anthropic()

    async def connect(self):
        try:
            self.client = Client("http://localhost:8000/mcp")

            async with self.client:
                self.mcp_tools = await self.client.list_tools()
                print(f"MCP tools available: {self.mcp_tools}")
                self.connected = True

            return True
        except Exception as e:
            print(f"MCP connection error: {e}")
            return False

    async def send_message(self, message):
        if not self.connected or not self.client:
            return "MCP client not connected"

        tool_schemas = [self.to_llm_schema(tool) for tool in self.mcp_tools]

        try:
            return await self.query_llm(message, tool_schemas)
        except Exception as e:
            return str(e)

    def to_llm_schema(self, tool) -> dict[str, Any]:
        raw_schema = (
                getattr(tool, "inputSchema", None)
                or getattr(tool, "input_schema", None)
                or getattr(tool, "parameters", None)
        )

        if raw_schema is None:
            schema: dict[str, Any] = {"type": "object", "properties": {}}
        elif isinstance(raw_schema, dict):
            schema = raw_schema
        elif hasattr(raw_schema, "model_json_schema"):
            schema = raw_schema.model_json_schema()
        elif isinstance(raw_schema, list):
            props, required = {}, []
            for p in raw_schema:
                props[p["name"]] = {
                    "type": p["type"],
                    "description": p.get("description", ""),
                }
                if p.get("required", True):
                    required.append(p["name"])
            schema = {"type": "object", "properties": props}
            if required:
                schema["required"] = required
        else:
            schema = {"type": "object", "properties": {}}

        schema.setdefault("type", "object")
        schema.setdefault("properties", {})
        schema.setdefault("required", list(schema["properties"].keys()))

        return {
            "name": tool.name,
            "description": getattr(tool, "description", ""),
            "input_schema": schema,
        }

    async def query_llm(self, question: str,
                        tool_schemas: list[dict[str, Any]]) -> str:

        resp = self.anthropic.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            tool_choice={"type": "auto"},
            messages=[{"role": "user", "content": question}],
            tools=tool_schemas,
        )

        tool_calls = [c for c in resp.content if c.type == "tool_use"]
        if not tool_calls:
            print("툴 호출 없음, 바로 답변 반환")
            return "".join(x.text for x in resp.content if x.type == "text")

        messages = [
            {"role": "user", "content": question},
            {"role": "assistant", "content": resp.content},
        ]

        for call in tool_calls:
            print(f"call.name: {call.name}, call.id: {call.id}")
            args = call.input
            print(f"args (str): {args}")

            async with self.client:
                result = await self.client.call_tool(call.name, args)

            messages.append({
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": str(result),
                }],
            })

        # HTML 출력을 위한 시스템 메시지
        system_message = """
        응답을 HTML 마크업 형태로 제공해주세요. 
        다음과 같은 HTML 태그를 적절히 사용하세요:
        - <p>문단</p> : 일반 텍스트
        - <ul><li>항목</li></ul> : 목록
        - <strong>강조</strong> : 중요한 내용
        - <code>코드</code> : 코드나 명령어
        - <pre>블록 코드</pre> : 여러 줄 코드
        - <table>, <tr>, <td> : 표 형식 데이터
        응답은 깔끔하고 읽기 쉬운 HTML 구조로 작성하세요.
        전체 width은 최대 800px로 제한합니다.
        """


        final = self.anthropic.messages.create(
            model="claude-haiku-4-5-20251001",
            system=system_message,  # 시스템 메시지 추가
            max_tokens=1024,
            messages=messages,
        )

        return "".join(x.text for x in final.content if x.type == "text")


mcp_client = MCPChatClient()
asyncio.run(mcp_client.connect())


@method_decorator(csrf_exempt, name='dispatch')
@urls.register
class MCPChatView(generic.View):
    url_regex = r'mcp/chat/$'

    @rest_utils.ajax(authenticated=False)
    def post(self, request):
        try:

            data = json.loads(request.body)
            action = data.get('action')

            if action == 'send_message':
                message = data.get('message', '')
                response = asyncio.run(mcp_client.send_message(message))
                return JsonResponse(
                    {
                        "success" : True,
                        "message": response
                    }
                )
            elif action == 'disconnect':
                return JsonResponse({
                    "success": True,
                    "message": "Disconnected"
                })
            else:
                return JsonResponse({'error': 'Invalid action'}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    @rest_utils.ajax(authenticated=False)
    def get(self, request):
        return JsonResponse({
            'status': 'ready'
        })