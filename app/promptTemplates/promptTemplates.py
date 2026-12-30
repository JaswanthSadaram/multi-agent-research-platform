from langchain_core.prompts import PromptTemplate

researchTemplates = {
    "researchTopic": PromptTemplate.from_template("Conduct a thourugh research about for the user's query: <userQuery>{topic_to_be_researched}</userQuery>")
}

analyzeTemplates = {
    "analyzeTheTopic": PromptTemplate.from_template("Here is the Researched Content <researchedContent> {researched_content} </researchedContent>.")
}
