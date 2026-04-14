from openai import OpenAI
import json
import sys
from typing import Any
from config import BASE_URL
from tools import execute_function, should_execute_tool
from memory import MemoryStore
from planner import build_planning_note


SYSTEM_PROMPT = (
    "你是一个严谨的智能助手。回答必须紧扣用户问题，不要主动扩展无关信息。"
    "只有在用户明确询问时间/日期时，才允许调用 get_current_time。"
    "不要虚构用户信息；不确定就明确说明不知道。"
    "除非用户明确询问时间信息，否则不要主动输出当前时间、日期、星期、时区。"
)


class VolcAgent:
    def __init__(self, api_key, tools, model, max_memory_turns=10):
        self.client = OpenAI(base_url=BASE_URL, api_key=api_key)
        self.model = model
        self.tools = tools
        self.max_memory_turns = max_memory_turns
        self.history = []
        self.memory = MemoryStore()

        if not tools:
            raise ValueError("tools 不能为空")

        if not model:
            raise ValueError("model 不能为空")

        if not api_key:
            raise ValueError("api_key 不能为空")
        if max_memory_turns <= 0:
            raise ValueError("max_memory_turns 必须大于 0")

    def _extract_text(self, response):
        if getattr(response, "output_text", None):
            return response.output_text

        for out in getattr(response, "output", []):
            if getattr(out, "type", None) != "message":
                continue
            for content in getattr(out, "content", []):
                text = getattr(content, "text", None)
                if text:
                    return text
        return ""

    def _print_stream_text(self, text):
        for ch in text:
            print(ch, end="", flush=True)
        sys.stdout.flush()

    def _build_input_messages(self, user_query, extra_system_notes=None):
        messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for note in extra_system_notes or []:
            if note:
                messages.append({"role": "system", "content": note})
        messages.extend(self.history)
        messages.append({"role": "user", "content": user_query})
        return messages

    def _trim_history(self):
        max_messages = self.max_memory_turns * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def _save_turn(self, user_query, assistant_text):
        self.history.append({"role": "user", "content": user_query})
        self.history.append({"role": "assistant", "content": assistant_text})
        self._trim_history()

    def run(self, user_query, stream=True, max_steps=8):
        print("[AGENT] 开始处理请求")
        self.memory.update_from_user_query(user_query)
        memory_answer = self.memory.try_answer(user_query)
        if memory_answer:
            print("[AGENT] 命中记忆直答")
            final_text = memory_answer
            self._save_turn(user_query, final_text)
            if stream and final_text:
                self._print_stream_text(final_text)
                return ""
            return final_text

        memory_note = self.memory.build_memory_note()
        planning_note = build_planning_note(user_query)
        input_messages = self._build_input_messages(
            user_query, extra_system_notes=[memory_note, planning_note]
        )

        try:
            response = self.client.responses.create(
                model=self.model,
                input=input_messages,  # type: ignore[arg-type]
                tools=self.tools,
                tool_choice="auto",
            )
        except Exception as exc:
            final_text = f"请求失败：{exc}"
            if stream:
                self._print_stream_text(final_text)
                return ""
            return final_text

        steps = 0
        while steps < max_steps:
            print(f"[AGENT] 执行步骤 {steps + 1}/{max_steps}")
            tool_calls = [
                out
                for out in getattr(response, "output", [])
                if getattr(out, "type", None) == "function_call"
            ]

            if not tool_calls:
                break

            function_outputs = []
            for tool_call in tool_calls:
                func_name = tool_call.name
                arguments = tool_call.arguments
                try:
                    args = json.loads(arguments) if arguments else {}
                except Exception:
                    args = {}

                print(f"🔧 调用函数：{func_name}")
                allowed, deny_message = should_execute_tool(func_name, user_query, args)
                if not allowed:
                    result = deny_message
                else:
                    result = execute_function(func_name, args)
                    self.memory.update_from_tool_result(func_name, result)
                print(f"✅ {result}")

                call_id = getattr(tool_call, "call_id", None) or getattr(
                    tool_call, "id", None
                )
                if call_id:
                    function_outputs.append(
                        {
                            "type": "function_call_output",
                            "call_id": call_id,
                            "output": result,
                        }
                    )

            if not function_outputs:
                break

            try:
                response = self.client.responses.create(
                    model=self.model,
                    previous_response_id=response.id,
                    input=function_outputs,
                    tools=self.tools,
                    tool_choice="auto",
                )
            except Exception as exc:
                final_text = f"工具执行后续请求失败：{exc}"
                if stream:
                    self._print_stream_text(final_text)
                    return ""
                return final_text
            steps += 1

        if steps >= max_steps:
            print("[AGENT] 达到最大步骤数，停止继续调用工具")

        final_text = self._extract_text(response)
        if final_text:
            self.memory.update_from_assistant_text(final_text)
            self._save_turn(user_query, final_text)
        if stream and final_text:
            self._print_stream_text(final_text)
            return ""
        return final_text
