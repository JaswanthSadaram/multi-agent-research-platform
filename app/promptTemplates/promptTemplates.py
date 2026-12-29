from langchain_core.prompts import PromptTemplate

researchTemplates = {
    "researchTopic": PromptTemplate.from_template("Conduct a thourugh research about the topic:{topic_to_be_researched}")
}
