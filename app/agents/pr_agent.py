from langchain.agents import AgentType, initialize_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from app.agents.tools import (
    analyze_code_quality,
    detect_bugs_and_errors,
    check_performance_issues,
    review_best_practices
)
from app.config import settings
import logging

logger = logging.getLogger(__name__)

def analyze_pull_request(pr_details: dict, pr_diff: str) -> dict:
    """Analyze a pull request using AI agent"""
    try:
        # Initialize LLM
        llm = ChatOpenAI(
            model_name=settings.LLM_MODEL,
            temperature=0.1,
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        # Define tools available to the agent
        tools = [
            analyze_code_quality,
            detect_bugs_and_errors,
            check_performance_issues,
            review_best_practices
        ]
        
        # Initialize agent
        agent = initialize_agent(
            tools=tools,
            llm=llm,
            agent=AgentType.OPENAI_FUNCTIONS,
            verbose=True
        )
        
        # Run analysis
        analysis_result = agent.run(
            f"Perform a comprehensive code review for this pull request: "
            f"PR Title: {pr_details['title']}\n"
            f"PR Description: {pr_details['description']}\n"
            f"Files changed:\n{pr_diff}"
        )
        
        return format_analysis_results(analysis_result, pr_details)
        
    except Exception as e:
        logger.error(f"AI analysis failed: {str(e)}")
        raise

def format_analysis_results(analysis_result: str, pr_details: dict) -> dict:
    """Format the AI analysis result into a structured response"""
    # This is a simplified version - in a real implementation, you would
    # parse the AI response into a structured format
    return {
        "files": [
            {
                "name": "main.py",  # This would be extracted from the PR
                "issues": [
                    {
                        "type": "style",
                        "line": 15,
                        "description": "Line too long",
                        "suggestion": "Break line into multiple lines"
                    },
                    {
                        "type": "bug",
                        "line": 23,
                        "description": "Potential null pointer",
                        "suggestion": "Add null check"
                    }
                ]
            }
        ],
        "summary": {
            "total_files": 1,
            "total_issues": 2,
            "critical_issues": 1
        }
    }