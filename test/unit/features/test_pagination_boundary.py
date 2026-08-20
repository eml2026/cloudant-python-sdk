# coding: utf-8

# © Copyright IBM Corporation 2025.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from unittest.mock import patch

from ibm_cloud_sdk_core import DetailedResponse
from conftest import MockClientBaseCase, PaginationMockSupport
from ibmcloudant.features.pagination import Pagination


class TestPaginationBoundary(MockClientBaseCase):

  def test_view_boundary_identical_key_and_id_raises(self):
    page_size = 2
    boundary_key = 42
    boundary_id = 'duplicate-doc'
    response = DetailedResponse(response={
      'total_rows': 4,
      'rows': [
        {'id': 'first-doc', 'key': 1, 'value': 1},
        {'id': boundary_id, 'key': boundary_key, 'value': 1},
        {'id': boundary_id, 'key': boundary_key, 'value': 1},
      ],
    })
    expected_message = (
      f'Cannot paginate on a boundary containing identical keys '
      f'{boundary_key} and document IDs {boundary_id}'
    )

    for pager_type in PaginationMockSupport.view_pagers:
      with self.subTest(pager_type):
        with patch(
            PaginationMockSupport.operation_map[pager_type],
            side_effect=[response],
        ):
          pager = Pagination.new_pagination(
            self.client, pager_type, limit=page_size
          ).pager()
          self.assertEqual(len(pager.get_next()), page_size)
          self.assertTrue(pager.has_next())
          with self.assertRaisesRegex(Exception, expected_message):
            pager.get_next()

  def test_view_boundary_identical_key_different_id_continues(self):
    page_size = 2
    first_response = DetailedResponse(response={
      'total_rows': 4,
      'rows': [
        {'id': 'first-doc', 'key': 1, 'value': 1},
        {'id': 'second-doc', 'key': 42, 'value': 1},
        {'id': 'third-doc', 'key': 42, 'value': 1},
      ],
    })
    second_response = DetailedResponse(response={
      'total_rows': 4,
      'rows': [
        {'id': 'fourth-doc', 'key': 43, 'value': 1},
      ],
    })

    for pager_type in PaginationMockSupport.view_pagers:
      with self.subTest(pager_type):
        with patch(
            PaginationMockSupport.operation_map[pager_type],
            side_effect=[first_response, second_response],
        ):
          pager = Pagination.new_pagination(
            self.client, pager_type, limit=page_size
          ).pager()
          first_page = pager.get_next()
          self.assertEqual(
            tuple(row.id for row in first_page),
            ('first-doc', 'second-doc'),
          )
          self.assertTrue(pager.has_next())
          second_page = pager.get_next()
          self.assertEqual(
            tuple(row.id for row in second_page),
            ('fourth-doc',),
          )
          self.assertFalse(pager.has_next())

  def test_all_docs_boundary_identical_key_and_id_continues(self):
    page_size = 2
    first_response = DetailedResponse(response={
      'total_rows': 4,
      'rows': [
        {'id': 'first-doc', 'key': 'first-doc', 'value': {'rev': '1-a'}},
        {'id': 'duplicate-doc', 'key': 'duplicate-doc', 'value': {'rev': '1-b'}},
        {'id': 'duplicate-doc', 'key': 'duplicate-doc', 'value': {'rev': '1-c'}},
      ],
    })
    second_response = DetailedResponse(response={
      'total_rows': 4,
      'rows': [
        {'id': 'fourth-doc', 'key': 'fourth-doc', 'value': {'rev': '1-d'}},
      ],
    })

    for pager_type in PaginationMockSupport.all_docs_pagers:
      with self.subTest(pager_type):
        with patch(
            PaginationMockSupport.operation_map[pager_type],
            side_effect=[first_response, second_response],
        ):
          pager = Pagination.new_pagination(
            self.client, pager_type, limit=page_size
          ).pager()
          first_page = pager.get_next()
          self.assertEqual(
            tuple(row.id for row in first_page),
            ('first-doc', 'duplicate-doc'),
          )
          self.assertTrue(pager.has_next())
          second_page = pager.get_next()
          self.assertEqual(
            tuple(row.id for row in second_page),
            ('fourth-doc',),
          )
          self.assertFalse(pager.has_next())
