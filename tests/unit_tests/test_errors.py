# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
import pytest

from superset.errors import (
    ERROR_TYPES_TO_ISSUE_CODES_MAPPING,
    ErrorLevel,
    ISSUE_CODES,
    SupersetError,
    SupersetErrorType,
)


def test_superset_error_type_enum_values() -> None:
    assert SupersetErrorType.FRONTEND_CSRF_ERROR == "FRONTEND_CSRF_ERROR"
    assert SupersetErrorType.GENERIC_DB_ENGINE_ERROR == "GENERIC_DB_ENGINE_ERROR"
    assert SupersetErrorType.SYNTAX_ERROR == "SYNTAX_ERROR"
    assert SupersetErrorType.GENERIC_BACKEND_ERROR == "GENERIC_BACKEND_ERROR"


def test_superset_error_type_is_str_enum() -> None:
    assert isinstance(SupersetErrorType.FRONTEND_CSRF_ERROR, str)
    assert f"{SupersetErrorType.FRONTEND_CSRF_ERROR}" == "FRONTEND_CSRF_ERROR"


def test_error_level_enum_values() -> None:
    assert ErrorLevel.INFO == "info"
    assert ErrorLevel.WARNING == "warning"
    assert ErrorLevel.ERROR == "error"


def test_error_level_is_str_enum() -> None:
    assert isinstance(ErrorLevel.INFO, str)


def test_superset_error_basic_construction() -> None:
    error = SupersetError(
        message="Test error",
        error_type=SupersetErrorType.GENERIC_BACKEND_ERROR,
        level=ErrorLevel.ERROR,
    )
    assert error.message == "Test error"
    assert error.error_type == SupersetErrorType.GENERIC_BACKEND_ERROR
    assert error.level == ErrorLevel.ERROR


def test_superset_error_post_init_adds_issue_codes() -> None:
    error = SupersetError(
        message="Test",
        error_type=SupersetErrorType.GENERIC_DB_ENGINE_ERROR,
        level=ErrorLevel.ERROR,
    )
    assert error.extra is not None
    assert "issue_codes" in error.extra
    codes = [ic["code"] for ic in error.extra["issue_codes"]]
    assert 1002 in codes


def test_superset_error_post_init_no_issue_codes_for_unmapped_type() -> None:
    error = SupersetError(
        message="Test",
        error_type=SupersetErrorType.FRONTEND_CSRF_ERROR,
        level=ErrorLevel.ERROR,
    )
    assert error.extra is None


def test_superset_error_post_init_preserves_existing_extra() -> None:
    error = SupersetError(
        message="Test",
        error_type=SupersetErrorType.GENERIC_DB_ENGINE_ERROR,
        level=ErrorLevel.ERROR,
        extra={"key": "value"},
    )
    assert error.extra is not None
    assert error.extra["key"] == "value"
    assert "issue_codes" in error.extra


def test_superset_error_to_dict_with_extra() -> None:
    error = SupersetError(
        message="Something failed",
        error_type=SupersetErrorType.GENERIC_BACKEND_ERROR,
        level=ErrorLevel.ERROR,
        extra={"detail": "more info"},
    )
    result = error.to_dict()
    assert result["message"] == "Something failed"
    assert result["error_type"] == SupersetErrorType.GENERIC_BACKEND_ERROR
    assert result["extra"]["detail"] == "more info"


def test_superset_error_to_dict_without_extra() -> None:
    error = SupersetError(
        message="Test",
        error_type=SupersetErrorType.FRONTEND_CSRF_ERROR,
        level=ErrorLevel.WARNING,
    )
    result = error.to_dict()
    assert result["message"] == "Test"
    assert result["error_type"] == SupersetErrorType.FRONTEND_CSRF_ERROR
    assert "extra" not in result


def test_issue_codes_are_populated() -> None:
    assert len(ISSUE_CODES) > 0
    assert 1000 in ISSUE_CODES
    assert 1010 in ISSUE_CODES


def test_error_types_to_issue_codes_mapping_consistency() -> None:
    for error_type, codes in ERROR_TYPES_TO_ISSUE_CODES_MAPPING.items():
        assert isinstance(error_type, SupersetErrorType)
        for code in codes:
            assert code in ISSUE_CODES, (
                f"Issue code {code} for {error_type} not in ISSUE_CODES"
            )


@pytest.mark.parametrize(
    "error_type,expected_codes",
    [
        (SupersetErrorType.BACKEND_TIMEOUT_ERROR, [1000, 1001]),
        (SupersetErrorType.SYNTAX_ERROR, [1030]),
        (SupersetErrorType.CONNECTION_INVALID_PORT_ERROR, [1034]),
        (SupersetErrorType.MARSHMALLOW_ERROR, [1040]),
    ],
)
def test_error_type_issue_code_mapping(
    error_type: SupersetErrorType,
    expected_codes: list[int],
) -> None:
    assert ERROR_TYPES_TO_ISSUE_CODES_MAPPING[error_type] == expected_codes
