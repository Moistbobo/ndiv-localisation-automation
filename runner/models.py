"""Result records shared by the runner, report and publisher."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Fallback:
    i: int
    msgid: str
    error: str


@dataclass
class Reworded:
    """A pending string that closely matches one the new POT removed."""
    i: int
    msgid: str
    old_msgid: str
    old_translation: str
    hotfixed: bool = False      # the old string had an applied fix request


@dataclass
class FixApplied:
    id: str
    msgid: str
    i: int
    old: str
    new: str
    source: str = "explicit"    # explicit | model
    origin: str = "file"        # file | inline


@dataclass
class FixUnresolved:
    id: str
    msgid: str
    error: str
    origin: str = "file"        # file | inline


@dataclass
class ChunkOutcome:
    name: str
    entries: int = 0
    ok: bool = False
    error: str | None = None
    repaired: int = 0
    requests: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    tokens_cached: int = 0
    tokens_reasoning: int = 0
    fallbacks: list[Fallback] = field(default_factory=list)


@dataclass
class ValidationReport:
    player_done: int = 0
    player_total: int = 0
    non_player: int = 0
    errors: int = 0
    warnings: int = 0
    error_lines: list[str] = field(default_factory=list)


@dataclass
class ConsistencyReport:
    rows: int = 0
    findings: dict[str, int] = field(default_factory=dict)
    samples: list[str] = field(default_factory=list)


@dataclass
class LanguageRun:
    lang: str
    language_name: str
    pot_version: str = ""
    status: str = "pending"          # updated | partial | failed | up_to_date
    provider: str = ""
    model: str = ""
    dry_run: bool = False
    limit: int | None = None

    translation_version: str = ""
    previous_version: str = ""
    kept: int = 0
    resumed: int = 0
    game_synced: int = 0
    pending_before: int = 0
    pending_after: int = 0
    player_total: int = 0
    non_player: int = 0

    chunks_planned: int = 0
    chunks_run: int = 0
    chunks: list[ChunkOutcome] = field(default_factory=list)

    requests: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    tokens_cached: int = 0
    tokens_reasoning: int = 0
    repaired: int = 0
    validation_repaired: int = 0
    reworded: list[Reworded] = field(default_factory=list)
    fallbacks: list[Fallback] = field(default_factory=list)
    fixes_applied: list[FixApplied] = field(default_factory=list)
    fixes_unresolved: list[FixUnresolved] = field(default_factory=list)

    validation: ValidationReport | None = None
    consistency: ConsistencyReport | None = None

    dist_file: str | None = None
    branch: str | None = None
    commit: str | None = None
    pr_url: str | None = None
    draft: bool = False
    error: str | None = None

    @property
    def translated(self) -> int:
        return max(0, self.pending_before - self.pending_after)

    @property
    def failed_chunks(self) -> list[ChunkOutcome]:
        return [c for c in self.chunks if not c.ok]

    def to_dict(self) -> dict:
        return asdict(self)
