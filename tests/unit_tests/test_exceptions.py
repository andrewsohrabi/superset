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
from collections import defaultdict

from marshmallow import ValidationError

from superset.errors import ErrorLevel, SupersetError, SupersetErrorType
from superset.exceptions import (
    AcquireDistributedLockFailedException,
    AdvancedDataTypeResponseError,
    CacheLoadError,
    CertificateException,
    ColumnNotFoundException,
    DashboardImportException,
    DatabaseNotFound,
    DatabaseNotFoundException,
    InvalidPayloadFormatError,
    InvalidPayloadSchemaError,
    InvalidPostProcessingError,
    MissingUserContextException,
    NoDataException,
    NullValueException,
    OAuth2Error,
    OAuth2RedirectError,
    OAuth2TokenRefreshError,
    QueryClauseValidationException,
    QueryNotFoundException,
    QueryObjectValidationError,
    ReleaseDistributedLockFailedException,
    SerializationError,
    SpatialException,
    SupersetCancelQueryException,
    SupersetDisallowedSQLFunctionException,
    SupersetDisallowedSQLTableException,
    SupersetDMLNotAllowedException,
    SupersetErrorException,
    SupersetErrorFromParamsException,
    SupersetErrorsException,
    SupersetException,
    SupersetGenericDBErrorException,
    SupersetGenericErrorException,
    SupersetInvalidCTASException,
    SupersetInvalidCVASException,
    SupersetMarshmallowValidationError,
    SupersetParseError,
    SupersetResultsBackendNotConfigureException,
    SupersetSecurityException,
    SupersetSyntaxErrorException,
    SupersetTemplateException,
    SupersetTemplateParamsErrorException,
    SupersetTimeoutException,
    SupersetVizException,
    TableNotFoundException,
)


def test_superset_exception_defaults() -> None:
    exc = SupersetException()
    assert exc.status == 500
    assert exc.message == ""
    assert exc.exception is None
    assert exc.error_type is None


def test_superset_exception_with_message() -> None:
    exc = SupersetException("something broke")
    assert exc.message == "something broke"
    assert str(exc) == "something broke"


def test_superset_exception_with_inner_exception() -> None:
    inner = ValueError("inner error")
    exc = SupersetException("wrapper", exception=inner)
    assert exc.exception is inner


def test_superset_exception_with_error_type() -> None:
    exc = SupersetException("test", error_type=SupersetErrorType.GENERIC_BACKEND_ERROR)
    assert exc.error_type == SupersetErrorType.GENERIC_BACKEND_ERROR


def test_superset_exception_to_dict() -> None:
    exc = SupersetException("test message")
    result = exc.to_dict()
    assert result["message"] == "test message"


def test_superset_exception_to_dict_with_error_type() -> None:
    exc = SupersetException("test", error_type=SupersetErrorType.GENERIC_BACKEND_ERROR)
    result = exc.to_dict()
    assert result["error_type"] == SupersetErrorType.GENERIC_BACKEND_ERROR


def test_superset_error_exception() -> None:
    error = SupersetError(
        message="access denied",
        error_type=SupersetErrorType.CONNECTION_ACCESS_DENIED_ERROR,
        level=ErrorLevel.ERROR,
    )
    exc = SupersetErrorException(error)
    assert exc.error is error
    assert exc.status == 500
    assert exc.to_dict()["message"] == "access denied"


def test_superset_error_exception_with_status() -> None:
    error = SupersetError(
        message="test",
        error_type=SupersetErrorType.GENERIC_BACKEND_ERROR,
        level=ErrorLevel.ERROR,
    )
    exc = SupersetErrorException(error, status=403)
    assert exc.status == 403


def test_superset_generic_error_exception() -> None:
    exc = SupersetGenericErrorException("generic failure")
    assert exc.error.message == "generic failure"
    assert exc.error.error_type == SupersetErrorType.GENERIC_BACKEND_ERROR
    assert exc.error.level == ErrorLevel.ERROR


def test_superset_generic_error_exception_with_status() -> None:
    exc = SupersetGenericErrorException("fail", status=502)
    assert exc.status == 502


def test_superset_error_from_params_exception() -> None:
    exc = SupersetErrorFromParamsException(
        error_type=SupersetErrorType.SYNTAX_ERROR,
        message="bad sql",
        level=ErrorLevel.WARNING,
        extra={"sql": "SELECT *"},
    )
    assert exc.error.error_type == SupersetErrorType.SYNTAX_ERROR
    assert exc.error.message == "bad sql"
    assert exc.error.level == ErrorLevel.WARNING
    assert exc.error.extra is not None
    assert exc.error.extra["sql"] == "SELECT *"


def test_superset_errors_exception() -> None:
    errors = [
        SupersetError(
            message="error1",
            error_type=SupersetErrorType.SYNTAX_ERROR,
            level=ErrorLevel.ERROR,
        ),
        SupersetError(
            message="error2",
            error_type=SupersetErrorType.GENERIC_BACKEND_ERROR,
            level=ErrorLevel.WARNING,
        ),
    ]
    exc = SupersetErrorsException(errors)
    assert exc.errors == errors
    assert exc.status == 500


def test_superset_errors_exception_with_status() -> None:
    exc = SupersetErrorsException([], status=422)
    assert exc.status == 422


def test_superset_syntax_error_exception() -> None:
    errors = [
        SupersetError(
            message="syntax",
            error_type=SupersetErrorType.SYNTAX_ERROR,
            level=ErrorLevel.ERROR,
        )
    ]
    exc = SupersetSyntaxErrorException(errors)
    assert exc.status == 422


def test_superset_timeout_exception() -> None:
    exc = SupersetTimeoutException(
        error_type=SupersetErrorType.BACKEND_TIMEOUT_ERROR,
        message="timed out",
        level=ErrorLevel.ERROR,
    )
    assert exc.status == 408


def test_superset_generic_db_error_exception() -> None:
    exc = SupersetGenericDBErrorException(message="db error")
    assert exc.status == 400
    assert exc.error.error_type == SupersetErrorType.GENERIC_DB_ENGINE_ERROR


def test_superset_generic_db_error_exception_with_extra() -> None:
    exc = SupersetGenericDBErrorException(message="db error", extra={"detail": "info"})
    assert exc.error.extra is not None
    assert exc.error.extra["detail"] == "info"


def test_superset_security_exception() -> None:
    error = SupersetError(
        message="forbidden",
        error_type=SupersetErrorType.DATASOURCE_SECURITY_ACCESS_ERROR,
        level=ErrorLevel.ERROR,
    )
    exc = SupersetSecurityException(error, payload={"resource": "dataset"})
    assert exc.status == 403
    assert exc.payload == {"resource": "dataset"}


def test_superset_viz_exception_status() -> None:
    exc = SupersetVizException([])
    assert exc.status == 400


def test_no_data_exception_status() -> None:
    assert NoDataException("no data").status == 400


def test_null_value_exception_status() -> None:
    assert NullValueException("null").status == 400


def test_superset_template_exception_status() -> None:
    assert SupersetTemplateException("bad template").status == 422


def test_spatial_exception_inherits_superset_exception() -> None:
    exc = SpatialException("spatial error")
    assert isinstance(exc, SupersetException)


def test_certificate_exception_default_message() -> None:
    exc = CertificateException()
    assert "certificate" in str(exc).lower() or "certificate" in exc.message.lower()


def test_database_not_found_status() -> None:
    assert DatabaseNotFound("not found").status == 400


def test_missing_user_context_exception_status() -> None:
    assert MissingUserContextException("no user").status == 422


def test_query_object_validation_error_status() -> None:
    assert QueryObjectValidationError("bad query").status == 400


def test_advanced_data_type_response_error_status() -> None:
    assert AdvancedDataTypeResponseError("bad type").status == 400


def test_invalid_post_processing_error_status() -> None:
    assert InvalidPostProcessingError("bad post processing").status == 400


def test_cache_load_error_status() -> None:
    assert CacheLoadError("cache miss").status == 404


def test_query_clause_validation_exception_status() -> None:
    assert QueryClauseValidationException("bad clause").status == 400


def test_dashboard_import_exception() -> None:
    exc = DashboardImportException("import failed")
    assert isinstance(exc, SupersetException)


def test_serialization_error() -> None:
    exc = SerializationError("cannot serialize")
    assert isinstance(exc, SupersetException)


def test_invalid_payload_format_error() -> None:
    exc = InvalidPayloadFormatError()
    assert exc.status == 400
    assert exc.error.error_type == SupersetErrorType.INVALID_PAYLOAD_FORMAT_ERROR


def test_invalid_payload_format_error_custom_message() -> None:
    exc = InvalidPayloadFormatError("custom format error")
    assert exc.error.message == "custom format error"


def test_invalid_payload_schema_error() -> None:
    validation_error = ValidationError({"field": ["required"]})
    exc = InvalidPayloadSchemaError(validation_error)
    assert exc.status == 422
    assert exc.error.error_type == SupersetErrorType.INVALID_PAYLOAD_SCHEMA_ERROR
    assert exc.error.extra is not None
    assert "messages" in exc.error.extra


def test_invalid_payload_schema_error_with_defaultdict() -> None:
    inner: defaultdict[str, list[str]] = defaultdict(list)
    inner["sub"] = ["error"]
    messages = {"field": inner}
    validation_error = ValidationError(messages)
    exc = InvalidPayloadSchemaError(validation_error)
    assert exc.status == 422


def test_superset_cancel_query_exception_status() -> None:
    assert SupersetCancelQueryException("cancelled").status == 422


def test_query_not_found_exception_status() -> None:
    assert QueryNotFoundException("not found").status == 404


def test_column_not_found_exception_status() -> None:
    assert ColumnNotFoundException("no column").status == 404


def test_superset_marshmallow_validation_error() -> None:
    validation_error = ValidationError({"name": ["too long"]})
    exc = SupersetMarshmallowValidationError(
        validation_error, payload={"name": "x" * 1000}
    )
    assert exc.status == 422
    assert exc.error.error_type == SupersetErrorType.MARSHMALLOW_ERROR
    assert exc.error.extra is not None
    assert exc.error.extra["messages"] == {"name": ["too long"]}
    assert exc.error.extra["payload"]["name"] == "x" * 1000


def test_superset_parse_error_default_message() -> None:
    exc = SupersetParseError(sql="SELECT * FORM table")
    assert exc.status == 422
    assert exc.error.error_type == SupersetErrorType.INVALID_SQL_ERROR
    assert exc.error.extra is not None
    assert exc.error.extra["sql"] == "SELECT * FORM table"


def test_superset_parse_error_with_highlight() -> None:
    exc = SupersetParseError(sql="bad", highlight="FORM")
    assert "FORM" in str(exc)


def test_superset_parse_error_with_line_and_column() -> None:
    exc = SupersetParseError(sql="bad", line=5, column=10)
    assert "5" in str(exc)


def test_superset_parse_error_custom_message() -> None:
    exc = SupersetParseError(sql="bad", message="Custom parse error")
    assert str(exc) == "Custom parse error"


def test_oauth2_redirect_error() -> None:
    exc = OAuth2RedirectError(
        url="https://example.com/auth",
        tab_id="tab-123",
        redirect_uri="https://superset.local/oauth",
    )
    assert exc.status == 403
    assert exc.error.error_type == SupersetErrorType.OAUTH2_REDIRECT
    assert exc.error.extra is not None
    assert exc.error.extra["url"] == "https://example.com/auth"
    assert exc.error.extra["tab_id"] == "tab-123"
    assert exc.error.extra["redirect_uri"] == "https://superset.local/oauth"


def test_oauth2_token_refresh_error() -> None:
    exc = OAuth2TokenRefreshError("token expired")
    assert exc.error.error_type == SupersetErrorType.OAUTH2_REDIRECT
    assert exc.error.extra is not None
    assert exc.error.extra["error"] == "token expired"
    assert isinstance(exc, OAuth2RedirectError)


def test_oauth2_error() -> None:
    exc = OAuth2Error("something went wrong")
    assert exc.error.error_type == SupersetErrorType.OAUTH2_REDIRECT_ERROR
    assert exc.error.extra is not None
    assert exc.error.extra["error"] == "something went wrong"


def test_superset_disallowed_sql_function_exception() -> None:
    exc = SupersetDisallowedSQLFunctionException({"SLEEP", "BENCHMARK"})
    assert exc.error.error_type == SupersetErrorType.SYNTAX_ERROR
    assert "SLEEP" in exc.error.message or "BENCHMARK" in exc.error.message


def test_superset_disallowed_sql_table_exception() -> None:
    exc = SupersetDisallowedSQLTableException({"secret_table"})
    assert exc.error.error_type == SupersetErrorType.SYNTAX_ERROR
    assert "secret_table" in exc.error.message


def test_acquire_distributed_lock_failed() -> None:
    exc = AcquireDistributedLockFailedException("lock failed")
    assert isinstance(exc, Exception)
    assert not isinstance(exc, SupersetException)


def test_release_distributed_lock_failed() -> None:
    exc = ReleaseDistributedLockFailedException("release failed")
    assert isinstance(exc, Exception)
    assert not isinstance(exc, SupersetException)


def test_database_not_found_exception() -> None:
    exc = DatabaseNotFoundException("db gone")
    assert exc.status == 404
    assert exc.error.error_type == SupersetErrorType.DATABASE_NOT_FOUND_ERROR


def test_table_not_found_exception() -> None:
    exc = TableNotFoundException("table gone")
    assert exc.status == 404
    assert exc.error.error_type == SupersetErrorType.TABLE_NOT_FOUND_ERROR


def test_superset_dml_not_allowed() -> None:
    exc = SupersetDMLNotAllowedException()
    assert exc.error.error_type == SupersetErrorType.DML_NOT_ALLOWED_ERROR


def test_superset_invalid_ctas() -> None:
    exc = SupersetInvalidCTASException()
    assert exc.error.error_type == SupersetErrorType.INVALID_CTAS_QUERY_ERROR


def test_superset_invalid_cvas() -> None:
    exc = SupersetInvalidCVASException()
    assert exc.error.error_type == SupersetErrorType.INVALID_CVAS_QUERY_ERROR


def test_superset_results_backend_not_configured() -> None:
    exc = SupersetResultsBackendNotConfigureException()
    assert (
        exc.error.error_type == SupersetErrorType.RESULTS_BACKEND_NOT_CONFIGURED_ERROR
    )


def test_superset_template_params_error_exception() -> None:
    exc = SupersetTemplateParamsErrorException(
        message="bad params",
        error=SupersetErrorType.MISSING_TEMPLATE_PARAMS_ERROR,
    )
    assert exc.status == 400
    assert exc.error.error_type == SupersetErrorType.MISSING_TEMPLATE_PARAMS_ERROR
