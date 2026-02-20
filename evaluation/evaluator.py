"""
Evaluation Framework for Multi-Agent Banking Support System
"""

from typing import Dict, List, Optional
import json
from datetime import datetime
from loguru import logger
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestrator import MultiAgentOrchestrator
from database.db_setup import DatabaseManager


class AgentEvaluator:
    """Evaluates agent performance and quality metrics"""
    
    def __init__(self, orchestrator: Optional[MultiAgentOrchestrator] = None):
        """
        Initialize evaluator
        
        Args:
            orchestrator: Multi-agent orchestrator instance
        """
        self.orchestrator = orchestrator or MultiAgentOrchestrator()
        self.test_results = []
        logger.info("Agent Evaluator initialized")
    
    def evaluate_classification_accuracy(self, test_cases: List[Dict]) -> Dict:
        """
        Evaluate classification accuracy
        
        Args:
            test_cases: List of test cases with 'input' and 'expected_category'
            
        Returns:
            Dictionary with accuracy metrics
        """
        logger.info(f"Evaluating classification accuracy with {len(test_cases)} test cases")
        
        correct = 0
        results = []
        
        for test in test_cases:
            user_input = test['input']
            expected = test['expected_category']
            
            result = self.orchestrator.classifier.classify(user_input)
            predicted = result['category']
            
            is_correct = predicted == expected
            correct += int(is_correct)
            
            results.append({
                "input": user_input,
                "expected": expected,
                "predicted": predicted,
                "correct": is_correct
            })
        
        accuracy = (correct / len(test_cases)) * 100 if test_cases else 0
        
        evaluation = {
            "metric": "Classification Accuracy",
            "accuracy": round(accuracy, 2),
            "correct": correct,
            "total": len(test_cases),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Classification Accuracy: {accuracy:.2f}%")
        return evaluation
    
    def evaluate_routing_success(self, test_cases: List[Dict]) -> Dict:
        """
        Evaluate agent routing success rate
        
        Args:
            test_cases: List of test cases with expected routing
            
        Returns:
            Dictionary with routing metrics
        """
        logger.info(f"Evaluating routing success with {len(test_cases)} test cases")
        
        successful = 0
        results = []
        
        for test in test_cases:
            user_input = test['input']
            expected_path = test.get('expected_path', '')
            
            result = self.orchestrator.process_message(user_input)
            actual_path = result['agent_path']
            
            is_successful = expected_path in actual_path or result['success']
            successful += int(is_successful)
            
            results.append({
                "input": user_input,
                "expected_path": expected_path,
                "actual_path": actual_path,
                "successful": is_successful
            })
        
        success_rate = (successful / len(test_cases)) * 100 if test_cases else 0
        
        evaluation = {
            "metric": "Routing Success Rate",
            "success_rate": round(success_rate, 2),
            "successful": successful,
            "total": len(test_cases),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Routing Success Rate: {success_rate:.2f}%")
        return evaluation
    
    def evaluate_response_quality(self, test_cases: List[Dict]) -> Dict:
        """
        Evaluate response quality based on criteria
        
        Args:
            test_cases: List of test cases with quality criteria
            
        Returns:
            Dictionary with quality metrics
        """
        logger.info(f"Evaluating response quality with {len(test_cases)} test cases")
        
        quality_scores = []
        results = []
        
        for test in test_cases:
            user_input = test['input']
            criteria = test.get('quality_criteria', [])
            
            result = self.orchestrator.process_message(user_input)
            response = result['response']
            
            # Score based on criteria presence
            score = 0
            criteria_met = []
            
            for criterion in criteria:
                # Simple keyword-based evaluation (can be enhanced with LLM)
                criterion_lower = criterion.lower()
                response_lower = response.lower()
                
                if criterion_lower in response_lower:
                    score += 1
                    criteria_met.append(criterion)
            
            percentage_score = (score / len(criteria)) * 100 if criteria else 100
            quality_scores.append(percentage_score)
            
            results.append({
                "input": user_input,
                "response": response,
                "criteria_total": len(criteria),
                "criteria_met": len(criteria_met),
                "score": round(percentage_score, 2)
            })
        
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        evaluation = {
            "metric": "Response Quality",
            "average_quality_score": round(avg_quality, 2),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Average Response Quality: {avg_quality:.2f}%")
        return evaluation
    
    def evaluate_empathy_level(self, test_cases: List[Dict]) -> Dict:
        """
        Evaluate empathy in responses (for negative feedback)
        
        Args:
            test_cases: List of negative feedback test cases
            
        Returns:
            Dictionary with empathy metrics
        """
        logger.info(f"Evaluating empathy level with {len(test_cases)} test cases")
        
        empathy_keywords = [
            'apologize', 'sorry', 'inconvenience', 'understand', 
            'regret', 'unfortunate', 'concerned', 'appreciate'
        ]
        
        empathy_scores = []
        results = []
        
        for test in test_cases:
            user_input = test['input']
            
            result = self.orchestrator.process_message(user_input)
            response = result['response'].lower()
            
            # Count empathy keywords
            empathy_count = sum(1 for keyword in empathy_keywords if keyword in response)
            empathy_score = min((empathy_count / 3) * 100, 100)  # Max 3 keywords for full score
            
            empathy_scores.append(empathy_score)
            
            results.append({
                "input": user_input,
                "response": result['response'],
                "empathy_keywords_found": empathy_count,
                "empathy_score": round(empathy_score, 2)
            })
        
        avg_empathy = sum(empathy_scores) / len(empathy_scores) if empathy_scores else 0
        
        evaluation = {
            "metric": "Empathy Level",
            "average_empathy_score": round(avg_empathy, 2),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Average Empathy Score: {avg_empathy:.2f}%")
        return evaluation
    
    def run_comprehensive_evaluation(self) -> Dict:
        """
        Run comprehensive evaluation with all metrics
        
        Returns:
            Complete evaluation report
        """
        logger.info("Running comprehensive evaluation")
        
        # Classification test cases
        classification_tests = [
            {"input": "Thanks for resolving my credit card issue.", "expected_category": "Positive Feedback"},
            {"input": "Great service! My problem was solved quickly.", "expected_category": "Positive Feedback"},
            {"input": "I appreciate the help with my account.", "expected_category": "Positive Feedback"},
            {"input": "My debit card replacement still hasn't arrived.", "expected_category": "Negative Feedback"},
            {"input": "I'm frustrated with the slow response time.", "expected_category": "Negative Feedback"},
            {"input": "The mobile app keeps crashing.", "expected_category": "Negative Feedback"},
            {"input": "Could you check the status of ticket 650932?", "expected_category": "Query"},
            {"input": "What's the update on my ticket #123456?", "expected_category": "Query"},
            {"input": "Has my issue been resolved yet?", "expected_category": "Query"}
        ]
        
        # Routing test cases
        routing_tests = [
            {"input": "Thanks for helping!", "expected_path": "Positive Feedback Handler"},
            {"input": "This is unacceptable!", "expected_path": "Negative Feedback Handler"},
            {"input": "Status of ticket 123456?", "expected_path": "Query Handler"}
        ]
        
        # Quality test cases
        quality_tests = [
            {
                "input": "Thanks for your help!",
                "quality_criteria": ["thank", "appreciate", "glad", "delighted"]
            },
            {
                "input": "My card hasn't arrived",
                "quality_criteria": ["apologize", "ticket", "team", "follow up"]
            }
        ]
        
        # Empathy test cases
        empathy_tests = [
            {"input": "My account has been locked for days!"},
            {"input": "I've been waiting weeks for my card replacement."},
            {"input": "This is completely unacceptable service."}
        ]
        
        # Run evaluations
        classification_eval = self.evaluate_classification_accuracy(classification_tests)
        routing_eval = self.evaluate_routing_success(routing_tests)
        quality_eval = self.evaluate_response_quality(quality_tests)
        empathy_eval = self.evaluate_empathy_level(empathy_tests)
        
        # Compile comprehensive report
        report = {
            "evaluation_timestamp": datetime.now().isoformat(),
            "classification_accuracy": classification_eval,
            "routing_success": routing_eval,
            "response_quality": quality_eval,
            "empathy_level": empathy_eval,
            "summary": {
                "classification_accuracy": classification_eval['accuracy'],
                "routing_success_rate": routing_eval['success_rate'],
                "response_quality_score": quality_eval['average_quality_score'],
                "empathy_score": empathy_eval['average_empathy_score']
            }
        }
        
        # Save report
        self._save_report(report)
        
        logger.info("Comprehensive evaluation completed")
        return report
    
    def _save_report(self, report: Dict):
        """Save evaluation report to file"""
        try:
            os.makedirs('evaluation_reports', exist_ok=True)
            
            filename = f"evaluation_reports/eval_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"Evaluation report saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving report: {e}")
    
    def print_summary(self, report: Dict):
        """Print evaluation summary"""
        print("\n" + "="*80)
        print("EVALUATION SUMMARY")
        print("="*80)
        
        summary = report['summary']
        print(f"\nClassification Accuracy: {summary['classification_accuracy']:.2f}%")
        print(f"Routing Success Rate: {summary['routing_success_rate']:.2f}%")
        print(f"Response Quality Score: {summary['response_quality_score']:.2f}%")
        print(f"Empathy Score: {summary['empathy_score']:.2f}%")
        
        print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    # Run evaluation
    evaluator = AgentEvaluator()
    report = evaluator.run_comprehensive_evaluation()
    evaluator.print_summary(report)
