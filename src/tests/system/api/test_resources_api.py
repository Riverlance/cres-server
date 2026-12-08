import os
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from psycopg import connect, sql
import pytest

import main
from src.base.settings import get_settings



@pytest.fixture(scope = 'module')
def client():
  original_settings = main._settings
  test_database_name = f'cres_test_{uuid4().hex[:16]}'

  try:
    with patch.dict(os.environ, { 'DB_NAME': test_database_name }):
      get_settings.cache_clear()
      test_settings = get_settings()
      main._settings = test_settings

      try:
        with TestClient(main.app) as test_client:
          yield test_client
      finally:
        maintenance_settings = test_settings.model_copy(update = { 'DB_NAME': 'postgres' })

        with connect(maintenance_settings.DB_ADMIN_URL, autocommit = True) as connection:
          connection.execute(
            sql.SQL('DROP DATABASE IF EXISTS {} WITH (FORCE)').format(
              sql.Identifier(test_database_name),
            )
          )
  finally:
    main._settings = original_settings
    get_settings.cache_clear()
    get_settings()



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_returns_paginated_results(client: TestClient):
  """Check that the list endpoint returns the requested pages and resource data"""
  response = client.get('/resources', params = { 'page': 1, 'page_size': 5 })

  assert response.status_code == 200
  first_page = response.json()
  assert first_page['total'] == 12
  assert first_page['page'] == 1
  assert first_page['page_size'] == 5
  assert first_page['total_pages'] == 3
  assert [ resource['id'] for resource in first_page['items'] ] == [ 1, 2, 3, 4, 5 ]
  assert first_page['items'][0] == {
    'id': 1,
    'title': 'O clima no nosso bairro',
    'description': 'Observe como árvores, calçadas e construções influenciam a temperatura perto de casa.',
    'theme': 'Clima e energia',
    'media_type': 'Vídeo',
    'age_range': [12, 15],
    'link': 'https://example.org/cres/recursos/clima-no-nosso-bairro',
    'license': 'CC BY 4.0',
  }

  middle_page_response = client.get('/resources', params = { 'page': 2, 'page_size': 5 })
  assert middle_page_response.status_code == 200
  assert [ resource['id'] for resource in middle_page_response.json()['items'] ] == [ 6, 7, 8, 9, 10 ]

  next_page_response = client.get('/resources', params = { 'page': 3, 'page_size': 5 })

  assert next_page_response.status_code == 200
  last_page = next_page_response.json()
  assert last_page['total'] == 12
  assert last_page['total_pages'] == 3
  assert [ resource['id'] for resource in last_page['items'] ] == [ 11, 12 ]



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_sorts_by_age_range(client: TestClient):
  """Check that resources can be sorted by age range"""
  response = client.get('/resources', params = { 'page_size': 12, 'sort': 'age_range:asc' })

  assert response.status_code == 200
  assert [ resource['id'] for resource in response.json()['items'] ] == [ 3, 2, 7, 5, 9, 1, 4, 8, 11, 10, 6, 12 ]



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
@pytest.mark.parametrize(
  ('filter_params', 'expected_titles'),
  [
    pytest.param(
      { 'theme': 'Clima e energia' },
      [ 'O clima no nosso bairro', 'Energia em movimento', 'Justiça climática em debate' ],
      id = 'theme',
    ),
    pytest.param(
      { 'media_type': 'Jogo' },
      [ 'Energia em movimento', 'Missão: cuidar do mangue' ],
      id = 'media-type',
    ),
    pytest.param(
      { 'license': 'CC BY-SA 4.0' },
      [ 'Energia em movimento', 'Missão: cuidar do mangue', 'Uma horta em cada escola' ],
      id = 'license',
    ),
  ],
)
def test_list_resources_filters_by_field(client: TestClient, filter_params: dict[str, str], expected_titles: list[str]):
  """Check that theme, media type, and license filters return matching resources"""
  response = client.get('/resources', params = filter_params)

  assert response.status_code == 200
  assert [ resource['title'] for resource in response.json()['items'] ] == expected_titles



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_combines_filters(client: TestClient):
  """Check that multiple filters are applied together"""
  response = client.get(
    '/resources',
    params = {
      'theme': 'Clima e energia',
      'media_type': 'Jogo',
      'license': 'CC BY-SA 4.0',
    },
  )

  assert response.status_code == 200
  assert response.json()['total'] == 1
  assert response.json()['items'][0]['title'] == 'Energia em movimento'



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
@pytest.mark.parametrize(
  ('search_term', 'expected_titles'),
  [
    pytest.param('BAIRRO', [ 'O clima no nosso bairro' ], id = 'title'),
    pytest.param('TEMPERATURA', [ 'O clima no nosso bairro' ], id = 'description'),
    pytest.param('COMUNIDADES', [ 'A viagem de uma gota d’água', 'Missão: cuidar do mangue', 'Da nascente ao oceano' ], id = 'theme'),
    pytest.param('JOGO', [ 'Energia em movimento', 'Missão: cuidar do mangue' ], id = 'media-type'),
    pytest.param('12 a 15 anos', [ 'O clima no nosso bairro' ], id = 'age-range'),
    pytest.param('DOMÍNIO PÚBLICO', [ 'A segunda vida dos objetos' ], id = 'license'),
  ],
)
def test_list_resources_searches_all_fields_case_insensitively(client: TestClient, search_term: str, expected_titles: list[str]):
  """Check that keyword search matches each searchable field regardless of letter case"""
  response = client.get('/resources', params = { 'search': search_term })

  assert response.status_code == 200
  assert [ resource['title'] for resource in response.json()['items'] ] == expected_titles



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_filters_by_title(client: TestClient):
  """Check that title filtering ignores letter case"""
  response = client.get('/resources', params = { 'title': 'GOTA' })

  assert response.status_code == 200
  assert response.json()['total'] == 1
  assert response.json()['items'][0]['title'] == 'A viagem de uma gota d’água'



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_filters_by_age_range(client: TestClient):
  """Check that the age range filter returns matching resources"""
  response = client.get('/resources', params = { 'age_min': 10, 'age_max': 13 })

  assert response.status_code == 200
  assert response.json()['total'] == 1
  assert response.json()['items'][0]['title'] == 'A viagem de uma gota d’água'



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_get_resource_filter_options_returns_distinct_values_and_age_bounds(client: TestClient):
  """Check that filter options and age bounds are returned"""
  response = client.get('/resources/filter-options')

  assert response.status_code == 200
  assert response.json() == {
    'themes': [
      'Clima e energia',
      'Água e comunidades',
      'Natureza e biodiversidade',
      'Consumo e resíduos',
      'Alimentação sustentável',
      'Cidades sustentáveis',
    ],
    'media_types': [
      'Vídeo',
      'Jogo',
      'Animação',
      'Guia',
      'Podcast',
      'Atividade interativa',
      'Sequência didática',
      'Infográfico',
      'Texto',
    ],
    'licenses': [ 'CC BY 4.0', 'CC BY-SA 4.0', 'CC BY-NC 4.0', 'Domínio público' ],
    'age_range': { 'min': 10, 'max': 18 },
  }



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_get_resource_returns_complete_resource_data(client: TestClient):
  """Check that the detail endpoint returns all fields for a resource"""
  response = client.get('/resources/1')

  assert response.status_code == 200
  assert response.json() == {
    'id': 1,
    'title': 'O clima no nosso bairro',
    'description': 'Observe como árvores, calçadas e construções influenciam a temperatura perto de casa.',
    'theme': 'Clima e energia',
    'media_type': 'Vídeo',
    'age_range': [12, 15],
    'link': 'https://example.org/cres/recursos/clima-no-nosso-bairro',
    'license': 'CC BY 4.0',
  }



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_get_resource_returns_not_found_for_unknown_id(client: TestClient):
  """Check that an unknown resource ID returns a not found response"""
  response = client.get('/resources/999999')

  assert response.status_code == 404
  assert response.json() == { 'detail': 'Resource not found.' }



@pytest.mark.api
@pytest.mark.system
@pytest.mark.integration
def test_list_resources_rejects_incomplete_age_range(client: TestClient):
  """Check that an incomplete age range is rejected"""
  response = client.get('/resources', params = { 'age_min': 12 })

  assert response.status_code == 422
  assert response.json() == { 'detail': 'age_min and age_max must be provided together.' }
