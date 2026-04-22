import pytest
import csv
import os
from src.service.base_report_generator import ReportGenerator  # Замените на ваш путь к файлу

@pytest.fixture
def temp_csv_file(tmp_path):
    file_path = tmp_path / "data.csv"
    headers = ["title", "ctr", "retention_rate", "views", "likes", "avg_watch_time"]
    data = [
        ["video1", "5.0", "40.0", "100", "10", "60"],
        ["video2", "10.0", "50.0", "500", "50", "120"],
        ["video3", "2.0", "30.0", "50", "5", "30"],
    ]
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
    return str(file_path)


class TestReportGeneratorSuccess:

    def test_generate_report_basic_filter(self, temp_csv_file):
        filters = [['views', '>', 60]]
        result_cols = ['title', 'views']

        generator = ReportGenerator([temp_csv_file], filters, result_cols)
        report = generator.generate_report()

        assert len(report) == 2
        assert report[0][0] == "video2"
        assert report[1][0] == "video1"

    def test_multiple_filters(self, temp_csv_file):
        filters = [
            ['views', '>', 60],
            ['ctr', '>=', 10.0]
        ]
        generator = ReportGenerator([temp_csv_file], filters, ['title'])
        report = generator.generate_report()

        assert len(report) == 1
        assert report[0][0] == "video2"

    def test_sorting(self, temp_csv_file):
        generator = ReportGenerator(
            file_paths=[temp_csv_file],
            filters=[],
            result_columns=['title', 'views'],
            sort_fields=['views']
        )
        report = generator.generate_report()

        assert report[0][1] == "500"
        assert report[2][1] == "50"


class TestReportGeneratorValidation:

    def test_invalid_file_extension(self, tmp_path):
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("not a csv")
        with pytest.raises(FileNotFoundError, match="File must be csv"):
            ReportGenerator([str(txt_file)], [], ['title'])

    def test_non_existent_file(self):
        with pytest.raises(FileNotFoundError, match="File not found"):
            ReportGenerator(["ghost_file.csv"], [], ['title'])

    def test_invalid_column_name(self, temp_csv_file):
        with pytest.raises(ValueError, match="not found in header"):
            ReportGenerator([temp_csv_file], [], ['invalid_col'])

    def test_invalid_filter_operator(self, temp_csv_file):
        filters = [['views', 'INVALID', 100]]
        with pytest.raises(ValueError, match="Operator .* is not supported"):
            ReportGenerator([temp_csv_file], filters, ['title'])

    def test_invalid_filter_value_type(self, temp_csv_file):
        filters = [['views', '>', "100"]]
        with pytest.raises(ValueError, match="must be int or float"):
            ReportGenerator([temp_csv_file], filters, ['title'])

    def test_empty_result_columns(self, temp_csv_file):
        with pytest.raises(ValueError, match="Result columns cannot be empty"):
            ReportGenerator([temp_csv_file], [], [])
