"""Tests for the report generator."""

from agent.report import ReportGenerator


class TestReportGenerator:
    def test_generate_basic_report(self, tmp_path):
        gen = ReportGenerator(output_dir=tmp_path)
        report = gen.generate(
            title="Test Report",
            content="## Key Findings\n\nThis is a test.",
            save=False,
        )

        assert "# Test Report" in report
        assert "## Key Findings" in report
        assert "Generated:" in report

    def test_generate_with_sources(self, tmp_path):
        gen = ReportGenerator(output_dir=tmp_path)
        report = gen.generate(
            title="Source Report",
            content="Analysis here.",
            sources=["https://example.com", "https://test.com"],
            save=False,
        )

        assert "## Sources" in report
        assert "https://example.com" in report
        assert "https://test.com" in report

    def test_save_report(self, tmp_path):
        gen = ReportGenerator(output_dir=tmp_path)
        gen.generate(
            title="Saved Report",
            content="Content.",
            save=True,
        )

        md_files = list(tmp_path.glob("*.md"))
        assert len(md_files) == 1
        assert "Saved_Report" in md_files[0].name
