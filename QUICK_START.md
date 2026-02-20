# Quick Start Guide

## Banking Customer Support AI System

### Prerequisites
- Python 3.8+
- OpenAI API key
- Terminal/Command Prompt

### Installation (5 minutes)

1. **Navigate to project directory:**
   ```bash
   cd banking-ai-support
   ```

2. **Run setup script:**
   
   **Mac/Linux:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
   
   **Windows:**
   ```batch
   setup.bat
   ```

3. **Add your OpenAI API key:**
   - Open `.env` file
   - Replace `your_openai_api_key_here` with your actual API key
   - Save the file

### Running the Application

#### Option 1: Streamlit UI (Recommended)
```bash
streamlit run app.py
```
- Opens browser at http://localhost:8501
- Interactive dashboard with all features

#### Option 2: Demo Mode
```bash
python orchestrator.py
```
- Runs test cases from command line
- Shows agent routing and responses

#### Option 3: Evaluation
```bash
python evaluation/evaluator.py
```
- Runs comprehensive evaluation
- Generates performance report

### First Steps in the UI

1. **Home Page**: View system overview
2. **Chat Interface**: Test message processing
   - Try: "Thanks for your help!"
   - Try: "My card hasn't arrived"
   - Try: "Status of ticket 650932?"
3. **Analytics**: View system metrics
4. **Ticket Lookup**: Search existing tickets
5. **Evaluation**: Run performance tests

### Sample Test Messages

**Positive Feedback:**
- "Thanks for resolving my credit card issue."
- "Great service! My problem was solved quickly."

**Negative Feedback:**
- "My debit card replacement still hasn't arrived."
- "I'm frustrated with the slow response time."

**Queries:**
- "Could you check the status of ticket 650932?"
- "What's the update on my ticket #123456?"

### Troubleshooting

**Issue**: ModuleNotFoundError
**Solution**: Run `pip install -r requirements.txt`

**Issue**: OpenAI API Error
**Solution**: Check your API key in `.env`

**Issue**: Database not found
**Solution**: Run `python database/db_setup.py`

### Features to Explore

✅ Real-time message classification
✅ Automated ticket generation
✅ Interactive analytics dashboard
✅ System performance evaluation
✅ Comprehensive logging

### Getting Help

- Check `README.md` for detailed documentation
- Review `PROJECT_REPORT.md` for technical details
- Examine logs in `logs/` directory
- View evaluation reports in `evaluation_reports/`

### Next Steps

1. Test with your own messages
2. Explore the analytics dashboard
3. Run the evaluation to see performance metrics
4. Check the logs to understand agent behavior
5. Review the code to understand the architecture

---

**Enjoy exploring the Banking AI Support System! 🏦**
