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
