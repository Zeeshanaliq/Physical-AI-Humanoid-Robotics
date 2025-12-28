


import openai
from typing import List, Dict, Any
from backend.config import config


class OpenAIClientWrapper:
    """Wrapper class for OpenAI client with simplified methods for agent functionality"""

    def __init__(self):
        # Set the API key from configuration
        openai.api_key = config.openai_api_key

    def generate_response(self, prompt: str, context: List[str] = None, model: str = "gpt-3.5-turbo") -> str:
        """
        Generate a response from OpenAI based on the prompt and context

        Args:
            prompt: The user's query
            context: List of relevant content to provide context
            model: The OpenAI model to use

        Returns:
            Generated response string
        """
        try:
            # Build the full prompt with context if provided
            full_prompt = prompt
            if context:
                context_str = "\n\nRelevant context:\n" + "\n".join(context)
                full_prompt = f"{context_str}\n\nQuestion: {prompt}\n\nPlease provide an answer based on the above context."

            # Create messages for the chat completion
            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful assistant that answers questions based on the provided context. Use only the information in the context to answer the question. If the answer is not in the context, say so."
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ]

            # Call the OpenAI API
            response = openai.ChatCompletion.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )

            # Extract the response text
            return response.choices[0].message.content.strip()

        except Exception as e:
            # Handle any errors during API call
            print(f"Error calling OpenAI API: {str(e)}")
            raise

    def embed_text(self, text: str, model: str = "text-embedding-ada-002") -> List[float]:
        """
        Generate embeddings for a text using OpenAI's embedding model

        Args:
            text: Text to embed
            model: The embedding model to use

        Returns:
            List of embedding values
        """
        try:
            response = openai.Embedding.create(
                input=text,
                model=model
            )
            return response.data[0].embedding

        except Exception as e:
            # Handle any errors during embedding
            print(f"Error generating embeddings: {str(e)}")
            raise

    def health_check(self) -> bool:
        """
        Check if the OpenAI client is healthy and accessible

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try a simple API call to check health
            response = openai.Model.list()
            return len(response.data) > 0
        except Exception:
            return False