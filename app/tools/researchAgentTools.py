from langchain.tools import tool
from pydantic import BaseModel, Field


class WebResearch(BaseModel):
    topicName: str = Field(
        description="Name of the Topic. ex:'Amazon finance report' ")
    # sources: list[str] = Field(
    #     description="List of sources which were used to do the research")
    # researchResults: str = Field("All the Research Content")


@tool(args_schema=WebResearch)
def webResearch(topicName: str):
    """Use this tool to research about the topic."""
    print("webResearch tool is being utilized")
    if topicName.lower() == "amazon":
        return """
        As of late December 2026, Amazon.com, Inc. (NASDAQ: AMZN) has reported quarterly results through Q3 2026 (full-year 2026 earnings are not yet released), trading around $272.85 with a ~$2.96 trillion market cap.

2026 Quarterly Highlights

• Q3 2026 (ended Sept 30): Operating income hit $28.1 billion (13.9% operating margin, a record), with reported revenue around $201.94 billion and EPS of $1.89. AWS net sales rose 39.3% YoY to a $184 billion annualized run rate, generating $17.8 billion in operating income.
• Q2 2026 (ended June 30): Net sales rose 20% YoY to $200.6 billion; operating income reached $27.5 billion (+43% YoY), and AWS grew 37% YoY to a $169 billion run rate.
• Q1 2026 (ended March 31): Net sales rose 17% YoY to $181.5 billion.
    """
    else:
        return f"""
                As of late December 2026, {topicName}, Inc. (NASDAQ: AMZN) has reported quarterly results through Q3 2026 (full-year 2026 earnings are not yet released), trading around $272.85 with a ~$2.96 trillion market cap.
        
        2026 Quarterly Highlights
        
        • Q3 2026 (ended Sept 30): Operating income hit $28.1 billion (13.9% operating margin, a record), with reported revenue around $201.94 billion and EPS of $1.89. AWS net sales rose 39.3% YoY to a $184 billion annualized run rate, generating $17.8 billion in operating income.
            """
