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

from superset.forms import filter_not_empty_values


def test_filter_not_empty_values_none_input() -> None:
    assert filter_not_empty_values(None) is None


def test_filter_not_empty_values_empty_list() -> None:
    assert filter_not_empty_values([]) is None


def test_filter_not_empty_values_all_empty() -> None:
    assert filter_not_empty_values(["", None, 0, False]) is None


def test_filter_not_empty_values_mixed() -> None:
    result = filter_not_empty_values(["hello", "", "world", None])
    assert result == ["hello", "world"]


def test_filter_not_empty_values_all_non_empty() -> None:
    result = filter_not_empty_values(["a", "b", "c"])
    assert result == ["a", "b", "c"]


def test_filter_not_empty_values_integers() -> None:
    result = filter_not_empty_values([1, 2, 0, 3])
    assert result == [1, 2, 3]
