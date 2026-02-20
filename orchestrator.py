"""
Multi-Agent Orchestrator - Coordinates all agents and manages workflow
"""

from typing import Dict, Optional
from loguru import logger
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.classifier_agent import ClassifierAgent
from agents.feedback_handler_agent import FeedbackHandlerAgent
from agents.query_handler_agent import QueryHandlerAgent
from database.db_setup import DatabaseManager


class MultiAgentOrchestrator:
    """Orchestrates the multi-agent system for banking customer support"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """
        Initialize the multi-agent orchestrator
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager or DatabaseManager()
        
        # Initialize all agents
        self.classifier = ClassifierAgent()
        self.feedback_handler = FeedbackHandlerAgent(db_manager=self.db)
        self.query_handler = QueryHandlerAgent(db_manager=self.db)
        
        logger.info("Multi-Agent Orchestrator initialized successfully")
    
    def process_message(self, user_input: str, customer_name: Optional[str] = None) -> Dict:
        """
        Process user message through the multi-agent system
        
        Args:
            user_input: User message to process
            customer_name: Customer name (optional)
            
        Returns:
            Dictionary with complete processing results including agent path and response
        """
        try:
            logger.info(f"Processing message from {customer_name or 'customer'}: {user_input[:50]}...")
            
            # Step 1: Classify the message
            classification_result = self.classifier.classify(user_input)
            category = classification_result['category']
            
            logger.info(f"Message classified as: {category}")
            
            # Step 2: Route to appropriate handler based on classification
            if category == "Positive Feedback":
                agent_result = self.feedback_handler.handle_positive_feedback(
                    user_input,
                    customer_name
                )
                agent_path = "Classifier → Positive Feedback Handler"
                
            elif category == "Negative Feedback":
                agent_result = self.feedback_handler.handle_negative_feedback(
                    user_input,
                    customer_name
                )
                agent_path = "Classifier → Negative Feedback Handler"
                
            elif category == "Query":
                agent_result = self.query_handler.handle_query(user_input)
                agent_path = "Classifier → Query Handler"
                
            else:
                # Fallback - treat as query
                logger.warning(f"Unknown category: {category}, defaulting to Query Handler")
                agent_result = self.query_handler.handle_query(user_input)
                agent_path = "Classifier → Query Handler (Default)"
            
            # Step 3: Compile complete result
            complete_result = {
                "user_input": user_input,
                "customer_name": customer_name,
                "classification": classification_result,
                "category": category,
                "agent_path": agent_path,
                "agent_result": agent_result,
                "response": agent_result.get('response', ''),
                "ticket_id": agent_result.get('ticket_id'),
                "ticket_info": agent_result.get('ticket_info'),
                "success": True
            }
            
            logger.info(f"Successfully processed message via: {agent_path}")
            return complete_result
            
        except Exception as e:
            logger.error(f"Error in orchestrator: {e}")
            return {
                "user_input": user_input,
                "customer_name": customer_name,
                "error": str(e),
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "success": False
            }
    
    def process_batch(self, messages: list) -> list:
        """
        Process multiple messages
        
        Args:
            messages: List of dictionaries with 'message' and optional 'customer_name'
            
        Returns:
            List of processing results
        """
        results = []
        for msg_data in messages:
            message = msg_data.get('message', '')
            customer_name = msg_data.get('customer_name')
            
            result = self.process_message(message, customer_name)
            results.append(result)
        
        return results
    
    def get_statistics(self) -> Dict:
        """
        Get system statistics
        
        Returns:
            Dictionary with system metrics
        """
        try:
            # Get all tickets
            tickets = self.db.get_all_tickets()
            
            # Get recent logs
            logs = self.db.get_agent_logs(limit=100)
            
            # Calculate statistics
            total_tickets = len(tickets)
            resolved_tickets = sum(1 for t in tickets if t['status'] == 'Resolved')
            unresolved_tickets = sum(1 for t in tickets if t['status'] == 'Unresolved')
            in_progress_tickets = sum(1 for t in tickets if t['status'] == 'In Progress')
            
            # Classification stats
            total_classifications = len([l for l in logs if l['agent_name'] == 'Classifier Agent'])
            positive_feedback_count = sum(1 for t in tickets if t.get('sentiment') == 'Positive')
            negative_feedback_count = sum(1 for t in tickets if t.get('sentiment') == 'Negative')
            
            stats = {
                "total_tickets": total_tickets,
                "resolved_tickets": resolved_tickets,
                "unresolved_tickets": unresolved_tickets,
                "in_progress_tickets": in_progress_tickets,
                "resolution_rate": round((resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0, 2),
                "total_classifications": total_classifications,
                "positive_feedback_count": positive_feedback_count,
                "negative_feedback_count": negative_feedback_count,
                "total_agent_actions": len(logs)
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}


def run_demo():
    """Run demonstration of the multi-agent system"""
    print("\n" + "="*80)
    print("BANKING CUSTOMER SUPPORT AI - MULTI-AGENT SYSTEM DEMO")
    print("="*80 + "\n")
    
    # Initialize orchestrator
    orchestrator = MultiAgentOrchestrator()
    
    # Seed sample data
    orchestrator.db.seed_sample_data()
    
    # Test cases from the problem statement
    test_cases = [
        {
            "message": "Thanks for sorting out my net banking login issue.",
            "customer_name": "Alice Johnson",
            "expected": "Positive Feedback"
        },
        {
            "message": "My debit card replacement still hasn't arrived.",
            "customer_name": "Bob Williams",
            "expected": "Negative Feedback"
        },
        {
            "message": "Could you check the status of ticket 650932?",
            "customer_name": "Carol Davis",
            "expected": "Query"
        },
        {
            "message": "Great service! My problem was solved quickly.",
            "customer_name": "David Miller",
            "expected": "Positive Feedback"
        },
        {
            "message": "What's the update on my ticket #123456?",
            "customer_name": "Eve Wilson",
            "expected": "Query"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"EXAMPLE {i}")
        print(f"{'='*80}")
        print(f"\nUser Input: \"{test['message']}\"")
        print(f"Customer: {test['customer_name']}")
        
        result = orchestrator.process_message(test['message'], test['customer_name'])
        
        print(f"\nAgent Path: {result['agent_path']}")
        print(f"Classification: {result['category']}")
        print(f"\nResponse: \"{result['response']}\"")
        
        if result.get('ticket_id'):
            print(f"Ticket ID: #{result['ticket_id']}")
        
        if result.get('ticket_info'):
            print(f"Ticket Status: {result['ticket_info']['status']}")
    
    # Display statistics
    print(f"\n{'='*80}")
    print("SYSTEM STATISTICS")
    print(f"{'='*80}")
    stats = orchestrator.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n" + "="*80)
    print("DEMO COMPLETED SUCCESSFULLY")
    print("="*80 + "\n")


if __name__ == "__main__":
    run_demo()
