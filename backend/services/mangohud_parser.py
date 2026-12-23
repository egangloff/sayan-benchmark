import csv
import math

from dataclasses import dataclass
from pathlib import Path


class MangoHudParseError(ValueError):
    """Raised when a MangoHud CSV file is invalid."""


@dataclass(frozen=True)
class MangoHudSample:
    elapsed: float
    fps: float
    frametime: float


@dataclass(frozen=True)
class MangoHudRecording:
    source: Path
    metadata: dict[str, str]
    samples: list[MangoHudSample]
    summary: dict[str, float]

    @property
    def duration(self) -> float:
        return self.samples[-1].elapsed if self.samples else 0.0

    @property
    def sample_count(self) -> int:
        return len(self.samples)

    @property
    def average_sampled_fps(self) -> float:
        if not self.samples:
            return 0.0

        return sum(s.fps for s in self.samples) / len(self.samples)


class MangoHudParser:
    REQUIRED_COLUMNS = {"fps", "frametime", "elapsed"}

    @staticmethod
    def _number(value: str) -> float:
        result = float(value)

        if not math.isfinite(result) or result < 0:
            raise ValueError(f"Invalid numeric value: {value}")

        return result

    def parse(self, path: str | Path) -> MangoHudRecording:
        path = Path(path).expanduser()

        if path.name.endswith("_summary.csv"):
            raise MangoHudParseError(
                "Expected a recording CSV, not a summary CSV"
            )

        try:
            with path.open(
                encoding="utf-8-sig", newline=""
            ) as file:
                reader = csv.reader(file)

                metadata_keys = next(reader)
                metadata_values = next(reader)

                if len(metadata_keys) != len(metadata_values):
                    raise MangoHudParseError("Invalid metadata")

                metadata = dict(
                    zip(metadata_keys, metadata_values)
                )

                sample_reader = csv.DictReader(file)

                if not self.REQUIRED_COLUMNS.issubset(
                    sample_reader.fieldnames or []
                ):
                    raise MangoHudParseError(
                        "Missing required sample columns"
                    )

                samples = []

                for row in sample_reader:
                    sample = MangoHudSample(
                        elapsed=self._number(
                            row["elapsed"]
                        ) / 1_000_000_000,
                        fps=self._number(row["fps"]),
                        frametime=self._number(row["frametime"]),
                    )

                    if samples and sample.elapsed < samples[-1].elapsed:
                        raise MangoHudParseError(
                            "Non-monotonic sample timestamps"
                        )

                    samples.append(sample)

                if not samples:
                    raise MangoHudParseError("No samples found")

            summary = self.parse_summary(
                path.with_name(f"{path.stem}_summary.csv")
            )

            return MangoHudRecording(
                source=path,
                metadata=metadata,
                samples=samples,
                summary=summary,
            )

        except MangoHudParseError:
            raise
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            StopIteration,
            csv.Error,
        ) as exc:
            raise MangoHudParseError(
                f"Unable to parse {path}: {exc}"
            ) from exc

    def parse_summary(self, path: Path) -> dict[str, float]:
        if not path.exists():
            return {}

        with path.open(
            encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)
            row = next(reader, None)

            if row is None:
                return {}

            return {
                key: self._number(value)
                for key, value in row.items()
                if key is not None and value not in (None, "")
            }
