from fastapi import APIRouter, HTTPException, Path, Query, Request
from psycopg_pool import AsyncConnectionPool

# Schema
from src.system.api.schemas.resource import (
  ResourceAgeRangeBounds,
  ResourceFilterOptionsResponse,
  ResourceListResponse,
  ResourceResponse,
)



# Create router group for resources API endpoints
router = APIRouter(prefix = '/resources', tags = [ 'resources' ])



# Resource selection query
_RESOURCE_SELECT = '''
  SELECT id, title, description, theme, media_type, age_min, age_max, link, license
  FROM resources
'''

# Global search field (for the "Buscar nos recursos" field)
_GLOBAL_SEARCH_FIELDS = (
  'title',
  'description',
  'theme',
  'media_type',
  "CONCAT(age_min, ' a ', age_max, ' anos')",
  'license',
)

# Sortable fields and their corresponding database columns
_SORT_FIELDS = {
  'title': ('title',),
  'theme': ('theme',),
  'media_type': ('media_type',),
  'age_range': ('age_min', 'age_max'),  # order first by age_min, then by age_max
  'license': ('license',),
}



# Get the database connection pool from the FastAPI app state
def _get_pool(request: Request) -> AsyncConnectionPool:
  pool = getattr(request.app.state, 'db_pool', None)

  if pool is None:
    # 503 - Service unavailable
    raise HTTPException(status_code = 503, detail = 'The database connection pool is not available.')

  return pool



# Check if a column contains a specific value (case-insensitive)
def _contains_filter(column: str, value: str, conditions: list[str], parameters: list[object]) -> None:
  # Filter by column name: value
  # eg, _contains_filter('title', 'sustentabilidade', conditions, parameters)
  # conditions = [ 'POSITION(LOWER(%s) IN LOWER(title)) > 0' ]
  # parameters = [ 'sustentabilidade' ]
  conditions.append(f'POSITION(LOWER(%s) IN LOWER({column})) > 0')
  parameters.append(value)



# Resolve the ORDER BY clause for sorting resources based on the provided sort parameters
def _resolve_order_by(sort: list[str] | None) -> str:
  order_terms = []
  seen_fields = set()

  for sort_value in sort or []:
    # parts
    parts = sort_value.split(':', maxsplit = 1)

    if len(parts) != 2:
      raise HTTPException(status_code = 422, detail = 'Sort values must use the format field:direction.')


    # field, direction
    field, direction = parts
    direction = direction.lower()

    if field not in _SORT_FIELDS or direction not in { 'asc', 'desc' }:
      raise HTTPException(status_code = 422, detail = f'Unsupported sort value: {sort_value}.')

    if field in seen_fields:
      continue

    seen_fields.add(field)
    order_terms.extend(f'{column} {direction.upper()}' for column in _SORT_FIELDS[field])

  # If no valid sort terms are provided, default to ordering by id ascending
  if not order_terms:
    return 'id ASC'

  # Add a final order by id ascending to ensure consistent ordering
  order_terms.append('id ASC')

  # eg, `order_terms = [ 'age_min ASC', 'age_max ASC', 'id ASC' ]` return `age_min ASC, age_max ASC, id ASC` to be used with `ORDER BY` clause
  return ', '.join(order_terms)



# Convert a database row (tuple) into a ResourceResponse object
def _resource_from_row(row: tuple) -> ResourceResponse:
  return ResourceResponse(
    id          = row[0],
    title       = row[1],
    description = row[2],
    theme       = row[3],
    media_type  = row[4],
    age_range   = ( row[5], row[6] ),
    link        = row[7],
    license     = row[8],
  )



# region Router

# GET /resources/filter-options
# Fetch filter options for resources
@router.get('/filter-options', response_model = ResourceFilterOptionsResponse)
async def get_resource_filter_options(request: Request) -> ResourceFilterOptionsResponse:
  # Query to retrieve distinct filter options for resources (themes, media types, licenses, minimum/maximum age range of all entries)
  query = '''
    SELECT
      COALESCE(
        (
          SELECT ARRAY_AGG(option_value ORDER BY first_id)
          FROM (
            SELECT theme AS option_value, MIN(id) AS first_id
            FROM resources
            GROUP BY theme
          ) AS theme_options
        ),
        ARRAY[]::TEXT[]
      ),
      COALESCE(
        (
          SELECT ARRAY_AGG(option_value ORDER BY first_id)
          FROM (
            SELECT media_type AS option_value, MIN(id) AS first_id
            FROM resources
            GROUP BY media_type
          ) AS media_type_options
        ),
        ARRAY[]::TEXT[]
      ),
      COALESCE(
        (
          SELECT ARRAY_AGG(option_value ORDER BY first_id)
          FROM (
            SELECT license AS option_value, MIN(id) AS first_id
            FROM resources
            GROUP BY license
          ) AS license_options
        ),
        ARRAY[]::TEXT[]
      ),
      (SELECT MIN(age_min) FROM resources),
      (SELECT MAX(age_max) FROM resources)
  '''

  # Get async connection from the pool and execute the query to fetch filter options
  async with _get_pool(request).connection() as connection:
    cursor = await connection.execute(query)
    row = await cursor.fetchone()

  return ResourceFilterOptionsResponse(
    themes      = row[0],
    media_types = row[1],
    licenses    = row[2],
    age_range   = ResourceAgeRangeBounds(min = row[3], max = row[4]),
  )



# GET /resources
# Fetch resources with pagination and sorting
@router.get('', response_model = ResourceListResponse)
async def list_resources(
  request   : Request,
  search    : str | None = Query(default = None, max_length = 200),
  title     : str | None = Query(default = None, max_length = 200),
  theme     : str | None = Query(default = None, max_length = 200),
  media_type: str | None = Query(default = None, max_length = 100),
  age_min   : int | None = Query(default = None, ge = 0),  # >= 0
  age_max   : int | None = Query(default = None, ge = 0),  # >= 0
  license   : str | None = Query(default = None, max_length = 100),
  page      : int = Query(default = 1, ge = 1),  # >= 1
  page_size : int = Query(default = 10, ge = 1, le = 500),  # >= 1 and <= 500
  sort      : list[str] | None = Query(default = None),
) -> ResourceListResponse:

  if ( age_min is None ) != ( age_max is None ):
    raise HTTPException(status_code = 422, detail = 'age_min and age_max must be provided together.')

  if age_min is not None and age_max is not None and age_min > age_max:
    raise HTTPException(status_code = 422, detail = 'age_min must not exceed age_max.')

  # Filter conditions and parameters for the SQL query
  conditions = []
  parameters: list[object] = []

  # Strip whitespace from search and filter parameters
  search = search.strip() if search else None
  title = title.strip() if title else None
  theme = theme.strip() if theme else None
  media_type = media_type.strip() if media_type else None
  license = license.strip() if license else None

  # Select fields to search (case-insensitive) for the global search term (for the "Buscar nos recursos" field)
  if search:
    conditions.append('(' + ' OR '.join(
      f'POSITION(LOWER(%s) IN LOWER({field})) > 0'
      for field in _GLOBAL_SEARCH_FIELDS
    ) + ')')
    parameters.extend([search] * len(_GLOBAL_SEARCH_FIELDS))

  # Search on title field
  if title:
    _contains_filter('title', title, conditions, parameters)

  # Search on theme, media_type and license fields
  for field, value in (
    ('theme', theme),
    ('media_type', media_type),
    ('license', license),
  ):
    if value:
      conditions.append(f'{field} = %s')
      parameters.append(value)

  # Search on age_min and age_max fields (both must be provided together)
  if age_min is not None and age_max is not None:
    conditions.extend([ 'age_min >= %s', 'age_max <= %s' ])
    parameters.extend([age_min, age_max])

  # Build the WHERE clause, ORDER BY clause and calculate the offset for pagination
  where_clause = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
  order_by = _resolve_order_by(sort)
  offset = ( page - 1 ) * page_size
  pool = _get_pool(request)

  # Get async connection from the pool and execute the query to fetch resources with pagination and sorting
  async with pool.connection() as connection:
    count_cursor = await connection.execute(
      f'SELECT COUNT(*) FROM resources {where_clause}',
      parameters,
    )
    total = ( await count_cursor.fetchone() )[0]
    resource_cursor = await connection.execute(
      f'{_RESOURCE_SELECT} {where_clause} ORDER BY {order_by} LIMIT %s OFFSET %s',
      [ *parameters, page_size, offset ],
    )
    rows = await resource_cursor.fetchall()

  return ResourceListResponse(
    items       = [ _resource_from_row(row) for row in rows ],
    total       = total,
    page        = page,
    page_size   = page_size,
    total_pages = ( total + page_size - 1 ) // page_size,
  )



# GET /resources/{resource_id}
# Fetch a specific resource by its ID
@router.get('/{resource_id}', response_model = ResourceResponse)
async def get_resource(
  request    : Request,
  resource_id: int = Path(ge = 1),
) -> ResourceResponse:
  # Get async connection from the pool and execute the query to fetch a specific resource
  async with _get_pool(request).connection() as connection:
    cursor = await connection.execute(
      f'{_RESOURCE_SELECT} WHERE id = %s',
      ( resource_id, ),
    )
    row = await cursor.fetchone()

  if row is None:
    raise HTTPException(status_code = 404, detail = 'Resource not found.')

  return _resource_from_row(row)

# endregion
