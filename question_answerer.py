#!/usr/bin/env python3
"""
Question Answerer with Web Search and LLM inference.
Uses DuckDuckGo for web search and Groq for LLM inference.
"""

import json
import os
from typing import Dict, Optional, List
from ddgs import DDGS
from groq import Groq
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


class QuestionAnswerer:
    """Answer questions using web search and LLM inference."""

    def __init__(self, groq_api_key: str, model: str = "llama-3.3-70b-versatile", fetch_urls: bool = True, max_urls: int = 3):
        """
        Initialize the question answerer.

        Args:
            groq_api_key: Your Groq API key
            model: The Groq model to use (default: llama-3.3-70b-versatile)
            fetch_urls: Whether to fetch and read actual URL content (default: True)
            max_urls: Maximum number of URLs to fetch content from (default: 3)
        """
        self.groq_client = Groq(api_key=groq_api_key)
        self.model = model
        self.fetch_urls = fetch_urls
        self.max_urls = max_urls

    def fetch_url_content(self, url: str, max_chars: int = 5000) -> str:
        """
        Fetch and extract text content from a URL.

        Args:
            url: The URL to fetch
            max_chars: Maximum characters to extract (default: 5000)

        Returns:
            Extracted text content or error message
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            # Get text content
            text = soup.get_text(separator=' ', strip=True)

            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            text = ' '.join(line for line in lines if line)

            # Truncate if too long
            if len(text) > max_chars:
                text = text[:max_chars] + "..."

            return text

        except Exception as e:
            return f"Error fetching URL: {str(e)[:100]}"

    def search_web(self, query: str, max_results: int = 5) -> str:
        """
        Search the web using DuckDuckGo and optionally fetch URL content.

        Args:
            query: Search query
            max_results: Maximum number of results to return

        Returns:
            Formatted search results as a string
        """
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

                if not results:
                    return "No search results found."

                # Format results for the LLM
                formatted_results = []
                urls_fetched = 0

                for i, result in enumerate(results, 1):
                    title = result.get('title', 'No title')
                    body = result.get('body', 'No description')
                    url = result.get('href', 'No URL')

                    result_text = f"{i}. {title}\n   {body}\n   URL: {url}\n"

                    # Fetch actual URL content if enabled
                    if self.fetch_urls and urls_fetched < self.max_urls and url != 'No URL':
                        print(f"   Fetching content from: {urlparse(url).netloc}...")
                        content = self.fetch_url_content(url)
                        if not content.startswith("Error"):
                            result_text += f"   Full Content: {content}\n"
                            urls_fetched += 1

                    formatted_results.append(result_text)

                return "\n".join(formatted_results)

        except Exception as e:
            return f"Error searching the web: {e}"

    def answer_question(self, question: str) -> Dict[str, str]:
        """
        Answer a question using web search and LLM inference.

        Args:
            question: The question to answer

        Returns:
            Dict with 'boolean_answer' (yes/no) and 'reasoning' (explanation)
        """
        try:
            # Step 1: Search the web
            print(f"Searching the web for: {question}")
            search_results = self.search_web(question)

            # Step 2: Create prompt for LLM
            prompt = f"""You are a helpful assistant that answers questions based on web search results.

Question: {question}

Web Search Results:
{search_results}

Based on the search results above, answer the question with a clear yes or no, and provide reasoning.

Respond in the following JSON format:
{{
  "boolean_answer": "yes" or "no",
  "reasoning": "Your detailed explanation here"
}}

Only respond with valid JSON, nothing else."""

            # Step 3: Get LLM response
            print("Getting answer from LLM...")
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            # Parse the response
            response_text = chat_completion.choices[0].message.content
            answer = json.loads(response_text)

            return {
                "boolean_answer": answer.get("boolean_answer", "unknown"),
                "reasoning": answer.get("reasoning", "No reasoning provided")
            }

        except Exception as e:
            return {
                "boolean_answer": "error",
                "reasoning": f"Error processing question: {e}"
            }

def load_config(config_path: str = "config.json") -> Dict:
    """Load configuration from JSON file."""
    with open(config_path, 'r') as f:
        return json.load(f)


if __name__ == "__main__":
    # Example usage
    config = load_config()

    # Initialize with Groq API key from config
    qa = QuestionAnswerer(groq_api_key=config.get("groq_api_key", ""))

    # Example question
    question = "Are the Blue Jays and the Dodgers having a decider match today?"

    print(f"\nQuestion: {question}\n")
    answer = qa.answer_question(question)

    print(f"\nAnswer: {answer['boolean_answer']}")
    print(f"Reasoning: {answer['reasoning']}")
    print(f"\nFull response:")
    print(json.dumps(answer, indent=2))
