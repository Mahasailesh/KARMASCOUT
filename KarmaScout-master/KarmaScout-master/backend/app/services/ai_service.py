"""AI service for opportunity scoring and draft generation.

Supports multiple providers:
- Ollama (FREE, local) - Recommended for open-source models
- Groq (free tier) - Cloud-based Llama
- Gemini (free tier) - Google's model
"""

import httpx
from abc import ABC, abstractmethod
from ..models import DraftReply
from ..config import settings


class AIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def score_opportunity(
        self,
        title: str,
        content: str,
        subreddit: str,
    ) -> float:
        """Score a Reddit post for opportunity (0-10)."""
        pass
    
    @abstractmethod
    async def generate_drafts(
        self,
        title: str,
        content: str,
        product_context: str,
    ) -> DraftReply:
        """Generate 3 draft reply variations."""
        pass
    
    @abstractmethod
    async def vibe_check(
        self,
        subreddit: str,
        content: str,
    ) -> dict:
        """Analyze if self-promotion is risky in this context."""
        pass


class OllamaProvider(AIProvider):
    """
    Ollama provider - 100% FREE and open-source!
    
    Run locally with models like Llama 3, Mistral, Gemma.
    
    Setup:
    1. Install Ollama: https://ollama.ai
    2. Pull a model: ollama pull llama3.2
    3. Start server: ollama serve (runs on localhost:11434)
    """
    
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
    
    async def _chat(self, prompt: str, max_tokens: int = 500) -> str:
        """Send a chat request to Ollama."""
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.7,
                    }
                }
            )
            response.raise_for_status()
            return response.json().get("response", "")
    
    async def score_opportunity(
        self,
        title: str,
        content: str,
        subreddit: str,
    ) -> float:
        """Score opportunity using Ollama."""
        prompt = f"""Analyze this Reddit post and score the marketing opportunity from 0-10.
Consider: intent, recency potential, sentiment, and engagement likelihood.

Subreddit: r/{subreddit}
Title: {title}
Content: {content}

Respond with ONLY a single number between 0 and 10. Nothing else."""

        try:
            response = await self._chat(prompt, max_tokens=10)
            # Extract just the number
            import re
            numbers = re.findall(r'\d+\.?\d*', response)
            if numbers:
                score = float(numbers[0])
                return min(max(score, 0), 10)
            return 5.0
        except Exception as e:
            print(f"Ollama scoring error: {e}")
            return 5.0
    
    async def generate_drafts(
        self,
        title: str,
        content: str,
        product_context: str,
    ) -> DraftReply:
        """Generate 3 draft replies using Ollama."""
        prompt = f"""Generate 3 Reddit reply variations for this post. Be helpful, not salesy.

Post Title: {title}
Post Content: {content}
Your Product Context: {product_context}

Generate exactly 3 versions:
1. CASUAL: Short, friendly, conversational (2-3 sentences)
2. HELPFUL: Detailed, problem-solving, includes specific advice (4-5 sentences)
3. EMPATHETIC: Understanding, shares similar experience, supportive (3-4 sentences)

Format your response EXACTLY as:
CASUAL: [your casual reply]
HELPFUL: [your helpful reply]
EMPATHETIC: [your empathetic reply]"""

        try:
            response = await self._chat(prompt, max_tokens=600)
            return self._parse_drafts(response)
        except Exception as e:
            print(f"Ollama drafts error: {e}")
            return DraftReply(
                casual="I'd recommend checking out some alternatives that might help.",
                helpful="This is a common challenge. Here are some things to consider...",
                empathetic="I totally understand your frustration. I've been there too."
            )
    
    async def vibe_check(
        self,
        subreddit: str,
        content: str,
    ) -> dict:
        """Check if self-promotion is risky using Ollama."""
        prompt = f"""Analyze this subreddit context for self-promotion risk.

Subreddit: r/{subreddit}
Post Content: {content}

Consider:
- Does this subreddit typically welcome product recommendations?
- Is the post asking for solutions?
- Are there signs of anti-spam sentiment?

Respond in EXACTLY this format:
RISK: [low/medium/high]
REASON: [one brief sentence]"""

        try:
            response = await self._chat(prompt, max_tokens=100)
            lines = response.strip().split("\n")
            risk = "medium"
            reason = ""
            
            for line in lines:
                if "RISK:" in line.upper():
                    risk_text = line.split(":", 1)[-1].strip().lower()
                    if "low" in risk_text:
                        risk = "low"
                    elif "high" in risk_text:
                        risk = "high"
                    else:
                        risk = "medium"
                elif "REASON:" in line.upper():
                    reason = line.split(":", 1)[-1].strip()
            
            return {"risk": risk, "reason": reason}
        except Exception as e:
            print(f"Ollama vibe check error: {e}")
            return {"risk": "medium", "reason": "Unable to analyze"}
    
    def _parse_drafts(self, text: str) -> DraftReply:
        """Parse AI response into DraftReply."""
        casual = ""
        helpful = ""
        empathetic = ""
        
        lines = text.split("\n")
        current = None
        
        for line in lines:
            upper_line = line.upper()
            if "CASUAL:" in upper_line:
                current = "casual"
                casual = line.split(":", 1)[-1].strip()
            elif "HELPFUL:" in upper_line:
                current = "helpful"
                helpful = line.split(":", 1)[-1].strip()
            elif "EMPATHETIC:" in upper_line:
                current = "empathetic"
                empathetic = line.split(":", 1)[-1].strip()
            elif current and line.strip():
                if current == "casual":
                    casual += " " + line.strip()
                elif current == "helpful":
                    helpful += " " + line.strip()
                elif current == "empathetic":
                    empathetic += " " + line.strip()
        
        return DraftReply(casual=casual, helpful=helpful, empathetic=empathetic)


class GroqProvider(AIProvider):
    """Groq API provider using Llama 3 (free tier available)."""
    
    def __init__(self):
        from groq import AsyncGroq
        self.client = AsyncGroq(api_key=settings.groq_api_key)
        self.model = "llama-3.1-70b-versatile"
    
    async def score_opportunity(
        self,
        title: str,
        content: str,
        subreddit: str,
    ) -> float:
        """Score opportunity using Groq."""
        prompt = f"""Analyze this Reddit post and score the marketing opportunity from 0-10.
Consider: intent, recency potential, sentiment, and engagement likelihood.

Subreddit: r/{subreddit}
Title: {title}
Content: {content}

Respond with ONLY a number between 0 and 10."""

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10,
        )
        
        try:
            score = float(response.choices[0].message.content.strip())
            return min(max(score, 0), 10)
        except ValueError:
            return 5.0
    
    async def generate_drafts(
        self,
        title: str,
        content: str,
        product_context: str,
    ) -> DraftReply:
        """Generate 3 draft replies using Groq."""
        prompt = f"""Generate 3 Reddit reply variations for this post. Be helpful, not salesy.

Post Title: {title}
Post Content: {content}
Your Product Context: {product_context}

Generate exactly 3 versions:
1. CASUAL: Short, friendly, conversational (2-3 sentences)
2. HELPFUL: Detailed, problem-solving, includes specific advice (4-5 sentences)
3. EMPATHETIC: Understanding, shares similar experience, supportive (3-4 sentences)

Format your response as:
CASUAL: [your casual reply]
HELPFUL: [your helpful reply]
EMPATHETIC: [your empathetic reply]"""

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        
        text = response.choices[0].message.content
        return self._parse_drafts(text)
    
    async def vibe_check(
        self,
        subreddit: str,
        content: str,
    ) -> dict:
        """Check if self-promotion is risky."""
        prompt = f"""Analyze this subreddit context for self-promotion risk.

Subreddit: r/{subreddit}
Post Content: {content}

Consider:
- Does this subreddit typically welcome product recommendations?
- Is the post asking for solutions?
- Are there signs of anti-spam sentiment?

Respond in format:
RISK: [low/medium/high]
REASON: [brief explanation]"""

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
        )
        
        text = response.choices[0].message.content
        lines = text.strip().split("\n")
        risk = "medium"
        reason = ""
        
        for line in lines:
            if line.startswith("RISK:"):
                risk = line.replace("RISK:", "").strip().lower()
            elif line.startswith("REASON:"):
                reason = line.replace("REASON:", "").strip()
        
        return {"risk": risk, "reason": reason}
    
    def _parse_drafts(self, text: str) -> DraftReply:
        """Parse AI response into DraftReply."""
        casual = ""
        helpful = ""
        empathetic = ""
        
        lines = text.split("\n")
        current = None
        
        for line in lines:
            if line.startswith("CASUAL:"):
                current = "casual"
                casual = line.replace("CASUAL:", "").strip()
            elif line.startswith("HELPFUL:"):
                current = "helpful"
                helpful = line.replace("HELPFUL:", "").strip()
            elif line.startswith("EMPATHETIC:"):
                current = "empathetic"
                empathetic = line.replace("EMPATHETIC:", "").strip()
            elif current and line.strip():
                if current == "casual":
                    casual += " " + line.strip()
                elif current == "helpful":
                    helpful += " " + line.strip()
                elif current == "empathetic":
                    empathetic += " " + line.strip()
        
        return DraftReply(casual=casual, helpful=helpful, empathetic=empathetic)


def get_ai_provider() -> AIProvider:
    """Factory function to get configured AI provider.
    
    Priority:
    1. Ollama (default) - FREE, runs locally
    2. Groq - Free tier with API key
    """
    provider = settings.ai_provider.lower()
    
    if provider == "groq" and settings.groq_api_key:
        return GroqProvider()
    
    # Default to Ollama (free, local)
    return OllamaProvider()
