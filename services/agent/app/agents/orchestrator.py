"""Multi-agent orchestrator - coordinates all agents for NPI workflow"""
from typing import Optional
from app.agents.task_decomposer import TaskDecomposer
from app.agents.schedule_planner import SchedulePlanner
from app.agents.reviewer import ScheduleReviewer
from app.agents.risk_analyzer import DesignRiskAnalyzer
from app.agents.defect_matcher import DefectHistoryMatcher
from app.agents.root_cause_analyzer import RootCauseAnalyzer
from app.llm.provider import get_llm_provider


class AgentOrchestrator:
    """
    Central orchestrator for all AI agents.

    Coordinates:
    - Task decomposition (knowledge-based)
    - Schedule planning and backward scheduling
    - Design risk analysis
    - Defect matching and root cause analysis
    - Review and validation
    """

    MAX_RETRIES = 3

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.llm = get_llm_provider()
        self.decomposer = TaskDecomposer(self.llm)
        self.planner = SchedulePlanner(self.llm)
        self.reviewer = ScheduleReviewer(self.llm)
        self.risk_analyzer = DesignRiskAnalyzer(self.llm)
        self.defect_matcher = DefectHistoryMatcher(self.llm)
        self.root_cause_analyzer = RootCauseAnalyzer(self.llm)

    async def generate_schedule(
        self,
        project_type: str,
        product_line: str,
        product_model: str,
        deadline: str,
        constraints: Optional[dict] = None,
        kb_results: Optional[list] = None,
    ) -> dict:
        """
        Generate a complete NPI schedule.

        Flow:
        1. Decompose tasks based on knowledge base
        2. Plan dependencies and resource allocation
        3. Review and validate
        4. Return structured task list for the scheduler engine
        """
        for attempt in range(self.MAX_RETRIES):
            # Step 1: Task decomposition
            tasks = await self.decomposer.decompose(
                project_type=project_type,
                product_line=product_line,
                product_model=product_model,
                deadline=deadline,
                kb_results=kb_results,
            )

            # Step 2: Plan dependencies and resources
            planned = await self.planner.plan(
                tasks=tasks,
                project_type=project_type,
                product_line=product_line,
                constraints=constraints,
            )

            # Step 3: Review
            review = await self.reviewer.review(
                tasks=planned,
                deadline=deadline,
                project_type=project_type,
            )

            if review.get("approved", False):
                planned["review_notes"] = review.get("notes", "")
                return planned

            # Retry with review feedback
            tasks = review.get("suggested_tasks", tasks)

        return {
            "tasks": tasks,
            "review_notes": "Multiple review failures, please check manually",
            "needs_manual_review": True,
        }

    async def analyze_design_risk(
        self,
        design_description: str,
        product_line: str,
        product_model: str,
        risk_types: Optional[list[str]] = None,
        kb_results: Optional[list] = None,
    ) -> dict:
        """Analyze design risks across multiple dimensions"""
        return await self.risk_analyzer.analyze(
            design_description=design_description,
            product_line=product_line,
            product_model=product_model,
            risk_types=risk_types or ["structural", "thermal", "reliability", "emc"],
            kb_results=kb_results,
        )

    async def analyze_defect(
        self,
        defect_description: str,
        environment: str,
        product_line: str,
        product_model: str,
        kb_results: Optional[list] = None,
    ) -> dict:
        """
        Full defect analysis pipeline.

        Flow:
        1. Match similar historical defects
        2. Analyze potential root causes
        3. Generate solution suggestions
        4. Create verification plan
        """
        # Step 1: Match history
        matched = await self.defect_matcher.match(
            description=defect_description,
            product_line=product_line,
            kb_results=kb_results,
        )

        # Step 2: Root cause analysis
        root_causes = await self.root_cause_analyzer.analyze(
            defect_description=defect_description,
            environment=environment,
            matched_history=matched,
            product_model=product_model,
        )

        # Step 3: Generate solutions (same LLM call)
        solutions = await self.root_cause_analyzer.suggest_solutions(
            defect_description=defect_description,
            root_causes=root_causes,
            matched_history=matched,
        )

        return {
            "matched_history": matched,
            "root_causes": root_causes,
            "solutions": solutions,
        }
