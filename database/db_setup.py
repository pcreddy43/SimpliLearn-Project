"""
Database setup and management for Banking Customer Support AI System
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Tuple
from loguru import logger


class DatabaseManager:
    """Manages all database operations for the support ticket system"""
    
    def __init__(self, db_path: str = "data/support_tickets.db"):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._initialize_database()
        
    def _ensure_db_directory(self):
        """Create database directory if it doesn't exist"""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
            logger.info(f"Created database directory: {db_dir}")
    
    def _initialize_database(self):
        """Initialize database and create tables if they don't exist"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Create support_tickets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_name TEXT,
                issue_description TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                updated_at TIMESTAMP NOT NULL,
                sentiment TEXT,
                notes TEXT
            )
        """)
        
        # Create logs table for agent actions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP NOT NULL,
                agent_name TEXT NOT NULL,
                action TEXT NOT NULL,
                input_text TEXT,
                output_text TEXT,
                ticket_id TEXT,
                status TEXT,
                FOREIGN KEY (ticket_id) REFERENCES support_tickets(ticket_id)
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def create_ticket(
        self,
        ticket_id: str,
        issue_description: str,
        customer_name: Optional[str] = None,
        sentiment: str = "Negative",
        status: str = "Unresolved"
    ) -> bool:
        """
        Create a new support ticket
        
        Args:
            ticket_id: Unique ticket identifier
            issue_description: Description of the issue
            customer_name: Name of the customer (optional)
            sentiment: Sentiment of the feedback (default: Negative)
            status: Initial status (default: Unresolved)
            
        Returns:
            True if ticket created successfully, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT INTO support_tickets 
                (ticket_id, customer_name, issue_description, status, created_at, updated_at, sentiment)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (ticket_id, customer_name, issue_description, status, now, now, sentiment))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Created ticket {ticket_id} for {customer_name or 'Unknown'}")
            return True
            
        except sqlite3.IntegrityError as e:
            logger.error(f"Ticket {ticket_id} already exists: {e}")
            return False
        except Exception as e:
            logger.error(f"Error creating ticket: {e}")
            return False
    
    def get_ticket_status(self, ticket_id: str) -> Optional[Dict]:
        """
        Get ticket information by ID
        
        Args:
            ticket_id: Ticket ID to query
            
        Returns:
            Dictionary with ticket information or None if not found
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT ticket_id, customer_name, issue_description, status, 
                       created_at, updated_at, sentiment, notes
                FROM support_tickets
                WHERE ticket_id = ?
            """, (ticket_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    "ticket_id": result[0],
                    "customer_name": result[1],
                    "issue_description": result[2],
                    "status": result[3],
                    "created_at": result[4],
                    "updated_at": result[5],
                    "sentiment": result[6],
                    "notes": result[7]
                }
            
            logger.warning(f"Ticket {ticket_id} not found")
            return None
            
        except Exception as e:
            logger.error(f"Error querying ticket {ticket_id}: {e}")
            return None
    
    def update_ticket_status(self, ticket_id: str, new_status: str, notes: Optional[str] = None) -> bool:
        """
        Update ticket status
        
        Args:
            ticket_id: Ticket ID to update
            new_status: New status value
            notes: Optional notes to add
            
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            
            if notes:
                cursor.execute("""
                    UPDATE support_tickets 
                    SET status = ?, updated_at = ?, notes = ?
                    WHERE ticket_id = ?
                """, (new_status, now, notes, ticket_id))
            else:
                cursor.execute("""
                    UPDATE support_tickets 
                    SET status = ?, updated_at = ?
                    WHERE ticket_id = ?
                """, (new_status, now, ticket_id))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Updated ticket {ticket_id} status to {new_status}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating ticket {ticket_id}: {e}")
            return False
    
    def get_all_tickets(self) -> List[Dict]:
        """Get all tickets from database"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT ticket_id, customer_name, issue_description, status, 
                       created_at, updated_at, sentiment
                FROM support_tickets
                ORDER BY created_at DESC
            """)
            
            results = cursor.fetchall()
            conn.close()
            
            tickets = []
            for row in results:
                tickets.append({
                    "ticket_id": row[0],
                    "customer_name": row[1],
                    "issue_description": row[2],
                    "status": row[3],
                    "created_at": row[4],
                    "updated_at": row[5],
                    "sentiment": row[6]
                })
            
            return tickets
            
        except Exception as e:
            logger.error(f"Error fetching all tickets: {e}")
            return []
    
    def log_agent_action(
        self,
        agent_name: str,
        action: str,
        input_text: Optional[str] = None,
        output_text: Optional[str] = None,
        ticket_id: Optional[str] = None,
        status: str = "success"
    ):
        """
        Log agent action to database
        
        Args:
            agent_name: Name of the agent
            action: Action performed
            input_text: Input to the agent
            output_text: Output from the agent
            ticket_id: Related ticket ID (if any)
            status: Status of the action
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            now = datetime.now().isoformat()
            
            cursor.execute("""
                INSERT INTO agent_logs 
                (timestamp, agent_name, action, input_text, output_text, ticket_id, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (now, agent_name, action, input_text, output_text, ticket_id, status))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error logging agent action: {e}")
    
    def get_agent_logs(self, limit: int = 100) -> List[Dict]:
        """Get recent agent logs"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT log_id, timestamp, agent_name, action, input_text, 
                       output_text, ticket_id, status
                FROM agent_logs
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            logs = []
            for row in results:
                logs.append({
                    "log_id": row[0],
                    "timestamp": row[1],
                    "agent_name": row[2],
                    "action": row[3],
                    "input_text": row[4],
                    "output_text": row[5],
                    "ticket_id": row[6],
                    "status": row[7]
                })
            
            return logs
            
        except Exception as e:
            logger.error(f"Error fetching agent logs: {e}")
            return []
    
    def seed_sample_data(self):
        """Seed database with sample tickets for testing"""
        sample_tickets = [
            {
                "ticket_id": "650932",
                "customer_name": "John Doe",
                "issue_description": "Net banking login issue",
                "status": "Resolved",
                "sentiment": "Negative"
            },
            {
                "ticket_id": "123456",
                "customer_name": "Jane Smith",
                "issue_description": "Credit card transaction dispute",
                "status": "In Progress",
                "sentiment": "Negative"
            },
            {
                "ticket_id": "789012",
                "customer_name": "Bob Johnson",
                "issue_description": "Account statement request",
                "status": "Resolved",
                "sentiment": "Neutral"
            }
        ]
        
        for ticket in sample_tickets:
            self.create_ticket(**ticket)
        
        logger.info("Seeded sample data successfully")


if __name__ == "__main__":
    # Test database setup
    db = DatabaseManager()
    db.seed_sample_data()
    print("Database setup complete!")
