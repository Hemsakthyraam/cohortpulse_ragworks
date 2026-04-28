"""
Unified LLM Provider - NVIDIA Only
"""
import os
from typing import Optional, Dict, Any

class LLMProvider:
    """
    LLM provider using NVIDIA NIM API.
    
    Configuration via environment variables:
    - NVIDIA_API_KEY_1: Primary NVIDIA API Key
    - NVIDIA_API_KEY_2: Fallback NVIDIA API Key
    - NVIDIA_MODEL: Model to use (default: meta/llama-3.1-8b-instruct)
    """
    
    def __init__(self, provider: Optional[str] = None):
        # Hardcode to nvidia as requested
        self.provider = "nvidia"
        self.client = None
        self.model = None
        self._setup_nvidia()
    
    def _setup_nvidia(self):
        """Setup NVIDIA (uses openai sdk with fallback support)"""
        try:
            from openai import OpenAI
            self.nvidia_key_1 = os.getenv("NVIDIA_API_KEY_1")
            self.nvidia_key_2 = os.getenv("NVIDIA_API_KEY_2")
            
            if not self.nvidia_key_1 and not self.nvidia_key_2:
                print("NVIDIA_API_KEY_1 or NVIDIA_API_KEY_2 not found in environment")
                return
                
            primary_key = self.nvidia_key_1 or self.nvidia_key_2
            self.client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=primary_key
            )
            self.model = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct")
            print(f"[LLM] Using NVIDIA with model: {self.model}")
        except ImportError:
            print("[LLM] OpenAI SDK not installed. Install: pip install openai")
            raise

    def generate(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """
        Generate response from LLM.
        """
        if not self.client:
            print("[LLM] Cannot generate, NVIDIA client not initialized.")
            return None
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1024
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[LLM] NVIDIA primary key failed: {e}")
            # Try fallback if we have a second key and it's different
            if self.nvidia_key_2 and self.nvidia_key_1 and self.nvidia_key_1 != self.nvidia_key_2:
                print(f"[LLM] Falling back to NVIDIA_API_KEY_2...")
                try:
                    from openai import OpenAI
                    fallback_client = OpenAI(
                        base_url="https://integrate.api.nvidia.com/v1",
                        api_key=self.nvidia_key_2
                    )
                    response = fallback_client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.7,
                        max_tokens=1024
                    )
                    # Swap clients so future calls use the working key
                    self.client = fallback_client
                    return response.choices[0].message.content
                except Exception as fallback_e:
                    print(f"[LLM] NVIDIA fallback key also failed: {fallback_e}")
                    return None
            else:
                return None
    
    def is_available(self) -> bool:
        """Check if LLM provider is available"""
        return self.client is not None
    
    def get_info(self) -> Dict[str, Any]:
        """Get provider information"""
        return {
            "provider": self.provider,
            "model": self.model,
            "available": self.is_available()
        }

# Singleton instance
_llm_provider = None

def get_llm_provider() -> LLMProvider:
    """Get or create LLM provider singleton"""
    global _llm_provider
    if _llm_provider is None:
        _llm_provider = LLMProvider()
    return _llm_provider
