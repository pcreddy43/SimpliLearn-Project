"""
Feedback Handler Agent - Handles positive and negative feedback
"""

import random
from typing import Dict, Optional
from openai import OpenAI
from loguru import logger
import os
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_setup import DatabaseManager

load_dotenv()


class FeedbackHandlerAgent:
    """Agent responsible for handling customer feedback"""
    
    def __init__(
        self,
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.7,
        db_manager: Optional[DatabaseManager] = None
    ):
        """
        Initialize Feedback Handler Agent
        
        Args:
            model: OpenAI model to use
            temperature: Model temperature for generation
            db_manager: Database manager instance
        """
        self.model = model
        self.temperature = temperature
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.db = db_manager or DatabaseManager()
        self.name = "Feedback Handler Agent"
        logger.info(f"Initialized {self.name} with model {model}")
    
    def _generate_ticket_id(self) -> str:
        """Generate a unique 6-digit ticket number"""
        while True:
            ticket_id = str(random.randint(100000, 999999))
            # Check if ticket already exists
            if not self.db.get_ticket_status(ticket_id):
                return ticket_id
    
    def _create_positive_feedback_prompt(self, user_input: str, customer_name: Optional[str] = None) -> str:
        """Create prompt for positive feedback response"""
        name_part = f"[{customer_name}]" if customer_name else "valued customer"
        
        prompt = f"""You are a warm and professional banking customer support agent. A customer has provided positive feedback.

Customer Message: "{user_input}"

Generate a personalized, warm thank-you message that:
1. Acknowledges their kind words
2. Expresses genuine appreciation
3. Reinforces your commitment to service
4. Keeps it concise (2-3 sentences)
5. Uses the format: "Thank you for your kind words, {name_part}! We're delighted to assist you."

Generate the response:"""
        return prompt
    
    def _create_negative_feedback_prompt(self, user_input: str, ticket_id: str, customer_name: Optional[str] = None) -> str:
        """Create prompt for negative feedback response"""
        prompt = f"""You are an empathetic banking customer support agent. A customer has reported a problem or expressed dissatisfaction.

Customer Message: "{user_input}"
Generated Ticket Number: #{ticket_id}

Generate a sincere, empathetic response that:
1. Acknowledges their frustration/inconvenience
2. Apologizes appropriately
3. Mentions the ticket number #{ticket_id}
4. Assures them the team will follow up
5. Keeps it concise and professional (2-3 sentences)
6. Uses the format: "We apologize for the inconvenience. A new ticket #{ticket_id} has been generated, and our team will follow up shortly."

Generate the response:"""
        return prompt
    
    def handle_positive_feedback(self, user_input: str, customer_name: Optional[str] = None) -> Dict:
        """
        Handle positive feedback from customer
        
        Args:
            user_input: Customer message
            customer_name: Customer name (optional)
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            logger.info(f"Handling positive feedback from {customer_name or 'customer'}")
            
            prompt = self._create_positive_feedback_prompt(user_input, customer_name)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a warm and professional customer support agent."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=200
            )
            
            response_text = response.choices[0].message.content.strip()
            
            result = {
                "type": "Positive Feedback",
                "response": response_text,
                "customer_name": customer_name,
                "input": user_input,
                "agent": self.name
            }
            
            # Log to database
            self.db.log_agent_action(
                agent_name=self.name,
                action="Handle Positive Feedback",
                input_text=user_input,
                output_text=response_text,
                status="success"
            )
            
            logger.info(f"Generated positive feedback response")
            return result
            
        except Exception as e:
            logger.error(f"Error handling positive feedback: {e}")
            return {
                "type": "Positive Feedback",
                "response": f"Thank you for your kind words, {customer_name or 'valued customer'}! We're delighted to assist you.",
                "error": str(e)
            }
    
    def handle_negative_feedback(self, user_input: str, customer_name: Optional[str] = None) -> Dict:
        """
        Handle negative feedback from customer
        
        Args:
            user_input: Customer message
            customer_name: Customer name (optional)
            
        Returns:
            Dictionary with response, ticket info, and metadata
        """
        try:
            logger.info(f"Handling negative feedback from {customer_name or 'customer'}")
            
            # Generate unique ticket ID
            ticket_id = self._generate_ticket_id()
            
            # Create ticket in database
            ticket_created = self.db.create_ticket(
                ticket_id=ticket_id,
                issue_description=user_input,
                customer_name=customer_name,
                sentiment="Negative",
                status="Unresolved"
            )
            
            if not ticket_created:
                logger.error(f"Failed to create ticket {ticket_id}")
                ticket_id = self._generate_ticket_id()
                self.db.create_ticket(
                    ticket_id=ticket_id,
                    issue_description=user_input,
                    customer_name=customer_name,
                    sentiment="Negative",
                    status="Unresolved"
                )
            
            # Generate empathetic response
            prompt = self._create_negative_feedback_prompt(user_input, ticket_id, customer_name)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an empathetic customer support agent."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=200
            )
            
            response_text = response.choices[0].message.content.strip()
            
            result = {
                "type": "Negative Feedback",
                "response": response_text,
                "ticket_id": ticket_id,
                "customer_name": customer_name,
                "input": user_input,
                "agent": self.name
            }
            
            # Log to database
            self.db.log_agent_action(
                agent_name=self.name,
                action="Handle Negative Feedback",
                input_text=user_input,
                output_text=response_text,
                ticket_id=ticket_id,
                status="success"
            )
            
            logger.info(f"Generated negative feedback response with ticket {ticket_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error handling negative feedback: {e}")
            fallback_ticket = self._generate_ticket_id()
            return {
                "type": "Negative Feedback",
                "response": f"We apologize for the inconvenience. A new ticket #{fallback_ticket} has been generated, and our team will follow up shortly.",
                "ticket_id": fallback_ticket,
                "error": str(e)
            }


if __name__ == "__main__":
    # Test the feedback handler
    agent = FeedbackHandlerAgent()
    
    # Test positive feedback
    positive_result = agent.handle_positive_feedback(
        "Thanks for resolving my credit card issue.",
        customer_name="John Doe"
    )
    print("\n=== Positive Feedback Test ===")
    print(f"Response: {positive_result['response']}")
    
    # Test negative feedback
    negative_result = agent.handle_negative_feedback(
        "My debit card replacement still hasn't arrived.",
        customer_name="Jane Smith"
    )
    print("\n=== Negative Feedback Test ===")
    print(f"Response: {negative_result['response']}")
    print(f"Ticket ID: {negative_result['ticket_id']}")
