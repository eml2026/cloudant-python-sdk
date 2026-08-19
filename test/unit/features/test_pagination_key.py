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

from collections.abc import Callable, Iterator
from unittest.mock import Mock, patch
from ibm_cloud_sdk_core import DetailedResponse
from ibmcloudant.cloudant_v1 import ViewResult, ViewResultRow
from ibmcloudant.features.pagination import _KeyPageIterator, PagerType, Pagination
from conftest import MockClientBaseCase, PaginationMockResponse

class KeyTestPageIterator(_KeyPageIterator):
  """
  A test subclass of the _KeyPager under test.
  """
  operation: Callable = None
  boundary_func: Callable = lambda p,l: None

  def __init__(self, client, opts):
    super().__init__(client, KeyTestPageIterator.operation or client.post_view, opts)

  def _result_converter(self) -> Callable[[dict], ViewResult]:
    return lambda d: ViewResult.from_dict(d)

  def _items(self, result: ViewResult) -> tuple[ViewResultRow]:
    return result.rows

  def _get_next_page_options(self, result: ViewResult) -> dict:
    if len(result.rows ) == 0:
      self.assertFail("Test failure: tried to setNextPageOptions on empty page.")
    else:
      return {'start_key': result.rows[-1].key}
  
  def check_boundary(self, penultimate_item, last_item):
    return KeyTestPageIterator.boundary_func(penultimate_item, last_item)

class KeyPaginationMockResponses(PaginationMockResponse):
  """
  Test class for mocking page responses.
  """
  def __init__(self, total_items: int, page_size: int):
    super().__init__(total_items, page_size, PagerType.POST_VIEW)

class TestKeyPageIterator(MockClientBaseCase):

  # Test page size default (+1)
  def test_default_page_size(self):
    page_iterator: Iterator[tuple[ViewResultRow]] = KeyTestPageIterator(self.client, {})
    # Assert the limit default as page size
    self.assertEqual(page_iterator._page_size, 201, 'The page size should be one more than the default limit.')

  # Test page size limit (+1)
  def test_limit_page_size(self):
    page_iterator: Iterator[tuple[ViewResultRow]] = KeyTestPageIterator(self.client, {'limit': 42})
    # Assert the limit provided as page size
    self.assertEqual(page_iterator._page_size, 43, 'The page size should be one more than the default limit.')

  # Test all items on page when no more pages
  def test_get_next_page_less_than_limit(self):
    page_size = 21
    mock = KeyPaginationMockResponses(page_size, page_size)
    with patch('test_pagination_key.KeyTestPageIterator.operation', mock.get_next_page):
      page_iterator = KeyTestPageIterator(self.client, {'limit': page_size})
      # Get and assert first page
      actual_page = next(page_iterator)
      self.assertSequenceEqual(actual_page, mock.get_expected_page(1), 'The actual page should match the expected page')
      # Assert page size
      self.assertEqual(len(actual_page), page_size, 'The actual page size should match the expected page size.')
      # Assert has_next False because n+1 limit is 1 more than user page size
      self.assertFalse(page_iterator._has_next, '_has_next should return False.')

  # Test correct items on page when n+1
  def test_get_next_page_equal_to_limit(self):
    page_size = 14
    mock = KeyPaginationMockResponses(page_size+1, page_size)
    with patch('test_pagination_key.KeyTestPageIterator.operation', mock.get_next_page):
      page_iterator = KeyTestPageIterator(self.client, {'limit': page_size})
      # Get and assert first page
      actual_page = next(page_iterator)
      self.assertSequenceEqual(actual_page, mock.get_expected_page(1), 'The actual page should match the expected page.')
      # Assert page size
      self.assertEqual(len(actual_page), page_size, 'The actual page size should match the expected page size.')
      # Assert has_next True
      self.assertTrue(page_iterator._has_next, '_has_next should return True.')
      # Get and assert second page
      second_page = next(page_iterator)
      self.assertEqual(len(second_page), 1 , 'The second page should have one item.')
      # Note row keys are zero indexed so n+1 element that is first item on second page matches page size
      self.assertEqual(second_page[0].key, page_size, 'The first item key on the second page should match the page size number.')
      self.assertSequenceEqual(second_page, mock.get_expected_page(2), "The actual page should match the expected page")
      self.assertFalse(page_iterator._has_next, '_has_next should return False.')

  # Test correct items on page when n+more  
  def test_get_next_page_greater_than_limit(self):
    page_size = 7
    mock = KeyPaginationMockResponses(page_size+2, page_size)
    with patch('test_pagination_key.KeyTestPageIterator.operation', mock.get_next_page):
      page_iterator = KeyTestPageIterator(self.client, {'limit': page_size})
      # Get and assert first page
      actual_page = next(page_iterator)
      self.assertSequenceEqual(actual_page, mock.get_expected_page(1), 'The actual page should match the expected page.')
      # Assert page size
      self.assertEqual(len(actual_page), page_size, 'The actual page size should match the expected page size.')
      # Assert has_next True
      self.assertTrue(page_iterator._has_next, '_has_next should return True.')
      # Get and assert second page
      second_page = next(page_iterator)
      self.assertEqual(len(second_page), 2 , 'The second page should have two items.')
      # Note row keys are zero indexed so n+1 element that is first item on second page matches page size
      self.assertEqual(second_page[0].key, page_size, 'The first item key on the second page should match the page size number.')
      self.assertSequenceEqual(second_page, mock.get_expected_page(2), "The actual page should match the expected page")
      self.assertFalse(page_iterator._has_next, '_has_next should return False.')

  # Test getting all items
  def test_get_all(self):
    page_size = 3
    mock = KeyPaginationMockResponses(page_size*12, page_size)
    pagination = Pagination(self.client, KeyTestPageIterator, {'limit': page_size})
    with patch('test_pagination_key.KeyTestPageIterator.operation', mock.get_next_page):
      pager = pagination.pager()
      # Get and assert all items
      self.assertSequenceEqual(pager.get_all(), mock.all_expected_items(), 'The results should match all the pages.')

  def test_no_boundary_check_by_default(self):
      mock_rows = [
          {'id': '1', 'key': 1, 'value': 1},
          {'id': '1', 'key': 1, 'value': 1}
      ]
      expected_rows = ViewResult.from_dict({'rows': mock_rows}).rows
      mockmock = Mock(return_value=DetailedResponse(response={'rows': mock_rows}))
      with patch('test_pagination_key.KeyTestPageIterator.operation', mockmock):
        page_iterator = KeyTestPageIterator(self.client, {'limit': 1})
        # Get and assert page
        self.assertSequenceEqual(next(page_iterator), (expected_rows[0],))

  def test_boundary_failure_throws_on_get_next(self):
      mock_rows = [
          {'id': '1', 'key': 1, 'value': 1},
          {'id': '1', 'key': 1, 'value': 1}
      ]
      expected_rows = ViewResult.from_dict({'rows': mock_rows}).rows
      mockmock = Mock(return_value=DetailedResponse(response={'rows': mock_rows}))
      with patch('test_pagination_key.KeyTestPageIterator.operation', mockmock):
        page_iterator = KeyTestPageIterator(self.client, {'limit': 1})
      with patch(
        'test_pagination_key.KeyTestPageIterator.boundary_func',
        lambda p,l: 'test error' if p.id == l.id and p.key == l.key else None):
        # Get and assert page
        self.assertSequenceEqual(next(page_iterator), (expected_rows[0],))
        # Assert has_next True
        self.assertTrue(page_iterator._has_next, '_has_next should return True.')
        with self.assertRaises(Exception):
          next(page_iterator)

  def test_no_boundary_check_when_no_items_left(self):
      mock_rows = [
          {'id': '1', 'key': 1, 'value': 1}
      ]
      expected_rows = ViewResult.from_dict({'rows': mock_rows}).rows
      mockmock = Mock(return_value=DetailedResponse(response={'rows': mock_rows}))
      with patch('test_pagination_key.KeyTestPageIterator.operation', mockmock):
        page_iterator = KeyTestPageIterator(self.client, {'limit': 1})
      with patch(
        'test_pagination_key.KeyTestPageIterator.boundary_func',
        Exception('Check boundary should not be called.')):
        # Get and assert page if boundary is checked, will raise exception
        self.assertSequenceEqual(next(page_iterator), (expected_rows[0],))
        # Assert has_next False
        self.assertFalse(page_iterator._has_next, '_has_next should return True.')

class TestViewPagerBoundary(MockClientBaseCase):
  """
  Edge case tests for the real view pager boundary check.
  """

  view_opts = {'db': 'test', 'ddoc': 'testddoc', 'view': 'testview', 'limit': 1}

  def test_boundary_identical_key_and_id_raises(self):
      # A view can emit the same key multiple times for the same document,
      # making a page boundary impossible to paginate.
      mock_rows = [
          {'id': 'duplicated', 'key': 1, 'value': 1},
          {'id': 'duplicated', 'key': 1, 'value': 1}
      ]
      expected_rows = ViewResult.from_dict({'rows': mock_rows}).rows
      mockmock = Mock(return_value=DetailedResponse(response={'rows': mock_rows}))
      with patch('ibmcloudant.cloudant_v1.CloudantV1.post_view', mockmock):
        page_iterator = iter(Pagination.new_pagination(
          self.client, PagerType.POST_VIEW, **self.view_opts).pages())
        # Get and assert first page
        self.assertSequenceEqual(next(page_iterator), (expected_rows[0],))
        # Assert has_next True
        self.assertTrue(page_iterator._has_next, '_has_next should return True.')
        # Assert the boundary failure raises on the next page
        with self.assertRaisesRegex(
          Exception,
          'Cannot paginate on a boundary containing identical keys 1 and document IDs duplicated'):
          next(page_iterator)

  def test_boundary_identical_key_different_id_paginates(self):
      # Identical keys are a valid boundary when the document IDs differ.
      first_page_rows = [
          {'id': 'doc-a', 'key': 1, 'value': 1},
          {'id': 'doc-b', 'key': 1, 'value': 1}
      ]
      second_page_rows = [
          {'id': 'doc-b', 'key': 1, 'value': 1}
      ]
      expected_first_rows = ViewResult.from_dict({'rows': first_page_rows}).rows
      expected_second_rows = ViewResult.from_dict({'rows': second_page_rows}).rows
      mockmock = Mock(side_effect=[
        DetailedResponse(response={'rows': first_page_rows}),
        DetailedResponse(response={'rows': second_page_rows})
      ])
      with patch('ibmcloudant.cloudant_v1.CloudantV1.post_view', mockmock):
        page_iterator = iter(Pagination.new_pagination(
          self.client, PagerType.POST_VIEW, **self.view_opts).pages())
        # Get and assert first page
        self.assertSequenceEqual(next(page_iterator), (expected_first_rows[0],))
        # Assert has_next True
        self.assertTrue(page_iterator._has_next, '_has_next should return True.')
        # Assert the next page options resume from the boundary
        self.assertEqual(page_iterator._next_page_opts['start_key'], 1, 'The start_key should be the boundary key.')
        self.assertEqual(page_iterator._next_page_opts['start_key_doc_id'], 'doc-b', 'The start_key_doc_id should be the boundary ID.')
        # Get and assert second page
        self.assertSequenceEqual(next(page_iterator), (expected_second_rows[0],))
        # Assert has_next False
        self.assertFalse(page_iterator._has_next, '_has_next should return False.')
