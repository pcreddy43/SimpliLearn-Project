"""
Query Handler Agent - Handles ticket status queries
"""

import re
from typing import Dict, Optional
from openai import OpenAI
from loguru import logger
import os
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_setup import DatabaseManager

load_dotenv()


class QueryHandlerAgent:
    """Agent responsible for handling ticket status queries"""
    
    def __init__(
        self,
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.5,
        db_manager: Optional[DatabaseManager] = None
    ):
        """
        Initialize Query Handler Agent
        
        Args:
            model: OpenAI model to use
            temperature: Model temperature for generation
            db_manager: Database manager instance
        """
        self.model = model
        self.temperature = temperature
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.db = db_manager or DatabaseManager()
        self.name = "Query Handler Agent"
        logger.info(f"Initialized {self.name} with model {model}")
    
    def _extract_ticket_number(self, user_input: str) -> Optional[str]:
        """
        Extract ticket number from user input
        
        Args:
            user_input: User message
            
        Returns:
            Ticket number as string or None if not found
        """
        # Look for patterns like "ticket 123456", "#123456", "ticket #123456"
        patterns = [
            r'ticket\s*#?\s*(\d{6})',
            r'#(\d{6})',
            r'\b(\d{6})\b'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input, re.IGNORECASE)
            if match:
                ticket_number = match.group(1)
                logger.info(f"Extracted ticket number: {ticket_number}")
                return ticket_number
        
        logger.warning(f"Could not extract ticket number from: {user_input}")
        return None
    
    def _create_response_prompt(
        self,
        user_input: str,
        ticket_id: str,
        ticket_info: Optional[Dict]
    ) -> str:
        """Create prompt for query response"""
        if ticket_info:
            status = ticket_info['status']
            prompt = f"""You are a professional banking customer support agent. A customer is inquiring about their ticket status.

Customer Message: "{user_input}"
Ticket Number: #{ticket_id}
Current Status: {status}

Generate a clear, professional response that:
1. Confirms the ticket number
2. States the current status clearly
3. Provides appropriate context based on status
4. Keeps it concise (1-2 sentences)
5. Uses the format: "Your ticket #{ticket_id} is currently marked as: {status}."

Generate the response:"""
        else:
            prompt = f"""You are a professional banking customer support agent. A customer is inquiring about a ticket that doesn't exist.

Customer Message: "{user_input}"
Ticket Number: #{ticket_id}

Generate a polite, helpful response that:
1. Informs them the ticket number was not found
2. Suggests they verify the ticket number
3. Offers to help create a new ticket if needed
4. Keeps it professional and empathetic (1-2 sentences)

Generate the response:"""
        
        return prompt
    
    def handle_query(self, user_input: str) -> Dict:
        """
        Handle ticket status query
        
        Args:
            user_input: User message containing ticket query
            
        Returns:
            Dictionary with response and ticket information
        """
        try:
            logger.info(f"Handling query: {user_input[:50]}...")
            
            # Extract ticket number
            ticket_id = self._extract_ticket_number(user_input)
            
            if not ticket_id:
                result = {
                    "type": "Query",
                    "response": "I couldn't find a ticket number in your message. Please provide a valid ticket number (6 digits) and I'll check its status for you.",
                    "ticket_id": None,
                    "ticket_info": None,
                    "input": user_input,
                    "agent": self.name
                }
                
                self.db.log_agent_action(
                    agent_name=self.name,
                    action="Handle Query - No Ticket Found",
                    input_text=user_input,
                    output_text=result['response'],
                    status="no_ticket_number"
                )
                
                return result
            
            # Query database for ticket
            ticket_info = self.db.get_ticket_status(ticket_id)
            
            # Generate response
            prompt = self._create_response_prompt(user_input, ticket_id, ticket_info)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a professional customer support agent."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=150
            )
            
            response_text = response.choices[0].message.content.strip()
            
            result = {
                "type": "Query",
                "response": response_text,
                "ticket_id": ticket_id,
                "ticket_info": ticket_info,
                "input": user_input,
                "agent": self.name
            }
            
            # Log to database
            status = "success" if ticket_info else "ticket_not_found"
            self.db.log_agent_action(
                agent_name=self.name,
                action="Handle Query",
                input_text=user_input,
                output_text=response_text,
                ticket_id=ticket_id,
                status=status
            )
            
            logger.info(f"Generated query response for ticket {ticket_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error handling query: {e}")
            return {
                "type": "Query",
                "response": "I apologize, but I'm having trouble accessing the ticket information right now. Please try again in a moment.",
                "error": str(e)
            }
    
    def get_ticket_details(self, ticket_id: str) -> Optional[Dict]:
        """
        Get detailed ticket information
        
        Args:
            ticket_id: Ticket ID to query
            
        Returns:
            Dictionary with ticket details or None
        """
        return self.db.get_ticket_status(ticket_id)


if __name__ == "__main__":
    # Test the query handler
    agent = QueryHandlerAgent()
    
    # Seed some test data first
    db = DatabaseManager()
    db.seed_sample_data()
    
    test_queries = [
        "Could you check the status of ticket 650932?",
        "What's the update on ticket #123456?",
        "Can you tell me about my ticket 999999?",  # Non-existent
        "I want to know about my support request"  # No ticket number
    ]
    
    for query in test_queries:
        result = agent.handle_query(query)
        print(f"\n=== Query Test ===")
        print(f"Input: {query}")
        print(f"Response: {result['response']}")
        if result.get('ticket_info'):
            print(f"Status: {result['ticket_info']['status']}")
