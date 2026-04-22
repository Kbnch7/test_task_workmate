import csv
import os

import pytest

from src.data.csv import read_csv


@pytest.fixture
def video_stats_file(tmp_path):
    file_path = tmp_path / "stats.csv"

    headers = ["title", "ctr", "retention_rate", "views", "likes", "avg_watch_time"]
    data = ["Video 1", "5.5", "40.0", "1000", "150", "120"]

    with open(file_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerow(data)

    yield file_path

    if os.path.exists(file_path):
        os.remove(file_path)

def test_read_csv_headers(video_stats_file):
    reader_gen = read_csv(video_stats_file)
    headers = next(reader_gen)

    expected_headers = [
        "title", "ctr", "retention_rate", "views", "likes", "avg_watch_time"
    ]
    assert headers == expected_headers

def test_read_csv_content(video_stats_file):
    reader_gen = read_csv(video_stats_file)
    next(reader_gen)

    row = next(reader_gen)
    assert row[0] == "Video 1"
    assert row[3] == "1000"
