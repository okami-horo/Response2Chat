import os
import unittest


os.environ.setdefault("RESPONSE_API_BASE", "http://example.com/v1")

import main


class TestConvertChatToResponseRequest(unittest.TestCase):
    def test_assistant_text_parts_become_output_text(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[
                main.ChatMessage(
                    role="assistant",
                    content=[{"type": "text", "text": "hi"}],
                )
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out["input"][0]["type"], "message")
        self.assertEqual(out["input"][0]["role"], "assistant")
        self.assertEqual(out["input"][0]["content"], [{"type": "output_text", "text": "hi"}])

    def test_assistant_input_text_is_fixed_to_output_text(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[
                main.ChatMessage(
                    role="assistant",
                    content=[{"type": "input_text", "text": "hi"}],
                )
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out["input"][0]["content"], [{"type": "output_text", "text": "hi"}])

    def test_user_text_parts_become_input_text(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[
                main.ChatMessage(
                    role="user",
                    content=[{"type": "text", "text": "hi"}],
                )
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out["input"][0]["role"], "user")
        self.assertEqual(out["input"][0]["content"], [{"type": "input_text", "text": "hi"}])

    def test_system_role_is_converted_to_developer(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[main.ChatMessage(role="system", content="sys")],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out["input"][0]["role"], "developer")
        self.assertEqual(out["input"][0]["content"], [{"type": "input_text", "text": "sys"}])

    def test_assistant_tool_calls_branch_converts_content(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[
                main.ChatMessage(
                    role="assistant",
                    content=[{"type": "text", "text": "call tool"}],
                    tool_calls=[
                        {
                            "id": "call_test",
                            "type": "function",
                            "function": {"name": "do_it", "arguments": "{}"},
                        }
                    ],
                )
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out["input"][0]["type"], "message")
        self.assertEqual(out["input"][0]["role"], "assistant")
        self.assertEqual(out["input"][0]["content"], [{"type": "output_text", "text": "call tool"}])
        self.assertEqual(out["input"][1]["type"], "function_call")
        self.assertEqual(out["input"][1]["call_id"], "call_test")
        self.assertEqual(out["input"][1]["name"], "do_it")

    def test_user_image_url_becomes_input_image(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[
                main.ChatMessage(
                    role="user",
                    content=[{"type": "image_url", "image_url": {"url": "https://example.com/a.png"}}],
                )
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(
            out["input"][0]["content"],
            [{"type": "input_image", "image_url": "https://example.com/a.png"}],
        )

    def test_tools_default_tool_choice_auto(self) -> None:
        req = main.ChatCompletionRequest(
            model="gpt-5.3-codex",
            messages=[main.ChatMessage(role="user", content="hi")],
            tools=[
                {
                    "type": "function",
                    "function": {
                        "name": "do_it",
                        "description": "desc",
                        "parameters": {"type": "object", "properties": {}},
                    },
                }
            ],
        )
        out = main.convert_chat_to_response_request(req)
        self.assertEqual(out.get("tool_choice"), "auto")

    def test_text_tool_call_in_content_is_converted(self) -> None:
        processor = main.ResponseStreamProcessor(
            "chatcmpl-test",
            "gpt-5.3-codex",
            include_usage=True,
            allowed_tool_names={"astrbot_execute_shell"},
        )
        processor.accumulated_content = (
            "前缀。assistant to=functions.astrbot_execute_shell comment "
            "{\"command\":\"echo 1\n"
            "echo 2\"}"
        )
        out = processor.get_accumulated_response()
        self.assertEqual(out["choices"][0]["finish_reason"], "tool_calls")
        msg = out["choices"][0]["message"]
        self.assertEqual(msg["content"], "前缀。")
        self.assertIn("tool_calls", msg)
        tool_call = msg["tool_calls"][0]
        self.assertEqual(tool_call["function"]["name"], "astrbot_execute_shell")
        args = __import__("json").loads(tool_call["function"]["arguments"])
        self.assertEqual(args["command"], "echo 1\necho 2")

    def test_output_item_done_function_call_is_converted(self) -> None:
        processor = main.ResponseStreamProcessor(
            "chatcmpl-test",
            "gpt-5.3-codex",
            include_usage=True,
        )
        processor.process_event(
            "response.output_item.done",
            {
                "item": {
                    "type": "function_call",
                    "call_id": "call_abc",
                    "name": "do_it",
                    "arguments": "{\"x\":1}",
                }
            },
        )
        out = processor.get_accumulated_response()
        self.assertEqual(out["choices"][0]["finish_reason"], "tool_calls")
        msg = out["choices"][0]["message"]
        self.assertIn("tool_calls", msg)
        self.assertEqual(msg["tool_calls"][0]["id"], "call_abc")
        self.assertEqual(msg["tool_calls"][0]["function"]["name"], "do_it")

    def test_response_done_sets_usage_from_response_field(self) -> None:
        processor = main.ResponseStreamProcessor(
            "chatcmpl-test",
            "gpt-5.3-codex",
            include_usage=True,
        )
        processor.process_event(
            "response.done",
            {
                "response": {
                    "usage": {
                        "input_tokens": 1,
                        "output_tokens": 2,
                        "total_tokens": 3,
                    }
                }
            },
        )
        self.assertEqual(
            processor.usage,
            {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        )
