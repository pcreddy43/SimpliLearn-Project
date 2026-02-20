# Banking Customer Support AI Agent using Multi-Agent Architecture

## 🏦 Project Overview

A sophisticated multi-agent AI system designed for banking customer support that intelligently routes customer messages, handles feedback, and manages support tickets. The system uses GPT-4 for natural language understanding and generation, implementing three specialized agents working in coordination.

## 🎯 Key Features

- **Intelligent Classification**: Automatically categorizes customer messages into Positive Feedback, Negative Feedback, or Query
- **Multi-Agent Architecture**: Three specialized agents (Classifier, Feedback Handler, Query Handler) working in orchestrated coordination
- **Automated Ticket Management**: Generates unique ticket IDs and maintains a support database
- **Empathetic Responses**: Context-aware, personalized responses based on sentiment analysis
- **Real-time Status Updates**: Instant ticket status queries and updates
- **Comprehensive Logging**: Detailed tracking of all agent actions and system operations
- **Interactive UI**: Modern Streamlit dashboard for system interaction and monitoring
- **Performance Evaluation**: Built-in metrics for classification accuracy, routing success, and response quality

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Input                               │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              Classifier Agent (GPT-4)                       │
│  Categorizes: Positive Feedback | Negative Feedback | Query│
└───────────────────────┬─────────────────────────────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
┌───────────────┐ ┌──────────────┐ ┌──────────────┐
│   Positive    │ │   Negative   │ │    Query     │
│   Feedback    │ │   Feedback   │ │   Handler    │
│   Handler     │ │   Handler    │ │   Agent      │
│               │ │              │ │              │
│ • Thank you   │ │ • Generate   │ │ • Extract    │
│   message     │ │   ticket ID  │ │   ticket #   │
│ • Personalized│ │ • Create DB  │ │ • Query DB   │
│   response    │ │   entry      │ │ • Return     │
│               │ │ • Empathetic │ │   status     │
│               │ │   response   │ │              │
└───────────────┘ └──────────────┘ └──────────────┘
        │               │               │
        └───────────────┼───────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              SQLite Database                                │
│  • support_tickets table                                    │
│  • agent_logs table                                         │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
banking-ai-support/
├── agents/
│   ├── __init__.py
│   ├── classifier_agent.py          # Classification agent
│   ├── feedback_handler_agent.py    # Feedback handling agent
│   └── query_handler_agent.py       # Query handling agent
├── database/
│   ├── __init__.py
│   └── db_setup.py                  # Database management
├── evaluation/
│   ├── __init__.py
│   └── evaluator.py                 # Performance evaluation
├── evaluation_reports/              # Generated evaluation reports
├── data/
│   └── support_tickets.db           # SQLite database
├── logs/                            # Application logs
├── orchestrator.py                  # Multi-agent orchestrator
├── app.py                           # Streamlit UI
├── requirements.txt                 # Python dependencies
├── config.yaml                      # Configuration file
├── .env.example                     # Environment variables template
└── README.md                        # This file
```

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- pip (Python package manager)

### Installation

1. **Clone or download the project:**
   ```bash
   cd banking-ai-support
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

5. **Initialize the database:**
   ```bash
   python database/db_setup.py
   ```

## 💻 Usage

### Running the Streamlit UI

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the Multi-Agent System Programmatically

```python
from orchestrator import MultiAgentOrchestrator

# Initialize orchestrator
orchestrator = MultiAgentOrchestrator()

# Process a message
result = orchestrator.process_message(
    "Thanks for resolving my credit card issue.",
    customer_name="John Doe"
)

print(f"Classification: {result['category']}")
print(f"Response: {result['response']}")
```

### Running System Demo

```bash
python orchestrator.py
```

### Running Evaluation

```bash
python evaluation/evaluator.py
```

## 📊 Features Breakdown

### 1. Classifier Agent

**Purpose**: Categorizes incoming messages into three categories

**Categories**:
- **Positive Feedback**: Expressions of satisfaction or gratitude
- **Negative Feedback**: Complaints or issues
- **Query**: Status inquiries

**Example**:
```python
Input: "Thanks for resolving my credit card issue."
Output: "Positive Feedback"
```

### 2. Feedback Handler Agent

**Purpose**: Handles both positive and negative feedback

**Positive Feedback**:
- Generates warm, personalized thank-you messages
- Acknowledges customer satisfaction

**Negative Feedback**:
- Generates unique 6-digit ticket ID
- Creates database entry
- Returns empathetic response with ticket number

**Example**:
```python
Input: "My debit card replacement still hasn't arrived."
Output: {
    "response": "We apologize for the inconvenience. A new ticket #784521 
                 has been generated, and our team will follow up shortly.",
    "ticket_id": "784521"
}
```

### 3. Query Handler Agent

**Purpose**: Processes ticket status queries

**Features**:
- Extracts ticket numbers from natural language
- Queries database for ticket information
- Returns current status

**Example**:
```python
Input: "Could you check the status of ticket 650932?"
Output: {
    "response": "Your ticket #650932 is currently marked as: Resolved.",
    "ticket_info": {...}
}
```

## 🎨 Streamlit UI Pages

### 1. Home
- System overview and statistics
- Quick start guide
- Agent workflow diagram

### 2. Chat Interface
- Interactive message processing
- Real-time classification and response
- Chat history

### 3. Analytics
- Ticket status distribution
- Sentiment analysis
- Agent activity metrics
- Recent tickets table

### 4. Ticket Lookup
- Search tickets by ID
- View ticket details
- Update ticket status

### 5. Logs
- System activity logs
- Agent actions
- Input/output traces

### 6. Evaluation
- Run comprehensive evaluation
- Classification accuracy
- Routing success rate
- Response quality metrics
- Empathy scores

## 📈 Evaluation Metrics

The system includes comprehensive evaluation capabilities:

1. **Classification Accuracy**: Measures how accurately the classifier categorizes messages
2. **Routing Success Rate**: Evaluates agent coordination effectiveness
3. **Response Quality**: Assesses generated response quality
4. **Empathy Level**: Measures empathy in negative feedback responses

## 🔧 Configuration

Edit `config.yaml` to customize:

- Agent models and parameters
- Database settings
- Ticket ID length
- Logging configuration
- Evaluation metrics

## 📝 Use Case Examples

### Example 1: Positive Feedback

```
User Input: "Thanks for sorting out my net banking login issue."
Customer: Alice Johnson

Agent Path: Classifier → Positive Feedback Handler
Classification: Positive Feedback

Response: "Thank you for your kind words, Alice Johnson! We're 
           delighted to assist you and glad we could resolve your 
           net banking login issue."
```

### Example 2: Negative Feedback

```
User Input: "My debit card replacement still hasn't arrived."
Customer: Bob Williams

Agent Path: Classifier → Negative Feedback Handler
Classification: Negative Feedback

Response: "We apologize for the inconvenience, Bob Williams. A new 
           ticket #784521 has been generated, and our support team 
           will prioritize your debit card replacement issue."
Ticket ID: #784521
Status: Unresolved
```

### Example 3: Query

```
User Input: "Could you check the status of ticket 650932?"
Customer: Carol Davis

Agent Path: Classifier → Query Handler
Classification: Query

Response: "Your ticket #650932 is currently marked as: Resolved."
Ticket Status: Resolved
```

## 🗄️ Database Schema

### support_tickets table
```sql
- ticket_id (TEXT, PRIMARY KEY)
- customer_name (TEXT)
- issue_description (TEXT)
- status (TEXT)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
- sentiment (TEXT)
- notes (TEXT)
```

### agent_logs table
```sql
- log_id (INTEGER, PRIMARY KEY)
- timestamp (TIMESTAMP)
- agent_name (TEXT)
- action (TEXT)
- input_text (TEXT)
- output_text (TEXT)
- ticket_id (TEXT)
- status (TEXT)
```

## 🧪 Testing

Run individual agent tests:

```bash
# Test Classifier
python agents/classifier_agent.py

# Test Feedback Handler
python agents/feedback_handler_agent.py

# Test Query Handler
python agents/query_handler_agent.py
```

## 📊 Sample Data

The system includes sample tickets for testing:
- Ticket #650932 (Resolved)
- Ticket #123456 (In Progress)
- Ticket #789012 (Resolved)

## 🔒 Security Considerations

- API keys stored in environment variables
- Database access controlled
- Input validation implemented
- Logging sanitization for sensitive data

## 🚧 Future Enhancements

- [ ] Add more agent types (escalation, scheduling)
- [ ] Implement sentiment analysis enhancement
- [ ] Add multi-language support
- [ ] Integrate with real banking systems
- [ ] Add voice/audio input support
- [ ] Implement advanced analytics and reporting
- [ ] Add customer authentication
- [ ] Deploy to cloud platform

## 📄 License

This project is developed as part of the Applied Generative AI Specialisation Capstone Project.

## 👥 Author

Developed as a demonstration of multi-agent AI architecture for banking customer support.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Streamlit for the UI framework
- LangChain for agent orchestration patterns

## 📞 Support

For issues or questions, please refer to the evaluation reports and logs for debugging information.

---

**Built with ❤️ using GPT-4, Python, and Streamlit**
