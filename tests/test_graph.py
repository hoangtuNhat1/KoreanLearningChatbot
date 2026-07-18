import unittest
from unittest.mock import MagicMock, patch
from langchain_core.messages import AIMessage

# Mock the environment variable before importing config/llm
with patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "mock_token", "GEMINI_API_KEY": "mock_key"}):
    from llm.graph import KoreanLearningGraph

class TestKoreanLearningGraph(unittest.TestCase):
    
    @patch("llm.graph.ChatGoogleGenerativeAI")
    def setUp(self, mock_llm_class):
        # Setup mocks for ChatGoogleGenerativeAI
        self.mock_llm_instance = MagicMock()
        mock_llm_class.return_value = self.mock_llm_instance
        
        # Instantiate the graph
        self.learner_graph = KoreanLearningGraph()

    async def test_get_response_success(self):
        # Mock LLM invoke return value
        mock_message = AIMessage(content="안녕하세요! Trình độ của bạn đã được cập nhật.")
        self.mock_llm_instance.invoke.return_value = mock_message
        
        # Test get_response returns AI content
        user_id = "test_user_123"
        message_content = "Hello teacher"
        
        response = await self.learner_graph.get_response(
            user_id=user_id,
            message_content=message_content,
            level="beginner",
            mode="chat"
        )
        
        self.assertEqual(response, "안녕하세요! Trình độ của bạn đã được cập nhật.")
        self.mock_llm_instance.invoke.assert_called_once()

if __name__ == "__main__":
    unittest.main()
