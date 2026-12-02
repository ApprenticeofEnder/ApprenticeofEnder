#!/usr/bin/env python3
import json
import math
import subprocess
import sys
import traceback
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import IntEnum
from typing import Any, TypedDict, override

number_names = ["", "K", "M", "B", "T"]


def human_readable_number(num: float | int) -> str:
    num = float(num)

    last_number_name_index = len(number_names) - 1

    num_sections = 0
    if num != 0:
        num_sections = math.floor(math.log10(abs(num)) / 3)

    name_index = max(0, min(last_number_name_index, num_sections))

    rendered_num = num / 10 ** (3 * name_index)

    return f"{rendered_num:,.2f}{number_names[name_index]}"


class AnsiColor(IntEnum):
    BLACK = 0
    RED = 1
    GREEN = 2
    YELLOW = 3
    BLUE = 4
    MAGENTA = 5
    CYAN = 6
    WHITE = 7


class Ansi:
    SEQUENCE_START = "\x1b["
    FOREGROUND_STANDARD = "3"
    BACKGROUND_STANDARD = "4"
    FOREGROUND_BRIGHT = "9"
    BACKGROUND_BRIGHT = "10"

    @classmethod
    def get_color(
        cls,
        color: AnsiColor,
        is_background: bool = False,
        is_bright: bool = False,
    ):
        selector = 3
        if is_background:
            selector += 1

        if is_bright:
            selector += 6
        return f"{cls.SEQUENCE_START}{selector}{color}m"

    @classmethod
    def render(
        cls,
        text: str,
        foreground_color: AnsiColor | None = None,
        background_color: AnsiColor | None = None,
        foreground_bright: bool = False,
        background_bright: bool = False,
    ):
        if foreground_color is None and background_color is None:
            return text

        prefix = ""
        reset_code = f"{cls.SEQUENCE_START}0m"

        if foreground_color is not None:
            prefix += cls.get_color(
                foreground_color, is_bright=foreground_bright
            )
        if background_color is not None:
            prefix += cls.get_color(
                background_color,
                is_background=True,
                is_bright=background_bright,
            )

        return f"{prefix}{text}{reset_code}"


@dataclass
class StatuslineInput:
    model: "ModelData"
    cost: "CostData"
    context_window: "ContextWindowData"
    workspace: "WorkspaceData"

    def render(self) -> str:
        rendered_fieldsets = []
        for fieldset in [
            self.model,
            self.cost,
            self.context_window,
            self.workspace,
        ]:
            rendered_fieldsets.append(fieldset.render())

        return "\n".join(rendered_fieldsets)


@dataclass
class FieldSet:
    def render(self, **fields) -> str:
        max_length_line = 0
        lines: list[str] = []
        for key, value in fields.items():
            line = f"{key.upper() + ':':10}{value}"

            if len(line) > max_length_line:
                max_length_line = len(line)

            lines.append(line)

        lines.append("-" * max_length_line)

        return "\n".join(lines)


@dataclass
class ModelData(FieldSet):
    id: str
    display_name: str

    @property
    def model_colour(self) -> AnsiColor:
        if "Opus" in self.display_name:
            return AnsiColor.YELLOW

        if "Fable" in self.display_name:
            return AnsiColor.RED

        if "Haiku" in self.display_name:
            return AnsiColor.GREEN

        return AnsiColor.WHITE

    def render(self) -> str:
        return super().render(
            model=Ansi.render(
                self.display_name, foreground_color=self.model_colour
            )
        )


@dataclass
class CostData(FieldSet):
    total_cost_usd: float
    total_duration_ms: int
    total_api_duration_ms: int
    total_lines_added: int
    total_lines_removed: int

    @property
    def human_duration(self):
        timestamp = datetime.fromtimestamp(
            self.total_duration_ms / 1000.0, tz=UTC
        )
        return timestamp.strftime("%H:%M:%S")

    def render(self) -> str:
        return super().render(
            cost=Ansi.render(
                f"${self.total_cost_usd:.2f} USD",
                foreground_color=AnsiColor.GREEN,
            ),
            duration=self.human_duration,
        )


@dataclass
class ContextWindowData(FieldSet):
    total_input_tokens: int
    total_output_tokens: int
    context_window_size: int
    used_percentage: int | None = None
    remaining_percentage: int | None = None
    current_usage: "CurrentUsage | None" = None

    @property
    def rendered_context_size(self) -> str:
        return human_readable_number(self.context_window_size)

    @property
    def color(self) -> AnsiColor:
        if self.used_percentage is None:
            return AnsiColor.WHITE

        if self.used_percentage > 70:
            return AnsiColor.RED

        if self.used_percentage > 50:
            return AnsiColor.YELLOW

        return AnsiColor.GREEN

    @override
    def render(self) -> str:
        color = self.color

        percentage = 0

        if self.used_percentage is not None:
            percentage = self.used_percentage

        rendered_context = Ansi.render(
            f"{percentage}/100% [{self.rendered_context_size}]",
            foreground_color=color,
        )
        return super().render(context=rendered_context)


@dataclass
class RepoData:
    host: str
    owner: str
    name: str

    def render(self) -> str:
        return f"{self.host}/{self.owner}/{self.name}"


@dataclass
class DiffStats:
    staged: int
    modified: int

    def render(self):
        diff_data = []
        if self.staged > 0:
            diff_data.append(
                Ansi.render(f"+{self.staged}", foreground_color=AnsiColor.GREEN)
            )
        if self.modified > 0:
            diff_data.append(
                Ansi.render(
                    f"~{self.modified}", foreground_color=AnsiColor.YELLOW
                )
            )
        return str.join(" ", diff_data)


@dataclass
class WorkspaceData(FieldSet):
    current_dir: str
    project_dir: str
    added_dirs: list[str]
    repo: RepoData | None = None
    git_worktree: str | None = None

    def get_diff_stat(self) -> DiffStats:
        staged_output = subprocess.check_output(
            ["git", "diff", "--cached", "--numstat"], text=True
        ).strip()
        modified_output = subprocess.check_output(
            ["git", "diff", "--numstat"], text=True
        ).strip()
        # INFO: This doesn't cover deleted files
        staged = len(staged_output.split("\n")) if staged_output else 0
        modified = len(modified_output.split("\n")) if modified_output else 0

        return DiffStats(staged=staged, modified=modified)

    def render(self) -> str:
        fields = {
            "cwd": Ansi.render(self.current_dir),
        }
        try:
            subprocess.check_output(
                ["git", "rev-parse", "--git-dir"], stderr=subprocess.DEVNULL
            )
        except subprocess.CalledProcessError:
            return super().render(**fields)

        if self.repo is not None:
            if isinstance(self.repo, dict):
                self.repo = RepoData(**self.repo)

            fields.update({"repo": Ansi.render(self.repo.render())})

        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], text=True
        ).strip()

        diff_stats = self.get_diff_stat()

        rendered_diff_stats = diff_stats.render()

        if len(rendered_diff_stats):
            fields.update({"diff": rendered_diff_stats})

        fields.update({"branch": Ansi.render(branch)})

        return super().render(**fields)


class CurrentUsage(TypedDict):
    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int
    cache_read_input_tokens: int


def load_statusline_input(input_data: dict[Any, Any]) -> StatuslineInput:
    model_data = ModelData(**input_data.get("model", {}))
    cost_data = CostData(**input_data.get("cost", {}))
    context_window_data = ContextWindowData(
        **input_data.get("context_window", {})
    )
    workspace_data = WorkspaceData(
        **input_data.get("workspace", {}),
    )

    return StatuslineInput(
        model=model_data,
        cost=cost_data,
        context_window=context_window_data,
        workspace=workspace_data,
    )


def main():
    try:
        input_data = json.load(sys.stdin)
        statusline_input = load_statusline_input(input_data)
        print(statusline_input.render())
    except Exception as e:
        print("Error loading status:")
        print(e)
        print(traceback.format_exc())


if __name__ == "__main__":
    main()
