import os
from collections.abc import Callable

from src.data.csv import read_csv


class ReportGenerator:
    __columns = {
        'title': 0,
        'ctr': 1,
        'retention_rate': 2,
        'views': 3,
        'likes': 4,
        'avg_watch_time': 5
    }
    __allowed_numeric_filters_columns = [
        'ctr','retention_rate','views','likes','avg_watch_time'
    ]
    __filters_operators = {
        '>': lambda value, target:  value > target,
        '>=': lambda value, target: value >= target,
        '<': lambda value, target: value < target,
        '<=': lambda value, target: value <= target,
        '=': lambda value, target: value == target,  # для удобства использования,
        '==': lambda value, target: value == target, # чтобы не было разницы = или ==
    }

    def __init__(
        self,
        file_paths: list,
        filters: list[list[str, str, int]],
        result_columns: list[str],
        sort_fields: list[str] = ('title',)
    ) -> None:
        self.__validate_sort_fields(sort_fields)
        self.__validate_result_columns(result_columns)
        self.__validate_filters(filters)
        self.__validate_files(file_paths)

    def __validate_sort_fields(self, sort_fields: list[str]) -> None:
        for field in sort_fields:
            if field not in self.__columns:
                raise ValueError(f'Column {field} not found in header')
        self.__sort_fields = sort_fields

    def __validate_result_columns(self, result_columns: list[str]) -> None:
        if len(result_columns) == 0:
            raise ValueError('Result columns cannot be empty')
        for column in result_columns:
            if column not in self.__columns:
                raise ValueError(f'Column {column} not found in header')
        self.result_columns = result_columns

    def __validate_filters(self, filters: list[list[str, str, int]]) -> None:
        result = []
        for filter in filters:
            if len(filter) != 3:
                raise ValueError(
                    f'Filter {filter} must be list with 3 elements '
                    '[column_name, operator(=, <, >), value(int or float)]'
                )
            if filter[0] not in self.__allowed_numeric_filters_columns:
                raise ValueError(f'Column {filter[0]} not found in header')
            if filter[1] not in self.__filters_operators:
                raise ValueError(f'Operator "{filter[1]}" is not supported')
            if type(filter[2]) not in [int, float]:
                raise ValueError(f'Value {filter[2]} must be int or float')
            result.append((filter[0], self.__filters_operators[filter[1]], filter[2]))
        self.__filters = result

    def __validate_files(self, file_paths: list) -> None:
        exists = [os.path.exists(path) for path in file_paths]
        if not all(exists):
            raise FileNotFoundError('File not found')
        for path in file_paths:
            if not os.path.exists(path):
                raise FileNotFoundError('File not found')
            if not os.path.isfile(path):
                raise FileNotFoundError('File not file')
            if not path.endswith('.csv'):
                raise FileNotFoundError('File must be csv')
            if not os.access(path, os.R_OK):
                raise FileNotFoundError('File not readable')
        self.file_paths = file_paths

    def __filter_row(
        self,
        row: list[str],
        filters: list[tuple[str, Callable[[int, int], bool], int]]
    ) -> list[str]|None:
        for filter in filters:
            column_name, operator, value = filter
            column_data = float(row[self.__columns[column_name]])
            if not operator(column_data, value):
                return None
        return row

    def __select_rows(self, row: list[str]) -> tuple[str, ...]:
        result = []
        for column in self.result_columns:
            result.append(row[self.__columns[column]])
        return tuple(result)


    def generate_report(self) -> list[tuple[str, ...]]:
        result = []
        for path in self.file_paths:
            reader = read_csv(path)
            next(reader)

            for row in reader:
                if filtered_row := self.__filter_row(row, self.__filters):
                    # selected_filtered_row = self.__select_rows(filtered_row)
                    result.append(filtered_row)
        result.sort(
            key=lambda row: [
                int(row[self.__columns[sort_field]])
                if row[self.__columns[sort_field]].isnumeric()
                else row[self.__columns[sort_field]]
                for sort_field in self.__sort_fields
            ],
            reverse=True
        )
        result = [self.__select_rows(row) for row in result]
        return result
