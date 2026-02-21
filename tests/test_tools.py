"""Tests for agent tools."""

import json
from pathlib import Path

import pandas as pd
import pytest

from agent.tools.file_analyzer import FileAnalyzer


class TestFileAnalyzer:
    def setup_method(self):
        self.analyzer = FileAnalyzer()

    def test_analyze_csv(self, tmp_path):
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("name,price,quantity\nWidget,9.99,100\nGadget,19.99,50\n")

        result = self.analyzer.analyze(str(csv_path))
        assert result.file_type == "csv"
        assert result.row_count == 2
        assert result.column_count == 3
        assert "name" in result.columns
        assert "price" in result.columns

    def test_analyze_json_array(self, tmp_path):
        json_path = tmp_path / "test.json"
        data = [
            {"name": "Widget", "price": 9.99},
            {"name": "Gadget", "price": 19.99},
        ]
        json_path.write_text(json.dumps(data))

        result = self.analyzer.analyze(str(json_path))
        assert result.file_type == "json"
        assert result.row_count == 2

    def test_analyze_json_object_with_list_value(self, tmp_path):
        json_path = tmp_path / "test.json"
        data = {
            "results": [
                {"name": "A", "value": 1},
                {"name": "B", "value": 2},
            ]
        }
        json_path.write_text(json.dumps(data))

        result = self.analyzer.analyze(str(json_path))
        assert result.row_count == 2

    def test_analyze_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            self.analyzer.analyze("/nonexistent/file.csv")

    def test_analyze_unsupported_format(self, tmp_path):
        txt_path = tmp_path / "test.txt"
        txt_path.write_text("hello")

        with pytest.raises(ValueError, match="Unsupported file type"):
            self.analyzer.analyze(str(txt_path))

    def test_query(self, tmp_path):
        csv_path = tmp_path / "test.csv"
        csv_path.write_text("name,price\nWidget,9.99\nGadget,19.99\nTool,5.00\n")

        result = self.analyzer.query(str(csv_path), "price > 10")
        assert len(result) == 1
        assert result.iloc[0]["name"] == "Gadget"

    def test_aggregate(self, tmp_path):
        csv_path = tmp_path / "test.csv"
        csv_path.write_text(
            "category,price\nA,10\nA,20\nB,30\nB,40\n"
        )

        result = self.analyzer.aggregate(str(csv_path), "category", "price", "sum")
        assert len(result) == 2
        a_row = result[result["category"] == "A"]
        assert a_row.iloc[0]["price"] == 30
