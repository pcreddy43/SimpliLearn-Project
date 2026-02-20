"""
Classifier Agent - Categorizes user input into Feedback (Positive/Negative) or Query
"""

from typing import Dict, Literal
from openai import OpenAI
from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()


class ClassifierAgent:
    """Agent responsible for classifying user input"""
    
    CATEGORIES = Literal["Positive Feedback", "Negative Feedback", "Query"]
    
    def __init__(self, model: str = "gpt-4-turbo-preview", temperature: float = 0.3):
        """
        Initialize Classifier Agent
        
        Args:
            model: OpenAI model to use
            temperature: Model temperature for generation
        """
        self.model = model
        self.temperature = temperature
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.name = "Classifier Agent"
        logger.info(f"Initialized {self.name} with model {model}")
    
    def _create_classification_prompt(self, user_input: str) -> str:
        """Create prompt for classification task"""
        prompt = f"""You are a banking customer support classification system. Your task is to classify customer messages into ONE of these categories:

1. **Positive Feedback**: Customer is expressing satisfaction, gratitude, or positive sentiment about resolved issues or good service.
   Examples: 
   - "Thanks for resolving my credit card issue."
   - "Great service! My problem was solved quickly."
   - "I appreciate the help with my account."

2. **Negative Feedback**: Customer is expressing dissatisfaction, complaints, or reporting unresolved issues.
   Examples:
   - "My debit card replacement still hasn't arrived."
   - "I'm frustrated with the slow response time."
   - "The mobile app keeps crashing."

3. **Query**: Customer is asking about ticket status or requesting information.
   Examples:
   - "Could you check the status of ticket 650932?"
   - "What's the update on my ticket #123456?"
   - "Has my issue been resolved yet?"

Customer Message: "{user_input}"

Classify the above message into EXACTLY ONE category. Respond with ONLY the category name, nothing else.
Your response must be one of: "Positive Feedback", "Negative Feedback", or "Query"
"""
        return prompt
    
    def classify(self, user_input: str) -> Dict[str, str]:
        """
        Classify user input into one of the three categories
        
        Args:
            user_input: User message to classify
            
        Returns:
            Dictionary with 'category' and 'reasoning' keys
        """
        try:
            logger.info(f"Classifying input: {user_input[:50]}...")
            
            prompt = self._create_classification_prompt(user_input)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a precise classification system for banking customer support."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=50
            )
            
            classification = response.choices[0].message.content.strip()
            
            # Validate classification
            valid_categories = ["Positive Feedback", "Negative Feedback", "Query"]
            if classification not in valid_categories:
                # Try to extract valid category from response
                for category in valid_categories:
                    if category.lower() in classification.lower():
                        classification = category
                        break
                else:
                    logger.warning(f"Invalid classification: {classification}, defaulting to Query")
                    classification = "Query"
            
            result = {
                "category": classification,
                "confidence": "high",
                "input": user_input
            }
            
            logger.info(f"Classification result: {classification}")
            return result
            
        except Exception as e:
            logger.error(f"Error in classification: {e}")
            return {
                "category": "Query",
                "confidence": "low",
                "input": user_input,
                "error": str(e)
            }
    
    def classify_batch(self, inputs: list) -> list:
        """
        Classify multiple inputs
        
        Args:
            inputs: List of user messages
            
        Returns:
            List of classification results
        """
        results = []
        for user_input in inputs:
            result = self.classify(user_input)
            results.append(result)
        
        return results


if __name__ == "__main__":
    # Test the classifier
    agent = ClassifierAgent()
    
    test_cases = [
        "Thanks for resolving my credit card issue.",
        "My debit card replacement still hasn't arrived.",
        "Could you check the status of ticket 650932?",
        "Great service! My problem was solved quickly.",
        "I'm frustrated with the slow response time.",
        "What's the update on my ticket #123456?"
    ]
    
    for test_input in test_cases:
        result = agent.classify(test_input)
        print(f"\nInput: {test_input}")
        print(f"Category: {result['category']}")
