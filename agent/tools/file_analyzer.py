"""Local file analysis tool for CSV, Excel, and JSON files."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass
class FileAnalysisResult:
    """Result of analyzing a local file."""

    file_path: str
    file_type: str
    row_count: int
    column_count: int
    columns: list[str]
    summary: str
    sample_data: str
    statistics: str


class FileAnalyzer:
    """Analyzes local data files (CSV, Excel, JSON)."""

    SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".json", ".jsonl", ".tsv"}

    def analyze(self, file_path: str) -> FileAnalysisResult:
        """Analyze a local data file and return structured information.

        Args:
            file_path: Path to the file to analyze.

        Returns:
            FileAnalysisResult with file metadata and statistics.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the file type is not supported.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = path.suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: {ext}. "
                f"Supported: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"
            )

        df = self._load_file(path, ext)
        return self._build_result(path, ext, df)

    def _load_file(self, path: Path, ext: str) -> pd.DataFrame:
        """Load a file into a pandas DataFrame."""
        loaders = {
            ".csv": lambda p: pd.read_csv(p),
            ".tsv": lambda p: pd.read_csv(p, sep="\t"),
            ".xlsx": lambda p: pd.read_excel(p),
            ".xls": lambda p: pd.read_excel(p),
            ".json": self._load_json,
            ".jsonl": lambda p: pd.read_json(p, lines=True),
        }
        return loaders[ext](path)

    def _load_json(self, path: Path) -> pd.DataFrame:
        """Load a JSON file, handling both array and object formats."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            return pd.DataFrame(data)
        if isinstance(data, dict):
            # Try to find a list value to use as data
            for value in data.values():
                if isinstance(value, list) and value:
                    return pd.DataFrame(value)
            return pd.DataFrame([data])
        raise ValueError("JSON file must contain an object or array")

    def _build_result(
        self, path: Path, ext: str, df: pd.DataFrame
    ) -> FileAnalysisResult:
        """Build an analysis result from a DataFrame."""
        # Generate summary statistics for numeric columns
        numeric_stats = ""
        if not df.select_dtypes(include="number").empty:
            numeric_stats = df.describe().to_string()

        # Column type information
        col_info_parts = []
        for col in df.columns:
            dtype = str(df[col].dtype)
            null_count = df[col].isna().sum()
            unique_count = df[col].nunique()
            col_info_parts.append(
                f"  - {col}: {dtype} (nulls: {null_count}, unique: {unique_count})"
            )
        summary = "\n".join(col_info_parts)

        # Sample data (first 5 rows)
        sample = df.head(5).to_string(index=False)

        return FileAnalysisResult(
            file_path=str(path),
            file_type=ext.lstrip("."),
            row_count=len(df),
            column_count=len(df.columns),
            columns=list(df.columns),
            summary=summary,
            sample_data=sample,
            statistics=numeric_stats,
        )

    def query(self, file_path: str, query_expr: str) -> pd.DataFrame:
        """Run a pandas query expression on a data file.

        Args:
            file_path: Path to the file.
            query_expr: Pandas query expression (e.g., "price > 100").

        Returns:
            Filtered DataFrame.
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        df = self._load_file(path, ext)
        return df.query(query_expr)

    def aggregate(
        self, file_path: str, group_by: str, agg_column: str, agg_func: str = "mean"
    ) -> pd.DataFrame:
        """Aggregate data by a column.

        Args:
            file_path: Path to the file.
            group_by: Column to group by.
            agg_column: Column to aggregate.
            agg_func: Aggregation function (mean, sum, count, min, max).

        Returns:
            Aggregated DataFrame.
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        df = self._load_file(path, ext)
        return df.groupby(group_by)[agg_column].agg(agg_func).reset_index()
