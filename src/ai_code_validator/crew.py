from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai import LLM


@CrewBase
class AiCodeValidatorCrew:
    agents_config = "config/agents.yaml"
    tasks_config  = "config/tasks.yaml"

    #def gemini(self) -> LLM:        
        #return LLM(model="gemini/gemini-2.0-flash-lite", temperature=0.2)
        # return LLM(model="gemini/gemini-2.0-flash", temperature=0.2)

    def groq(self) -> LLM:
        return LLM(model="groq/llama-3.3-70b-versatile", temperature=0.2)

    @agent
    def revisor_codigo(self) -> Agent:
        return Agent(
            config=self.agents_config["revisor_codigo"],
            #llm=self.gemini()
            llm=self.groq(),
            verbose=True,
        )

    @agent
    def validador_sugestoes(self) -> Agent:
        return Agent(
            config=self.agents_config["validador_sugestoes"],
            #llm=self.gemini()
            llm=self.groq(),
            verbose=True,
        )

    @agent
    def melhorador_codigo(self) -> Agent:
        return Agent(
            config=self.agents_config["melhorador_codigo"],
            #llm=self.gemini()
            llm=self.groq(),
            verbose=True,
        )

    @agent
    def notificador_pr(self) -> Agent:
        return Agent(
            config=self.agents_config["notificador_pr"],
            #llm=self.gemini()
            llm=self.groq(),
            verbose=True,
        )

    @task
    def tarefa_revisao(self) -> Task:
        return Task(config=self.tasks_config["tarefa_revisao"])

    @task
    def tarefa_validacao(self) -> Task:
        return Task(config=self.tasks_config["tarefa_validacao"])

    @task
    def tarefa_melhoria(self) -> Task:
        return Task(config=self.tasks_config["tarefa_melhoria"])

    @task
    def tarefa_notificacao(self) -> Task:
        return Task(config=self.tasks_config["tarefa_notificacao"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )