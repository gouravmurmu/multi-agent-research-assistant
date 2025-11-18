from typing import List, Optional


class ReportAgent:
    def run(self, content: str, rag_context: Optional[List[str]] = None) -> str:
        report = ["# Research Report\n\n"]
        report.append(content)
        if rag_context:
            report.append("\n\n# Retrieved Context\n")
            for c in rag_context:
                report.append(f"- {c}\n")
        return "".join(report)