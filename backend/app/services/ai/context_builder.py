"""Builds repository context for the AI assistant.

Selects the most relevant slices of the analysis (summary, file list,
key symbols, docstrings) and keeps the context within a size budget.
"""

from pathlib import Path

from app.services.analysis_service import AnalysisService
from app.services.search_service import SearchService

MAX_CONTEXT_CHARS = 12_000


class ContextBuilder:

    @classmethod
    def build(cls, repo_name: str, question: str) -> str:

        analysis = AnalysisService.get_analysis(repo_name)
        summary = AnalysisService.get_summary(repo_name)
        relative = lambda p: SearchService._relative(p, repo_name)  # noqa: E731

        sections: list[str] = []

        # 1. Repository overview
        sections.append(
            "REPOSITORY OVERVIEW\n"
            f"Name: {repo_name}\n"
            f"Language: {summary['language']}\n"
            f"Files: {summary['files']}, "
            f"Functions: {summary['functions']}, "
            f"Classes: {summary['classes']}, "
            f"Lines of code: {summary['lines_of_code']}"
        )

        # 2. File map with module docstrings
        file_lines = []
        for file_info in analysis["files"][:80]:
            line = f"- {relative(file_info['path'])} ({file_info['loc']} loc)"
            if file_info.get("docstring"):
                doc = file_info["docstring"].split("\n")[0][:100]
                line += f" — {doc}"
            file_lines.append(line)
        sections.append("FILES\n" + "\n".join(file_lines))

        # 3. Classes with bases and docstrings
        class_lines = []
        for cls_entity in analysis["classes"][:60]:
            line = f"- {cls_entity.name}"
            if cls_entity.bases:
                line += f"({', '.join(cls_entity.bases)})"
            line += f" in {relative(cls_entity.file_path)}"
            if cls_entity.docstring:
                line += f" — {cls_entity.docstring.split(chr(10))[0][:80]}"
            class_lines.append(line)
        if class_lines:
            sections.append("CLASSES\n" + "\n".join(class_lines))

        # 4. Symbols relevant to the question (simple keyword match)
        keywords = [
            word.strip(".,?!\"'`").lower()
            for word in question.split()
            if len(word) > 3
        ]

        relevant = []
        for fn in analysis["functions"]:
            name_lower = fn.name.lower()
            if any(keyword in name_lower for keyword in keywords):
                line = (
                    f"- {'async ' if fn.is_async else ''}def {fn.name}"
                    f"({', '.join(fn.parameters)})"
                    f" in {relative(fn.file_path)}:{fn.start_line}"
                )
                if fn.docstring:
                    line += f" — {fn.docstring.split(chr(10))[0][:100]}"
                relevant.append(line)
            if len(relevant) >= 30:
                break

        if relevant:
            sections.append("RELEVANT FUNCTIONS\n" + "\n".join(relevant))

        context = "\n\n".join(sections)

        return context[:MAX_CONTEXT_CHARS]
